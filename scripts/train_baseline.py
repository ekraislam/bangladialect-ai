"""Train & evaluate the BanglaLRL-Master Multi-Script Sparse Fusion Dialect Classifier.

Uses script-aware Bengali (U+0980–U+09FF) + Chakma (U+11100–U+1114F) Unicode preprocessing,
Word (1–3) + Char-WB (2–5) TF-IDF fusion, and 5-fold Platt-calibrated class-balanced LinearSVC.
Saves:
- models/baseline_dialect_model.joblib (standard sklearn Pipeline with predict_proba + explainability)
- models/model_metadata.json (verified test metrics, per-class scores, and top confusion pairs)
"""

from __future__ import annotations

import json
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from core_nlp import (
    UNICODE_TOKEN_PATTERN,
    clean_indic_text,
    extract_model_cues,
    has_indic_token,
    predict_texts_with_probs,
)


def _build_feature_union() -> FeatureUnion:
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


def _load_classification_df(project_dir: str) -> pd.DataFrame:
    parquet_path = os.path.join(project_dir, "data", "master_dialect_classification.parquet")
    if os.path.exists(parquet_path):
        return pd.read_parquet(parquet_path)
    csv_path = os.path.join(project_dir, "data", "master_dialect_classification.csv")
    if os.path.exists(csv_path):
        return pd.read_csv(csv_path)
    raise FileNotFoundError("Classification dataset not found. Run build_dataset.py first.")


def train_and_save() -> dict:
    df = _load_classification_df(PROJECT_DIR)
    raw_total = len(df)
    df = df.dropna(subset=["text", "label"]).copy()
    df["clean_text"] = df["text"].apply(clean_indic_text)
    df["has_tok"] = df["clean_text"].apply(has_indic_token)
    clean_df = df[df["has_tok"]].copy()
    dropped = raw_total - len(clean_df)

    train_df = clean_df[clean_df["split"] == "train"]
    test_df = clean_df[clean_df["split"] == "test"]

    print("=" * 68)
    print("BanglaLRL-Master Multi-Script Sparse Fusion Training")
    print("=" * 68)
    print(f"Raw sentences:   {raw_total:,}")
    print(f"Clean sentences: {len(clean_df):,} (dropped {dropped} degenerate rows)")
    print(f"Train split:     {len(train_df):,}")
    print(f"Test split:      {len(test_df):,}")
    print(f"Classes:         {train_df['label'].nunique()}")

    X_train, y_train = train_df["clean_text"].tolist(), train_df["label"].tolist()
    X_test, y_test = test_df["clean_text"].tolist(), test_df["label"].tolist()

    # 1. Paper Reference: Pure balanced LinearSVC (C=0.45)
    t0 = time.perf_counter()
    svc_pipe = Pipeline([
        ("features", _build_feature_union()),
        ("clf", LinearSVC(C=0.45, class_weight="balanced", random_state=42)),
    ])
    svc_pipe.fit(X_train, y_train)
    svc_pred = svc_pipe.predict(X_test)
    svc_time = time.perf_counter() - t0
    svc_acc = accuracy_score(y_test, svc_pred) * 100
    svc_mf1 = f1_score(y_test, svc_pred, average="macro") * 100
    svc_wf1 = f1_score(y_test, svc_pred, average="weighted") * 100
    print(f"\n[Ref] LinearSVC(C=0.45)          | Acc={svc_acc:.2f}% | Mac-F1={svc_mf1:.2f}% | W-F1={svc_wf1:.2f}% | {svc_time:.2f}s")

    # 2. Live Production Model: 5-Fold Platt-Calibrated Balanced LinearSVC
    t1 = time.perf_counter()
    cal_pipe = Pipeline([
        ("features", _build_feature_union()),
        (
            "clf",
            CalibratedClassifierCV(
                estimator=LinearSVC(C=0.45, class_weight="balanced", random_state=42),
                cv=5,
                method="sigmoid",
            ),
        ),
    ])
    cal_pipe.fit(X_train, y_train)
    cal_pred = cal_pipe.predict(X_test)
    cal_time = time.perf_counter() - t1

    acc = accuracy_score(y_test, cal_pred) * 100
    mac_p = precision_score(y_test, cal_pred, average="macro") * 100
    mac_r = recall_score(y_test, cal_pred, average="macro") * 100
    mac_f1 = f1_score(y_test, cal_pred, average="macro") * 100
    w_f1 = f1_score(y_test, cal_pred, average="weighted") * 100

    print(f"[Live] Calibrated LinearSVC(cv=5)| Acc={acc:.2f}% | Mac-F1={mac_f1:.2f}% | W-F1={w_f1:.2f}% | {cal_time:.2f}s")
    print("\nDetailed Per-Dialect Classification Report (Live Calibrated Model):")
    print(classification_report(y_test, cal_pred, digits=4))

    # Build top confusion pairs from live model
    labels = sorted(train_df["label"].unique().tolist())
    cm = confusion_matrix(y_test, cal_pred, labels=labels)
    conf_pairs = []
    for i, src_lbl in enumerate(labels):
        row_total = int(cm[i].sum())
        for j, dst_lbl in enumerate(labels):
            if i == j or cm[i, j] == 0:
                continue
            conf_pairs.append({
                "Pair": f"{src_lbl} → {dst_lbl}",
                "Errors": int(cm[i, j]),
                "Rate (%)": round(float(cm[i, j]) / max(1, row_total) * 100.0, 2),
            })
    conf_pairs.sort(key=lambda x: x["Errors"], reverse=True)

    report_dict = classification_report(y_test, cal_pred, output_dict=True)
    per_class = [
        {
            "label": lbl,
            "precision_pct": round(report_dict[lbl]["precision"] * 100, 2),
            "recall_pct": round(report_dict[lbl]["recall"] * 100, 2),
            "f1_pct": round(report_dict[lbl]["f1-score"] * 100, 2),
            "support": int(report_dict[lbl]["support"]),
        }
        for lbl in labels
    ]

    # Save live calibrated pipeline & metadata
    models_dir = os.path.join(PROJECT_DIR, "models")
    os.makedirs(models_dir, exist_ok=True)
    model_path = os.path.join(models_dir, "baseline_dialect_model.joblib")
    joblib.dump(cal_pipe, model_path, compress=3)
    size_mb = os.path.getsize(model_path) / (1024 * 1024)
    print(f"\nSaved calibrated live model to: {model_path} ({size_mb:.2f} MB)")

    metadata = {
        "name": "Word+Char-WB TF-IDF + Calibrated LinearSVC (5-fold Sigmoid)",
        "file": "models/baseline_dialect_model.joblib",
        "features": "Word Unicode TF-IDF (1–3, 30k) + Char-WB TF-IDF (2–5, 45k)",
        "raw_samples": int(raw_total),
        "clean_samples": int(len(clean_df)),
        "dropped_samples": int(dropped),
        "train_samples": int(len(train_df)),
        "test_samples": int(len(test_df)),
        "num_classes": int(len(labels)),
        "accuracy": round(acc, 2),
        "macro_precision": round(mac_p, 2),
        "macro_recall": round(mac_r, 2),
        "macro_f1": round(mac_f1, 2),
        "weighted_f1": round(w_f1, 2),
        "runtime_s": round(cal_time, 2),
        "model_size_mb": round(size_mb, 2),
        "ref_linear_svc": {
            "accuracy": round(svc_acc, 2),
            "macro_f1": round(svc_mf1, 2),
            "weighted_f1": round(svc_wf1, 2),
            "runtime_s": round(svc_time, 2),
        },
        "per_class": per_class,
        "top_confusion_pairs": conf_pairs[:7],
    }
    meta_path = os.path.join(models_dir, "model_metadata.json")
    with open(meta_path, "w", encoding="utf-8") as fh:
        json.dump(metadata, fh, ensure_ascii=False, indent=2)
    print(f"Saved metadata to: {meta_path}")

    # Smoke-test predictions & explainability cues on authentic multi-script phrases
    print("\n" + "=" * 68)
    print("Sample Predictions with Calibrated Confidence & Cue Words:")
    print("=" * 68)
    samples = [
        "অ্যাঁই ভাত ন হাইয়্যুম অ্যাঁর মনত জ্বালা",
        "আরে এক গেলাস হানি দে",
        "আইজকা আমার মনডা ভালা না",
        "𑄖𑄢𑄴 𑄚𑄪𑄃𑄧 𑄥𑄪𑄣𑄪𑄟𑄴 𑄣𑄉𑄨𑄝𑄇𑄴।",
        "আজকে আবহাওয়া খুব চমৎকার এবং পরিষ্কার।",
    ]
    classes, probs = predict_texts_with_probs(cal_pipe, samples)
    for phrase, row_p in zip(samples, probs):
        best_i = int(np.argmax(row_p))
        cues = extract_model_cues(cal_pipe, phrase, best_i, top_k=3)
        print(f"Input:     {phrase}")
        print(f"Predicted: {classes[best_i]} ({row_p[best_i] * 100:.1f}%) | Cues: {cues}\n")

    return metadata


if __name__ == "__main__":
    train_and_save()
