"""Shared multi-script NLP core for BanglaDialect Studio, training scripts, and Colab notebook.

Consolidates:
- Script-aware Bengali (U+0980–U+09FF) and Chakma (U+11100–U+1114F) preprocessing & tokenization
- Expanded regional-to-Standard Bengali lexicon fallback
- Word cue explainability compatible with LinearSVC, LogisticRegression, and CalibratedClassifierCV
- Dual-Mode character-boundary TF-IDF Vanilla RAG retriever (unrouted & classifier-routed)
"""

from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

# Non-raw Unicode character-class string (compatible with both Python re and PyArrow/scikit-learn)
UNICODE_TOKEN_PATTERN = "[\u0980-\u09FF\U00011100-\U0001114F]+"
UNICODE_TOKEN_RE = re.compile(UNICODE_TOKEN_PATTERN)
_URL_RE = re.compile(r"https?://\S+|www\.\S+")
_TAG_RE = re.compile(r"<.*?>")
_NON_INDIC_RE = re.compile(r"[^\u0980-\u09FF\U00011100-\U0001114F\s.,?!।]")
_WS_RE = re.compile(r"\s+")

# Curated multi-region dialect -> Standard Bengali word normalization lexicon (offline fallback)
DIALECT_LEXICON: dict[str, str] = {
    # Pronouns & Subject Markers
    "মুই": "আমি", "হামি": "আমি", "অ্যাঁই": "আমি", "আঁই": "আমি", "আই": "আমি", "মই": "আমি",
    "তুউই": "তুমি", "তুই": "তুমি", "তুঁই": "তুমি", "আমনে": "আপনি", "আন্নে": "আপনি", "আফনে": "আপনি",
    "হামার": "আমার", "অ্যাঁর": "আমার", "আঁর": "আমার", "মোর": "আমার",
    "তোঁর": "তোমার", "তোর": "তোমার", "তুমার": "তোমার", "তর": "তোর",
    "আমনের": "আপনার", "আন্নের": "আপনার", "আফনার": "আপনার",
    "আরে": "আমাকে", "আঁরে": "আমাকে", "আমারে": "আমাকে", "আঁরারে": "আমাদের", "হামাক": "আমাকে",
    "ওমার": "তাদের", "তাগের": "তাদের", "হেতেন": "তিনি", "হেতে": "সে", "হেয়": "সে", "হে": "সে",
    "হেইডা": "সেটা", "এইডা": "এটা", "এড্যা": "এটা", "ওইডা": "ওটা", "ওটুক": "ওইটুকু",
    # Verbs & Tense Suffixes
    "খামু": "খাব", "হাইয়্যুম": "খাব", "হাইয়্যুম": "খাব", "হাইতাম": "খেতাম", "খাইতারুম": "খেতে পারব",
    "খাইতে": "খেতে", "যামু": "যাব", "যাইমু": "যাব", "যাইতারুম": "যেতে পারব", "যাইতাম": "যেতাম",
    "যাতি": "যেতে", "আইমু": "আসব", "আইস": "আসো", "আইসে": "এসেছে", "আইছিল": "এসেছিল",
    "করমু": "করব", "করঙ": "করি", "গরিল": "করল", "গইরগে": "করে", "গরা": "করা",
    "করতাছে": "করছে", "করতাছি": "করছি", "লেকতাছি": "লিখছি", "খেলতাছছ": "খেলছিস",
    "হইব": "হবে", "অইব": "হবে", "ওইব": "হবে", "ফরিবো": "হবে", "অবেনে": "হবে তো",
    "অইছে": "হয়েছে", "হইছে": "হয়েছে", "হইয়ে": "হয়ে", "হয়্যা": "হয়ে", "লিছি": "নিয়েছি",
    "কইসিল": "বলেছিল", "কইরা": "করে", "ধইরা": "ধরে", "দেহি": "দেখি", "দেয়া": "দেখা",
    "কিনছিনো": "কিনতাম", "চাইবে": "চাবে", "তাকবো": "থাকবে", "তাকিলো": "রইলো", "নাই": "নেই",
    "হরে": "করে", "বুজো": "বুঝো", "পারলে": "পারলে", "ফাইরলে": "পারলে",
    # Time, Place & Adverbs
    "অহন": "এখন", "অন": "এখন", "এলা": "এখন", "আইজ": "আজ", "আইজকা": "আজকে", "আইজ্জা": "আজকে",
    "কাইল": "কাল", "কাইলকা": "কালকে", "কাইলকে": "কালকে", "ওহনি": "এখনই", "সুমা": "সময়",
    "ওটে": "ওখানে", "থিকা": "থেকে", "তুন": "থেকে", "লগে": "সাথে", "লইজ্ঞা": "জন্য", "ল্যাগ্যা": "জন্য",
    "মইদ্দে": "মধ্যে", "মইদ্ধে": "মধ্যে", "কিল্লাই": "কেন", "কেনে": "কেন", "কী": "কী",
    "বউত": "অনেক", "বেমালা": "অনেক", "হেব্বি": "অনেক", "বেশি": "বেশি",
    # Common Nouns & Adjectives
    "হানি": "পানি", "গেলাস": "গ্লাস", "টিয়া": "টাকা", "টেয়া": "টাকা", "ফাশ": "পাঁচ",
    "ভালা": "ভালো", "গম": "ভালো", "ভাল্লাগে": "ভালো লাগে", "মনডা": "মনটা", "বোনডা": "বোনটা",
    "বইন": "বোন", "গোস্ত": "মাংস", "পিডা": "পিঠা", "চউখ": "চোখ", "ঘর": "বাড়ি",
    "ছেড়িটা": "মেয়েটি", "ছেড়াটা": "ছেলেটি", "মানু": "মানুষ", "ফুশকুনির": "পুকুরপাড়ের",
    "বিয়াত": "বিয়েতে", "কমা": "ক্ষমা", "ফরালেহা": "পড়ালেখা", "হরালেয়া": "পড়ালেখা",
    "খরা": "করা", "নাহি": "নাকি", "চারকি": "চাকরি", "কারেন": "বিদ্যুৎ", "বিলায়": "বিড়াল",
    "বিলাই": "বিড়াল", "রাইতের": "রাতের", "বেলাত": "বেলা", "চাইন": "তো",
    "কাজিয়ার": "ঝগড়ার", "লাই": "নেই", "অফমান": "অপমান", "বন্দু": "বন্ধু", "আচে": "আছে",
    "খাবো": "খাব", "ভাত": "ভাত", "বাউ": "ভাই",
}


def clean_indic_text(text: Any) -> str:
    """Clean URLs and transcription tags while preserving Bengali and Chakma Unicode blocks."""
    if text is None or (isinstance(text, float) and np.isnan(text)):
        return ""
    s = str(text)
    s = _URL_RE.sub(" ", s)
    s = _TAG_RE.sub(" ", s)
    s = _NON_INDIC_RE.sub(" ", s)
    return _WS_RE.sub(" ", s).strip()


def has_indic_token(text: str) -> bool:
    """Return True if text contains at least one Bengali or Chakma Unicode token."""
    return bool(UNICODE_TOKEN_RE.search(text))


def normalize_with_lexicon(text: str) -> tuple[str | None, int]:
    """Word-by-word regional normalization fallback preserving punctuation.

    Returns (normalized_sentence_or_None, number_of_replaced_tokens).
    """
    words = text.split()
    normalized = []
    replaced = 0
    for w in words:
        stripped = w.strip(".,?!।\"'()[]{}")
        if not stripped:
            normalized.append(w)
            continue
        start = w.find(stripped)
        prefix = w[:start]
        suffix = w[start + len(stripped):]
        if stripped in DIALECT_LEXICON:
            normalized.append(f"{prefix}{DIALECT_LEXICON[stripped]}{suffix}")
            replaced += 1
        else:
            normalized.append(w)
    if replaced == 0:
        return None, 0
    return " ".join(normalized), replaced


_COEF_CACHE: dict[tuple[int, int], np.ndarray] = {}


def _extract_coef_matrix(clf: Any) -> np.ndarray | None:
    """Extract and cache linear coefficient matrix from LinearSVC, LogisticRegression, or CalibratedClassifierCV."""
    if hasattr(clf, "coef_"):
        return np.asarray(clf.coef_)
    cal_list = getattr(clf, "calibrated_classifiers_", None)
    if cal_list:
        cache_key = (id(clf), len(cal_list))
        cached = _COEF_CACHE.get(cache_key)
        if cached is not None:
            return cached
        coefs = []
        for cal in cal_list:
            est = getattr(cal, "estimator", None) or getattr(cal, "base_estimator", None)
            if est is not None and hasattr(est, "coef_"):
                coefs.append(np.asarray(est.coef_))
        if coefs:
            avg = np.mean(coefs, axis=0)
            if len(_COEF_CACHE) > 8:
                _COEF_CACHE.clear()
            _COEF_CACHE[cache_key] = avg
            return avg
    return None


def predict_texts_with_probs(model: Any, texts: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """Clean input texts with script-aware preprocessing and return (classes, probability_matrix)."""
    cleaned = [clean_indic_text(t) or str(t).strip() for t in texts]
    classes = np.asarray(model.classes_)
    if hasattr(model, "predict_proba"):
        probs = np.asarray(model.predict_proba(cleaned), dtype=float)
    else:
        scores = np.asarray(model.decision_function(cleaned), dtype=float)
        if scores.ndim == 1:
            scores = np.vstack([-scores, scores]).T
        shifted = scores - np.max(scores, axis=1, keepdims=True)
        exp_s = np.exp(shifted)
        probs = exp_s / np.sum(exp_s, axis=1, keepdims=True)
    return classes, probs


def extract_model_cues(model: Any, query: str, class_idx: int, top_k: int = 4) -> list[tuple[str, float]]:
    """Return top positive word-level cue weights driving the predicted dialect (batched token transform)."""
    if model is None or not hasattr(model, "named_steps"):
        return []
    feat = model.named_steps.get("features")
    clf = model.named_steps.get("clf")
    if feat is None or clf is None:
        return []
    coef_matrix = _extract_coef_matrix(clf)
    if coef_matrix is None:
        return []
    coef_row = coef_matrix[class_idx] if coef_matrix.shape[0] > 1 else coef_matrix[0]

    cleaned_q = clean_indic_text(query)
    seen = set()
    tokens = []
    for raw_tok in cleaned_q.split():
        clean_tok = raw_tok.strip(".,?!।\"'()[]{}")
        if len(clean_tok) < 2 or clean_tok in seen:
            continue
        seen.add(clean_tok)
        tokens.append(clean_tok)
    if not tokens:
        return []

    mat = feat.transform(tokens)
    weights = np.asarray(mat.dot(coef_row)).ravel()
    scored = [(tok, float(w)) for tok, w in zip(tokens, weights) if float(w) > 0.15]
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:top_k]


def build_rag_retriever(
    df_parallel: pd.DataFrame,
    include_splits: tuple[str, ...] = ("train", "validation"),
    max_features: int = 40000,
    min_words: int = 2,
) -> dict[str, Any] | None:
    """Build a script-aware char_wb TF-IDF Dual-Mode Vanilla RAG index over parallel pairs."""
    if df_parallel is None or df_parallel.empty:
        return None
    sub = df_parallel.copy()
    if "split" in sub.columns and include_splits:
        sub = sub[sub["split"].isin(include_splits)]
    sub = sub.dropna(subset=["dialect_text", "standard_bangla"])
    sub["clean_src"] = sub["dialect_text"].astype(str).apply(clean_indic_text)
    sub["clean_tgt"] = sub["standard_bangla"].astype(str).str.strip()
    sub = sub[(sub["clean_src"].str.len() > 0) & (sub["clean_tgt"].str.len() > 0)]
    if min_words > 1:
        sub = sub[sub["clean_src"].str.split().str.len() >= min_words]
    sub = sub.drop_duplicates(subset=["clean_src", "language_or_dialect"]).reset_index(drop=True)
    if sub.empty:
        return None

    vectorizer = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(2, 5),
        max_features=max_features,
        sublinear_tf=True,
    )
    matrix = vectorizer.fit_transform(sub["clean_src"].tolist())

    dialects = sub["language_or_dialect"].astype(str).to_numpy()
    dialect_indices: dict[str, np.ndarray] = {}
    for d in np.unique(dialects):
        dialect_indices[d] = np.flatnonzero(dialects == d)

    return {
        "vectorizer": vectorizer,
        "matrix": matrix,
        "dialects": dialects,
        "dialect_indices": dialect_indices,
        "dialect_text": sub["dialect_text"].astype(str).to_numpy(),
        "standard_bangla": sub["clean_tgt"].to_numpy(),
        "english": sub["english"].fillna("").astype(str).to_numpy() if "english" in sub.columns else np.array([""] * len(sub)),
        "source_dataset": sub["source_dataset"].fillna("").astype(str).to_numpy() if "source_dataset" in sub.columns else np.array([""] * len(sub)),
        "index_size": int(len(sub)),
    }


def retrieve_rag_exemplars(
    rag_bundle: dict[str, Any] | None,
    query: str,
    predicted_dialect: str | None = None,
    mode: str = "unrouted",
    top_k: int = 3,
    min_similarity: float = 0.22,
) -> list[dict[str, Any]]:
    """Retrieve top-k parallel exemplars via cosine similarity (unrouted or classifier-routed)."""
    if not rag_bundle or not query:
        return []
    clean_q = clean_indic_text(query)
    if not clean_q:
        return []
    q_vec = rag_bundle["vectorizer"].transform([clean_q])
    if q_vec.nnz == 0:
        return []
    mat = rag_bundle["matrix"]
    if q_vec.dtype != mat.dtype:
        q_vec = q_vec.astype(mat.dtype, copy=False)

    use_routed = mode == "routed" and predicted_dialect in rag_bundle["dialect_indices"]
    if use_routed:
        cand_idx = rag_bundle["dialect_indices"][predicted_dialect]
        sims = linear_kernel(q_vec, mat[cand_idx]).ravel()
        k = min(top_k, len(sims))
        if k == 0:
            return []
        top_local = np.argpartition(sims, -k)[-k:]
        top_local = top_local[np.argsort(sims[top_local])[::-1]]
        chosen = [(int(cand_idx[i]), float(sims[i])) for i in top_local]
    else:
        sims = linear_kernel(q_vec, mat).ravel()
        k = min(top_k, len(sims))
        if k == 0:
            return []
        top_global = np.argpartition(sims, -k)[-k:]
        top_global = top_global[np.argsort(sims[top_global])[::-1]]
        chosen = [(int(i), float(sims[i])) for i in top_global]

    results = []
    for row_i, sim in chosen:
        if sim < min_similarity:
            continue
        results.append({
            "dialect": str(rag_bundle["dialects"][row_i]),
            "dialect_text": str(rag_bundle["dialect_text"][row_i]),
            "standard_bangla": str(rag_bundle["standard_bangla"][row_i]),
            "english": str(rag_bundle["english"][row_i]).strip(),
            "similarity": sim,
            "source_dataset": str(rag_bundle["source_dataset"][row_i]),
            "mode": "routed" if use_routed else "unrouted",
        })
    return results
