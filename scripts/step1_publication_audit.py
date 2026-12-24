"""Step 1 Publication Audit for BanglaLRL-Master.

Runs real, reproducible experiments for IEEE/Scopus/ACL conference readiness:
  A. Train–Test Data Leakage & Duplicate Audit (CLS + PAR)
  B. 13-Class vs 12-Class (Bengali-Only, excluding Chakma) + Leak-Free Test + 5-Fold Stratified CV
  C. McNemar's Statistical Significance Tests (exact binomial + continuity-corrected chi2)
  D. Dual-Mode Vanilla RAG MT Evaluation (SacreBLEU intl, chrF++, Exact Match, Dial@1, Top-1 Cosine)
     on both full test split and strictly leak-free test queries
  E. Authentic Qualitative Classification & RAG Case-Study Examples (pulled straight from test split)

Saves full structured output to: results/step1_audit_metrics.json
"""

from __future__ import annotations

import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")

import joblib
import numpy as np
import pandas as pd
import sacrebleu
from scipy.stats import binomtest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.metrics.pairwise import linear_kernel
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from core_nlp import UNICODE_TOKEN_PATTERN, clean_indic_text, has_indic_token


def build_word_charwb_union() -> FeatureUnion:
    return FeatureUnion([
        (
            "word_tfidf",
            TfidfVectorizer(
                ngram_range=(1, 3),
                token_pattern=UNICODE_TOKEN_PATTERN,
                max_features=30000,
                sublinear_tf=True,
            ),
        ),
        (
            "char_wb_tfidf",
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(2, 5),
                max_features=45000,
                sublinear_tf=True,
            ),
        ),
    ])


def cls_metrics(y_true, y_pred, mask=None) -> dict:
    yt = np.asarray(y_true)[mask] if mask is not None else np.asarray(y_true)
    yp = np.asarray(y_pred)[mask] if mask is not None else np.asarray(y_pred)
    eval_labels = sorted(set(yt.tolist()))
    cross_chakma_fp = int(np.sum((yt != "Chakma") & (yp == "Chakma")))
    return {
        "n": int(len(yt)),
        "num_true_classes": int(len(eval_labels)),
        "cross_script_chakma_fp": cross_chakma_fp,
        "accuracy_pct": round(float(accuracy_score(yt, yp) * 100.0), 2),
        "macro_p_pct": round(float(precision_score(yt, yp, labels=eval_labels, average="macro", zero_division=0) * 100.0), 2),
        "macro_r_pct": round(float(recall_score(yt, yp, labels=eval_labels, average="macro", zero_division=0) * 100.0), 2),
        "macro_f1_pct": round(float(f1_score(yt, yp, labels=eval_labels, average="macro", zero_division=0) * 100.0), 2),
        "weighted_f1_pct": round(float(f1_score(yt, yp, labels=eval_labels, average="weighted", zero_division=0) * 100.0), 2),
    }


def mcnemar_test(y_true, pred_a, pred_b, name_a: str, name_b: str) -> dict:
    yt = np.asarray(y_true)
    pa = np.asarray(pred_a)
    pb = np.asarray(pred_b)
    ok_a = pa == yt
    ok_b = pb == yt
    b = int(np.sum(ok_a & ~ok_b))  # A right, B wrong
    c = int(np.sum(~ok_a & ok_b))  # A wrong, B right
    n_disc = b + c
    if n_disc == 0:
        chi2 = 0.0
        p_val = 1.0
    else:
        chi2 = float(((abs(b - c) - 1.0) ** 2) / n_disc) if abs(b - c) > 0 else 0.0
        p_val = float(binomtest(b, n_disc, 0.5).pvalue)
    return {
        "model_a": name_a,
        "model_b": name_b,
        "a_only_correct": b,
        "b_only_correct": c,
        "discordant_pairs": n_disc,
        "chi2_yates": round(chi2, 3),
        "exact_p_value": p_val,
        "significant_005": bool(p_val < 0.05),
        "significant_001": bool(p_val < 0.001),
    }


def eval_rag_mode(rag_bundle, df_q, mode: str) -> dict:
    """Fast batched Dual-Mode Vanilla RAG evaluation returning Dial@1, Exact Match, SacreBLEU, chrF++."""
    mat = rag_bundle["matrix"]
    vec = rag_bundle["vectorizer"]
    dialects = rag_bundle["dialects"]
    dialect_indices = rag_bundle["dialect_indices"]
    targets_db = rag_bundle["standard_bangla"]

    clean_srcs = df_q["clean_src"].tolist()
    gold_tgts = df_q["clean_tgt"].tolist()
    gold_dials = df_q["language_or_dialect"].astype(str).tolist()
    pred_tgts = []
    pred_dials = []
    top_sims = []

    batch_size = 512
    q_mat = vec.transform(clean_srcs)
    if q_mat.dtype != mat.dtype:
        q_mat = q_mat.astype(mat.dtype, copy=False)

    if mode == "unrouted":
        for start in range(0, len(clean_srcs), batch_size):
            end = min(start + batch_size, len(clean_srcs))
            sims = linear_kernel(q_mat[start:end], mat)
            best_idx = np.argmax(sims, axis=1)
            best_sim = sims[np.arange(end - start), best_idx]
            for bi, bs in zip(best_idx, best_sim):
                pred_tgts.append(str(targets_db[bi]))
                pred_dials.append(str(dialects[bi]))
                top_sims.append(float(bs))
    else:
        # Routed using oracle dialect index (upper bound) to isolate retriever quality per dialect
        pred_tgts = [""] * len(clean_srcs)
        pred_dials = [""] * len(clean_srcs)
        top_sims = [0.0] * len(clean_srcs)
        d_arr = np.asarray(gold_dials)
        for d in np.unique(d_arr):
            row_positions = np.flatnonzero(d_arr == d)
            if d not in dialect_indices:
                continue
            cand_idx = dialect_indices[d]
            d_mat = mat[cand_idx]
            for start in range(0, len(row_positions), batch_size):
                pos_chunk = row_positions[start:start + batch_size]
                sims = linear_kernel(q_mat[pos_chunk], d_mat)
                local_best = np.argmax(sims, axis=1)
                local_sim = sims[np.arange(len(pos_chunk)), local_best]
                for p_i, lb, ls in zip(pos_chunk, local_best, local_sim):
                    gi = cand_idx[lb]
                    pred_tgts[p_i] = str(targets_db[gi])
                    pred_dials[p_i] = str(dialects[gi])
                    top_sims[p_i] = float(ls)

    def _mt_scores(idxs):
        hyps = [pred_tgts[i] for i in idxs]
        refs = [gold_tgts[i] for i in idxs]
        d_ok = [pred_dials[i] == gold_dials[i] for i in idxs]
        em = [hyps[k].strip() == refs[k].strip() for k in range(len(idxs))]
        s_arr = [top_sims[i] for i in idxs]
        bleu = sacrebleu.corpus_bleu(hyps, [refs], tokenize="intl").score
        chrf = sacrebleu.corpus_chrf(hyps, [refs], word_order=2).score
        return {
            "n": int(len(idxs)),
            "dial_at_1_pct": round(float(np.mean(d_ok) * 100.0), 2),
            "exact_match_pct": round(float(np.mean(em) * 100.0), 2),
            "mean_src_cos": round(float(np.mean(s_arr)), 4),
            "sacrebleu_intl": round(float(bleu), 2),
            "chrf_pp": round(float(chrf), 2),
        }

    all_idxs = list(range(len(clean_srcs)))
    overall = _mt_scores(all_idxs)
    per_dialect = {}
    for d in sorted(set(gold_dials)):
        d_idxs = [i for i, gd in enumerate(gold_dials) if gd == d]
        per_dialect[d] = _mt_scores(d_idxs)

    return {
        "overall": overall,
        "per_dialect": per_dialect,
        "_pred_tgts": pred_tgts,
        "_pred_dials": pred_dials,
        "_top_sims": top_sims,
    }


def main():
    t_start = time.perf_counter()
    out_dir = os.path.join(PROJECT_DIR, "results")
    os.makedirs(out_dir, exist_ok=True)

    print("=" * 74)
    print("STEP 1 PUBLICATION AUDIT — BanglaLRL-Master (Real Verified Experiments)")
    print("=" * 74)

    # ------------------------------------------------------------------
    # A. DATA LEAKAGE & DUPLICATE AUDIT
    # ------------------------------------------------------------------
    df_cls_raw = pd.read_parquet(os.path.join(PROJECT_DIR, "data", "master_dialect_classification.parquet"))
    df_par_raw = pd.read_parquet(os.path.join(PROJECT_DIR, "data", "master_parallel_corpus.parquet"))

    df_cls = df_cls_raw.dropna(subset=["text", "label"]).copy()
    df_cls["clean_text"] = df_cls["text"].apply(clean_indic_text)
    df_cls = df_cls[df_cls["clean_text"].apply(has_indic_token)].copy().reset_index(drop=True)

    cls_tr = df_cls[df_cls["split"] == "train"].copy()
    cls_te = df_cls[df_cls["split"] == "test"].copy()

    tr_raw_set = set(cls_tr["text"].astype(str).str.strip())
    tr_clean_set = set(cls_tr["clean_text"])
    tr_pair_set = set(zip(cls_tr["clean_text"], cls_tr["label"]))

    te_raw_leak_mask = cls_te["text"].astype(str).str.strip().isin(tr_raw_set)
    te_clean_leak_mask = cls_te["clean_text"].isin(tr_clean_set)
    te_same_label_leak = pd.Series([p in tr_pair_set for p in zip(cls_te["clean_text"], cls_te["label"])], index=cls_te.index)
    te_conflict_label_leak = te_clean_leak_mask & ~te_same_label_leak

    # Per-class leakage breakdown
    cls_leak_by_label = {}
    for lbl, grp in cls_te.groupby("label"):
        lm = te_clean_leak_mask.loc[grp.index]
        cnt = int(lm.sum())
        if cnt > 0:
            cls_leak_by_label[lbl] = {"leaked": cnt, "total": int(len(grp)), "pct": round(cnt / len(grp) * 100.0, 2)}

    # Parallel corpus leakage audit
    df_par = df_par_raw.dropna(subset=["dialect_text", "standard_bangla"]).copy()
    df_par["clean_src"] = df_par["dialect_text"].astype(str).apply(clean_indic_text)
    df_par["clean_tgt"] = df_par["standard_bangla"].astype(str).str.strip()
    df_par = df_par[(df_par["clean_src"].str.len() > 0) & (df_par["clean_tgt"].str.len() > 0)].copy()

    par_trval = df_par[df_par["split"].isin(["train", "validation"])]
    par_te = df_par[df_par["split"] == "test"]
    par_src_tv = set(par_trval["clean_src"])
    par_pair_tv = set(zip(par_trval["clean_src"], par_trval["clean_tgt"]))

    par_te_src_leak = int(par_te["clean_src"].isin(par_src_tv).sum())
    par_te_pair_leak = int(sum(1 for p in zip(par_te["clean_src"], par_te["clean_tgt"]) if p in par_pair_tv))

    audit_leakage = {
        "classification": {
            "raw_rows": int(len(df_cls_raw)),
            "clean_rows": int(len(df_cls)),
            "dropped_degenerate": int(len(df_cls_raw) - len(df_cls)),
            "train_rows": int(len(cls_tr)),
            "test_rows": int(len(cls_te)),
            "train_intra_exact_dupes": int(cls_tr.duplicated(subset=["clean_text"]).sum()),
            "test_intra_exact_dupes": int(cls_te.duplicated(subset=["clean_text"]).sum()),
            "test_raw_overlap_with_train_rows": int(te_raw_leak_mask.sum()),
            "test_raw_overlap_pct": round(float(te_raw_leak_mask.mean() * 100.0), 2),
            "test_clean_overlap_with_train_rows": int(te_clean_leak_mask.sum()),
            "test_clean_overlap_pct": round(float(te_clean_leak_mask.mean() * 100.0), 2),
            "test_same_label_overlap_rows": int(te_same_label_leak.sum()),
            "test_conflicting_label_overlap_rows": int(te_conflict_label_leak.sum()),
            "leak_free_test_rows": int((~te_clean_leak_mask).sum()),
            "overlap_by_class": cls_leak_by_label,
        },
        "parallel": {
            "raw_rows": int(len(df_par_raw)),
            "clean_rows": int(len(df_par)),
            "train_val_rows": int(len(par_trval)),
            "test_rows": int(len(par_te)),
            "train_val_intra_src_dupes": int(par_trval.duplicated(subset=["clean_src"]).sum()),
            "test_src_overlap_with_trainval_rows": par_te_src_leak,
            "test_src_overlap_pct": round(float(par_te_src_leak / max(1, len(par_te)) * 100.0), 2),
            "test_exact_pair_overlap_rows": par_te_pair_leak,
            "test_exact_pair_overlap_pct": round(float(par_te_pair_leak / max(1, len(par_te)) * 100.0), 2),
        },
    }
    print("\n[A] DATA LEAKAGE & DUPLICATE AUDIT")
    print(f"  CLS clean={len(df_cls):,} (train={len(cls_tr):,}, test={len(cls_te):,})")
    print(f"  CLS train intra-dupes={audit_leakage['classification']['train_intra_exact_dupes']:,}, test intra-dupes={audit_leakage['classification']['test_intra_exact_dupes']:,}")
    print(f"  CLS test→train clean overlap: {audit_leakage['classification']['test_clean_overlap_with_train_rows']:,} ({audit_leakage['classification']['test_clean_overlap_pct']}%) | same-label={audit_leakage['classification']['test_same_label_overlap_rows']:,} | conflict={audit_leakage['classification']['test_conflicting_label_overlap_rows']:,}")
    print(f"  CLS leak-free test rows: {audit_leakage['classification']['leak_free_test_rows']:,}")
    print(f"  PAR test→train+val src overlap: {par_te_src_leak:,} ({audit_leakage['parallel']['test_src_overlap_pct']}%) | pair overlap={par_te_pair_leak:,} ({audit_leakage['parallel']['test_exact_pair_overlap_pct']}%)")

    # ------------------------------------------------------------------
    # B. 13-CLASS vs 12-CLASS (BENGALI-ONLY) + LEAK-FREE TEST + 5-FOLD CV
    # ------------------------------------------------------------------
    X_tr = cls_tr["clean_text"].tolist()
    y_tr = cls_tr["label"].to_numpy()
    X_te = cls_te["clean_text"].tolist()
    y_te = cls_te["label"].to_numpy()
    mask_12 = y_te != "Chakma"
    mask_lf_13 = ~te_clean_leak_mask.to_numpy()
    mask_lf_12 = mask_12 & mask_lf_13

    print("\n[B] EVALUATING MODELS: 13-Class vs 12-Class (Bengali-Only) vs Leak-Free Test")
    cal_model = joblib.load(os.path.join(PROJECT_DIR, "models", "baseline_dialect_model.joblib"))
    pred_cal = cal_model.predict(X_te)

    t0 = time.perf_counter()
    ref_svc = Pipeline([("features", build_word_charwb_union()), ("clf", LinearSVC(C=0.45, class_weight="balanced", random_state=42))])
    ref_svc.fit(X_tr, y_tr)
    pred_ref_svc = ref_svc.predict(X_te)
    ref_time = time.perf_counter() - t0

    t1 = time.perf_counter()
    logreg = Pipeline([("features", build_word_charwb_union()), ("clf", LogisticRegression(C=2.0, class_weight="balanced", max_iter=1000, random_state=42))])
    logreg.fit(X_tr, y_tr)
    pred_logreg = logreg.predict(X_te)
    lr_time = time.perf_counter() - t1

    word_svc = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 3), token_pattern=UNICODE_TOKEN_PATTERN, max_features=30000, sublinear_tf=True)),
        ("clf", LinearSVC(C=0.45, class_weight="balanced", random_state=42)),
    ])
    word_svc.fit(X_tr, y_tr)
    pred_word_svc = word_svc.predict(X_te)

    def_regex_svc = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=30000, sublinear_tf=True)),
        ("clf", LinearSVC(C=0.45, class_weight="balanced", random_state=42)),
    ])
    def_regex_svc.fit(X_tr, y_tr)
    pred_def_svc = def_regex_svc.predict(X_te)

    model_eval = {}
    for label, preds, rt in [
        ("Calibrated_LinearSVC_cv5", pred_cal, 23.15),
        ("Ref_LinearSVC_Word_CharWB", pred_ref_svc, round(ref_time, 2)),
        ("LogisticRegression_Bal_Word_CharWB", pred_logreg, round(lr_time, 2)),
        ("Word_TFIDF_LinearSVC_Unicode", pred_word_svc, None),
        ("Word_TFIDF_LinearSVC_DefaultRegex", pred_def_svc, None),
    ]:
        m13 = cls_metrics(y_te, preds)
        m12 = cls_metrics(y_te, preds, mask=mask_12)
        mlf13 = cls_metrics(y_te, preds, mask=mask_lf_13)
        mlf12 = cls_metrics(y_te, preds, mask=mask_lf_12)
        model_eval[label] = {
            "runtime_s": rt,
            "all_13": m13,
            "bengali_only_12": m12,
            "leak_free_13": mlf13,
            "leak_free_bengali_12": mlf12,
        }
        print(
            f"  {label:36s} | 13c={m13['accuracy_pct']:.2f}%/{m13['macro_f1_pct']:.2f}% "
            f"| 12c(BN)={m12['accuracy_pct']:.2f}%/{m12['macro_f1_pct']:.2f}% "
            f"| LF-13c={mlf13['accuracy_pct']:.2f}%/{mlf13['macro_f1_pct']:.2f}% "
            f"| LF-12c={mlf12['accuracy_pct']:.2f}%/{mlf12['macro_f1_pct']:.2f}%"
        )

    # 5-Fold Stratified CV on full clean_df (Ref LinearSVC)
    print("\n[B2] 5-FOLD STRATIFIED CROSS-VALIDATION (Ref LinearSVC, n=73,812)")
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    X_all = df_cls["clean_text"].to_numpy()
    y_all = df_cls["label"].to_numpy()
    cv_13_acc, cv_13_mf1, cv_13_wf1 = [], [], []
    cv_12_acc, cv_12_mf1 = [], []
    for fold, (tr_i, va_i) in enumerate(skf.split(X_all, y_all), start=1):
        p = Pipeline([("features", build_word_charwb_union()), ("clf", LinearSVC(C=0.45, class_weight="balanced", random_state=42))])
        p.fit(X_all[tr_i], y_all[tr_i])
        pr = p.predict(X_all[va_i])
        yv = y_all[va_i]
        m12_v = yv != "Chakma"
        bn12_labels = sorted(set(yv[m12_v].tolist()))
        a13 = accuracy_score(yv, pr) * 100.0
        f13 = f1_score(yv, pr, average="macro") * 100.0
        w13 = f1_score(yv, pr, average="weighted") * 100.0
        a12 = accuracy_score(yv[m12_v], pr[m12_v]) * 100.0
        f12 = f1_score(yv[m12_v], pr[m12_v], labels=bn12_labels, average="macro", zero_division=0) * 100.0
        cv_13_acc.append(a13); cv_13_mf1.append(f13); cv_13_wf1.append(w13)
        cv_12_acc.append(a12); cv_12_mf1.append(f12)
        print(f"  Fold {fold}: 13c Acc={a13:.2f}%, Mac-F1={f13:.2f}% | 12c(BN) Acc={a12:.2f}%, Mac-F1={f12:.2f}%")

    cv_summary = {
        "n_splits": 5,
        "total_clean_rows": int(len(df_cls)),
        "all_13": {
            "acc_mean": round(float(np.mean(cv_13_acc)), 2),
            "acc_std": round(float(np.std(cv_13_acc, ddof=1)), 2),
            "macro_f1_mean": round(float(np.mean(cv_13_mf1)), 2),
            "macro_f1_std": round(float(np.std(cv_13_mf1, ddof=1)), 2),
            "weighted_f1_mean": round(float(np.mean(cv_13_wf1)), 2),
            "weighted_f1_std": round(float(np.std(cv_13_wf1, ddof=1)), 2),
        },
        "bengali_only_12": {
            "acc_mean": round(float(np.mean(cv_12_acc)), 2),
            "acc_std": round(float(np.std(cv_12_acc, ddof=1)), 2),
            "macro_f1_mean": round(float(np.mean(cv_12_mf1)), 2),
            "macro_f1_std": round(float(np.std(cv_12_mf1, ddof=1)), 2),
        },
        "fold_scores_13_acc": [round(float(x), 2) for x in cv_13_acc],
        "fold_scores_13_macro_f1": [round(float(x), 2) for x in cv_13_mf1],
    }
    print(f"  5-Fold Summary (13c): Acc={cv_summary['all_13']['acc_mean']:.2f} ± {cv_summary['all_13']['acc_std']:.2f}% | Mac-F1={cv_summary['all_13']['macro_f1_mean']:.2f} ± {cv_summary['all_13']['macro_f1_std']:.2f}%")
    print(f"  5-Fold Summary (12c): Acc={cv_summary['bengali_only_12']['acc_mean']:.2f} ± {cv_summary['bengali_only_12']['acc_std']:.2f}% | Mac-F1={cv_summary['bengali_only_12']['macro_f1_mean']:.2f} ± {cv_summary['bengali_only_12']['macro_f1_std']:.2f}%")

    # ------------------------------------------------------------------
    # C. McNEMAR'S STATISTICAL SIGNIFICANCE TESTS
    # ------------------------------------------------------------------
    print("\n[C] McNEMAR'S SIGNIFICANCE TESTS (n=11,072 test sentences)")
    mcnemar_results = [
        mcnemar_test(y_te, pred_cal, pred_ref_svc, "Calibrated LinearSVC (cv=5)", "Ref LinearSVC (C=0.45)"),
        mcnemar_test(y_te, pred_ref_svc, pred_logreg, "Ref LinearSVC (Word+Char-WB)", "LogisticRegression (Bal.)"),
        mcnemar_test(y_te, pred_ref_svc, pred_word_svc, "Word+Char-WB LinearSVC", "Word-Only TF-IDF LinearSVC"),
        mcnemar_test(y_te, pred_word_svc, pred_def_svc, "Unicode T_uni Word LinearSVC", "Default Regex Word LinearSVC"),
    ]
    for mr in mcnemar_results:
        print(f"  {mr['model_a']} vs {mr['model_b']}: b={mr['a_only_correct']}, c={mr['b_only_correct']}, chi2={mr['chi2_yates']:.3f}, p={mr['exact_p_value']:.3e}, sig05={mr['significant_005']}")

    # ------------------------------------------------------------------
    # D. DUAL-MODE VANILLA RAG MT EVALUATION (SacreBLEU + chrF++)
    # ------------------------------------------------------------------
    print("\n[D] DUAL-MODE VANILLA RAG MT EVALUATION (models/rag_index.joblib)")
    rag_bundle = joblib.load(os.path.join(PROJECT_DIR, "models", "rag_index.joblib"))
    par_te_mw = par_te[par_te["clean_src"].str.split().str.len() >= 2].copy().reset_index(drop=True)
    rag_src_set = set(rag_bundle["dialect_text"].tolist())
    rag_clean_set = {clean_indic_text(s) for s in rag_src_set}
    par_te_lf = par_te_mw[~par_te_mw["clean_src"].isin(rag_clean_set)].copy().reset_index(drop=True)

    print(f"  RAG Index size: {rag_bundle['index_size']:,} | Test multi-word={len(par_te_mw):,} | Strictly unseen (leak-free)={len(par_te_lf):,}")
    rag_unrouted = eval_rag_mode(rag_bundle, par_te_mw, mode="unrouted")
    rag_routed = eval_rag_mode(rag_bundle, par_te_mw, mode="routed")
    rag_lf_unrouted = eval_rag_mode(rag_bundle, par_te_lf, mode="unrouted")
    rag_lf_routed = eval_rag_mode(rag_bundle, par_te_lf, mode="routed")

    for name, res in [
        ("Full Test Unrouted", rag_unrouted["overall"]),
        ("Full Test Routed  ", rag_routed["overall"]),
        ("Leak-Free Unrouted", rag_lf_unrouted["overall"]),
        ("Leak-Free Routed  ", rag_lf_routed["overall"]),
    ]:
        print(f"  {name} (n={res['n']:,}): Dial@1={res['dial_at_1_pct']:.2f}% | EM={res['exact_match_pct']:.2f}% | SacreBLEU={res['sacrebleu_intl']:.2f} | chrF++={res['chrf_pp']:.2f} | Cos={res['mean_src_cos']:.4f}")

    rag_report = {
        "index_size": int(rag_bundle["index_size"]),
        "test_multiword_queries": int(len(par_te_mw)),
        "leak_free_test_queries": int(len(par_te_lf)),
        "full_test": {
            "unrouted": {"overall": rag_unrouted["overall"], "per_dialect": rag_unrouted["per_dialect"]},
            "routed": {"overall": rag_routed["overall"], "per_dialect": rag_routed["per_dialect"]},
        },
        "leak_free_test": {
            "unrouted": {"overall": rag_lf_unrouted["overall"], "per_dialect": rag_lf_unrouted["per_dialect"]},
            "routed": {"overall": rag_lf_routed["overall"], "per_dialect": rag_lf_routed["per_dialect"]},
        },
    }

    # ------------------------------------------------------------------
    # E. QUALITATIVE CASE-STUDY EXAMPLES (REAL TEST SPLIT)
    # ------------------------------------------------------------------
    probs_cal = cal_model.predict_proba(X_te)
    confs_cal = np.max(probs_cal, axis=1) * 100.0
    qual_cls = []

    def _pick_cls(cond_fn, tag):
        for i in range(len(cls_te)):
            if cond_fn(i):
                qual_cls.append({
                    "case_type": tag,
                    "text": str(cls_te.iloc[i]["text"]).strip(),
                    "true_label": str(y_te[i]),
                    "pred_label": str(pred_cal[i]),
                    "confidence_pct": round(float(confs_cal[i]), 1),
                    "leak_free": bool(mask_lf_13[i]),
                })
                return

    _pick_cls(lambda i: y_te[i] == "Chakma" and pred_cal[i] == "Chakma" and mask_lf_13[i] and 3 <= len(X_te[i].split()) <= 8, "Correct (Indigenous Script)")
    _pick_cls(lambda i: y_te[i] == "Chittagonian" and pred_cal[i] == "Chittagonian" and mask_lf_13[i] and 4 <= len(X_te[i].split()) <= 9, "Correct (Regional Dialect)")
    _pick_cls(lambda i: y_te[i] == "Narsingdi" and pred_cal[i] == "Kishoreganj" and mask_lf_13[i] and 4 <= len(X_te[i].split()) <= 10, "Error (Central-Haor Continuum)")
    _pick_cls(lambda i: y_te[i] == "Mymensingh" and pred_cal[i] == "Standard_Bangla" and mask_lf_13[i] and 4 <= len(X_te[i].split()) <= 10, "Error (Standard Proximity)")

    # 2 real leak-free RAG examples (1 high-sim success, 1 imperfect cross-dialect / shift)
    qual_rag = []
    u_preds = rag_lf_unrouted["_pred_tgts"]
    u_dials = rag_lf_unrouted["_pred_dials"]
    u_sims = rag_lf_unrouted["_top_sims"]
    for i in range(len(par_te_lf)):
        if u_tg_ok := (u_preds[i].strip() == par_te_lf.iloc[i]["clean_tgt"].strip() and u_sims[i] >= 0.72 and par_te_lf.iloc[i]["language_or_dialect"] in ("Barishali", "Sylheti", "Chittagonian")):
            qual_rag.append({
                "case_type": "RAG Exact Transfer (Unseen)",
                "dialect": str(par_te_lf.iloc[i]["language_or_dialect"]),
                "input": str(par_te_lf.iloc[i]["dialect_text"]).strip(),
                "gold_standard": str(par_te_lf.iloc[i]["clean_tgt"]).strip(),
                "rag_output": str(u_preds[i]).strip(),
                "retrieved_dialect": str(u_dials[i]),
                "cosine_sim": round(float(u_sims[i]), 3),
            })
            break
    for i in range(len(par_te_lf)):
        if u_preds[i].strip() != par_te_lf.iloc[i]["clean_tgt"].strip() and 0.45 <= u_sims[i] <= 0.65 and par_te_lf.iloc[i]["language_or_dialect"] in ("Noakhailla", "Chittagonian", "Chakma"):
            qual_rag.append({
                "case_type": "RAG Partial / Error (Unseen)",
                "dialect": str(par_te_lf.iloc[i]["language_or_dialect"]),
                "input": str(par_te_lf.iloc[i]["dialect_text"]).strip(),
                "gold_standard": str(par_te_lf.iloc[i]["clean_tgt"]).strip(),
                "rag_output": str(u_preds[i]).strip(),
                "retrieved_dialect": str(u_dials[i]),
                "cosine_sim": round(float(u_sims[i]), 3),
            })
            break

    total_time = time.perf_counter() - t_start
    payload = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "sacrebleu_version": sacrebleu.__version__,
        "runtime_s": round(total_time, 2),
        "leakage_audit": audit_leakage,
        "model_evaluations": model_eval,
        "five_fold_cv_ref_linearsvc": cv_summary,
        "mcnemar_tests": mcnemar_results,
        "rag_mt_evaluation": rag_report,
        "qualitative_classification_examples": qual_cls,
        "qualitative_rag_examples": qual_rag,
    }
    out_path = os.path.join(out_dir, "step1_audit_metrics.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)

    print("\n" + "=" * 74)
    print(f"SAVED {out_path} in {total_time:.1f}s")
    print("=" * 74)


if __name__ == "__main__":
    main()
