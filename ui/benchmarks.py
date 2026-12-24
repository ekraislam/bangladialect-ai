"""Verified benchmark tables, ablation metrics, error pairs, and figure metadata from the study."""

import json
import os

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_META_PATH = os.path.join(_ROOT_DIR, "models", "model_metadata.json")

# Fallback metadata matching our upgraded 5-fold Platt-calibrated Word+Char-WB LinearSVC model
_DEFAULT_LIVE_MODEL_INFO = {
    "name": "Word+Char-WB TF-IDF + Calibrated LinearSVC (5-fold Sigmoid)",
    "file": "models/baseline_dialect_model.joblib",
    "test_samples": 11072,
    "accuracy": 85.44,
    "macro_f1": 83.25,
    "weighted_f1": 85.42,
    "features": "Word Unicode TF-IDF (1–3, 30k) + Char-WB TF-IDF (2–5, 45k)",
}


def _load_live_model_info() -> dict:
    info = dict(_DEFAULT_LIVE_MODEL_INFO)
    if os.path.exists(_META_PATH):
        try:
            with open(_META_PATH, "r", encoding="utf-8") as fh:
                loaded = json.load(fh)
            for k in (
                "name",
                "file",
                "test_samples",
                "accuracy",
                "macro_precision",
                "macro_recall",
                "macro_f1",
                "weighted_f1",
                "runtime_s",
                "model_size_mb",
                "ref_linear_svc",
                "per_class",
                "top_confusion_pairs",
            ):
                if k in loaded:
                    info[k] = loaded[k]
        except Exception:
            pass
    return info


LIVE_MODEL_INFO = _load_live_model_info()

_BN_CLASS_NAMES = {
    "Chakma": ("Chakma", "চাঙমা (চাকমা)"),
    "Chittagonian": ("Chittagonian", "চাটগাঁইয়া"),
    "Barishali": ("Barishali", "বরিশাইল্লা"),
    "Sylheti": ("Sylheti", "সিলেটি"),
    "Narail": ("Narail", "নড়াইল"),
    "Noakhailla": ("Noakhailla", "নোয়াখাইল্লা"),
    "Standard_Bangla": ("Standard Bengali", "প্রমিত বাংলা"),
    "Rangpuri": ("Rangpuri", "রংপুরী"),
    "Kishoreganj": ("Kishoreganj", "কিশোরগঞ্জ"),
    "Mymensingh": ("Mymensingh", "ময়মনসিংহ"),
    "Rajshahi": ("Rajshahi", "রাজশাহী"),
    "Tangail": ("Tangail", "টাঙ্গাইল"),
    "Narsingdi": ("Narsingdi", "নরসিংদী"),
}

# Full 10-Model Dialect Identification Benchmark (n=11,072 cleaned test sentences, 13 classes)
MODEL_BENCHMARK_ROWS = [
    {
        "Model Family": "Sparse Linear Fusion",
        "Model": "Word+Char-WB TF-IDF + Cal. LinearSVC (Live, cv=5)",
        "Short": "Cal. LinearSVC",
        "Accuracy (%)": 85.44,
        "Macro-P (%)": 84.26,
        "Macro-R (%)": 82.53,
        "Macro-F1 (%)": 83.25,
        "Weighted-F1 (%)": 85.42,
        "Time (s)": 23.15,
        "Best": True,
    },
    {
        "Model Family": "Sparse Linear Fusion",
        "Model": "Word+Char-WB TF-IDF + LinearSVC (Ref, C=0.45)",
        "Short": "Ref LinearSVC",
        "Accuracy (%)": 85.28,
        "Macro-P (%)": 82.92,
        "Macro-R (%)": 83.35,
        "Macro-F1 (%)": 83.10,
        "Weighted-F1 (%)": 85.33,
        "Time (s)": 9.68,
        "Best": False,
    },
    {
        "Model Family": "Sparse Linear Fusion",
        "Model": "Word+Char-WB TF-IDF + LogisticRegression (Bal.)",
        "Short": "LogisticReg",
        "Accuracy (%)": 85.17,
        "Macro-P (%)": 82.98,
        "Macro-R (%)": 83.37,
        "Macro-F1 (%)": 83.13,
        "Weighted-F1 (%)": 85.25,
        "Time (s)": 35.94,
        "Best": False,
    },
    {
        "Model Family": "Probabilistic ML",
        "Model": "Word+Char TF-IDF + ComplementNB",
        "Short": "ComplementNB",
        "Accuracy (%)": 80.21,
        "Macro-P (%)": 79.75,
        "Macro-R (%)": 74.76,
        "Macro-F1 (%)": 76.14,
        "Weighted-F1 (%)": 79.85,
        "Time (s)": 8.12,
        "Best": False,
    },
    {
        "Model Family": "Pretrained Transformer",
        "Model": "BanglaBERT (Fine-Tuned, T4 GPU, 3 ep.)",
        "Short": "BanglaBERT",
        "Accuracy (%)": 78.82,
        "Macro-P (%)": 0.0,
        "Macro-R (%)": 0.0,
        "Macro-F1 (%)": 77.57,
        "Weighted-F1 (%)": 78.85,
        "Time (s)": 610.90,
        "Best": False,
    },
    {
        "Model Family": "Probabilistic ML",
        "Model": "Word TF-IDF (1–2) + MultinomialNB",
        "Short": "MultinomialNB",
        "Accuracy (%)": 78.77,
        "Macro-P (%)": 81.02,
        "Macro-R (%)": 70.67,
        "Macro-F1 (%)": 73.06,
        "Weighted-F1 (%)": 78.16,
        "Time (s)": 1.55,
        "Best": False,
    },
    {
        "Model Family": "Deep Neural (RNN)",
        "Model": "PyTorch BiLSTM (Mean+Max Pool, 10 ep.)",
        "Short": "BiLSTM",
        "Accuracy (%)": 77.26,
        "Macro-P (%)": 73.69,
        "Macro-R (%)": 75.47,
        "Macro-F1 (%)": 74.29,
        "Weighted-F1 (%)": 77.28,
        "Time (s)": 83.78,
        "Best": False,
    },
    {
        "Model Family": "Deep Neural (RNN)",
        "Model": "PyTorch BiGRU (Mean+Max Pool, 10 ep.)",
        "Short": "BiGRU",
        "Accuracy (%)": 77.02,
        "Macro-P (%)": 72.93,
        "Macro-R (%)": 75.15,
        "Macro-F1 (%)": 73.65,
        "Weighted-F1 (%)": 77.06,
        "Time (s)": 101.78,
        "Best": False,
    },
    {
        "Model Family": "Pretrained Transformer",
        "Model": "XLM-RoBERTa-base (Fine-Tuned, T4 GPU, 3 ep.)",
        "Short": "XLM-R-base",
        "Accuracy (%)": 76.99,
        "Macro-P (%)": 0.0,
        "Macro-R (%)": 0.0,
        "Macro-F1 (%)": 75.41,
        "Weighted-F1 (%)": 77.07,
        "Time (s)": 1096.00,
        "Best": False,
    },
    {
        "Model Family": "Deep Neural (CNN)",
        "Model": "PyTorch TextCNN (k∈{2,3,4}, 10 ep.)",
        "Short": "TextCNN",
        "Accuracy (%)": 76.87,
        "Macro-P (%)": 73.57,
        "Macro-R (%)": 75.11,
        "Macro-F1 (%)": 74.11,
        "Weighted-F1 (%)": 76.83,
        "Time (s)": 53.16,
        "Best": False,
    },
]

# Paper Table I: Unicode Tokenization Ablation
TOKENIZATION_ABLATION_ROWS = [
    {
        "Preprocessing & Tokenizer": "Raw + Default Regex (\\b\\w\\w+\\b)",
        "MNB Acc (%)": 57.11,
        "MNB Macro-F1 (%)": 46.50,
        "LinearSVC Acc (%)": 57.27,
        "LinearSVC Macro-F1 (%)": 50.27,
        "Best": False,
    },
    {
        "Preprocessing & Tokenizer": "Cleaned + Default Regex (\\b\\w\\w+\\b)",
        "MNB Acc (%)": 57.11,
        "MNB Macro-F1 (%)": 46.50,
        "LinearSVC Acc (%)": 57.27,
        "LinearSVC Macro-F1 (%)": 50.27,
        "Best": False,
    },
    {
        "Preprocessing & Tokenizer": "Cleaned + Script-Aware Unicode T_uni (Ours)",
        "MNB Acc (%)": 78.77,
        "MNB Macro-F1 (%)": 73.06,
        "LinearSVC Acc (%)": 79.08,
        "LinearSVC Macro-F1 (%)": 75.67,
        "Best": True,
    },
]

# Paper Table II: Feature Granularity Ablation (Balanced LinearSVC)
FEATURE_ABLATION_ROWS = [
    {"Stage": "1. BoW Unigram+Bigram (Unicode)", "Accuracy (%)": 77.92, "Macro-P (%)": 74.24, "Macro-R (%)": 75.08, "Macro-F1 (%)": 74.51, "Best": False},
    {"Stage": "2. Word TF-IDF (1–3, Unicode)", "Accuracy (%)": 78.85, "Macro-P (%)": 74.73, "Macro-R (%)": 76.26, "Macro-F1 (%)": 75.30, "Best": False},
    {"Stage": "3. Char TF-IDF (2–5)", "Accuracy (%)": 83.29, "Macro-P (%)": 80.25, "Macro-R (%)": 81.54, "Macro-F1 (%)": 80.82, "Best": False},
    {"Stage": "4. Word (1–3) + Char (2–5) Fusion", "Accuracy (%)": 84.41, "Macro-P (%)": 81.74, "Macro-R (%)": 82.22, "Macro-F1 (%)": 81.94, "Best": False},
    {"Stage": "5. Char-WB TF-IDF (2–5)", "Accuracy (%)": 84.66, "Macro-P (%)": 82.25, "Macro-R (%)": 83.19, "Macro-F1 (%)": 82.67, "Best": False},
    {"Stage": "6. Word (1–3) + Char-WB (2–5) [Proposed]", "Accuracy (%)": 85.28, "Macro-P (%)": 82.92, "Macro-R (%)": 83.35, "Macro-F1 (%)": 83.10, "Best": True},
]

# Per-Class Evaluation: loaded live from models/model_metadata.json (85.44% Calibrated LinearSVC), paper fallback
_PAPER_PER_CLASS_ROWS = [
    {"Dialect / Language": "Chakma", "Bangla Name": "চাঙমা (চাকমা)", "Precision (%)": 99.95, "Recall (%)": 100.00, "F1-Score (%)": 99.97, "Support": 1827},
    {"Dialect / Language": "Chittagonian", "Bangla Name": "চাটগাঁইয়া", "Precision (%)": 95.69, "Recall (%)": 89.41, "F1-Score (%)": 92.44, "Support": 1341},
    {"Dialect / Language": "Barishali", "Bangla Name": "বরিশাইল্লা", "Precision (%)": 88.07, "Recall (%)": 87.93, "F1-Score (%)": 88.00, "Support": 613},
    {"Dialect / Language": "Sylheti", "Bangla Name": "সিলেটি", "Precision (%)": 87.96, "Recall (%)": 87.32, "F1-Score (%)": 87.64, "Support": 544},
    {"Dialect / Language": "Narail", "Bangla Name": "নড়াইল", "Precision (%)": 85.55, "Recall (%)": 85.31, "F1-Score (%)": 85.43, "Support": 1103},
    {"Dialect / Language": "Noakhailla", "Bangla Name": "নোয়াখাইল্লা", "Precision (%)": 82.10, "Recall (%)": 86.22, "F1-Score (%)": 84.11, "Support": 399},
    {"Dialect / Language": "Standard Bengali", "Bangla Name": "প্রমিত বাংলা", "Precision (%)": 79.66, "Recall (%)": 88.17, "F1-Score (%)": 83.70, "Support": 693},
    {"Dialect / Language": "Rangpuri", "Bangla Name": "রংপুরী", "Precision (%)": 81.62, "Recall (%)": 82.33, "F1-Score (%)": 81.98, "Support": 917},
    {"Dialect / Language": "Kishoreganj", "Bangla Name": "কিশোরগঞ্জ", "Precision (%)": 82.02, "Recall (%)": 78.57, "F1-Score (%)": 80.26, "Support": 1353},
    {"Dialect / Language": "Mymensingh", "Bangla Name": "ময়মনসিংহ", "Precision (%)": 76.66, "Recall (%)": 77.66, "F1-Score (%)": 77.16, "Support": 461},
    {"Dialect / Language": "Rajshahi", "Bangla Name": "রাজশাহী", "Precision (%)": 76.92, "Recall (%)": 74.63, "F1-Score (%)": 75.76, "Support": 134},
    {"Dialect / Language": "Tangail", "Bangla Name": "টাঙ্গাইল", "Precision (%)": 70.82, "Recall (%)": 75.76, "F1-Score (%)": 73.21, "Support": 817},
    {"Dialect / Language": "Narsingdi", "Bangla Name": "নরসিংদী", "Precision (%)": 70.96, "Recall (%)": 70.23, "F1-Score (%)": 70.60, "Support": 870},
]


def _build_live_per_class_rows() -> list[dict]:
    raw_pc = LIVE_MODEL_INFO.get("per_class")
    if not raw_pc:
        return list(_PAPER_PER_CLASS_ROWS)
    rows = []
    for item in raw_pc:
        lbl = item["label"]
        en_name, bn_name = _BN_CLASS_NAMES.get(lbl, (lbl, lbl))
        rows.append({
            "Dialect / Language": en_name,
            "Bangla Name": bn_name,
            "Precision (%)": float(item["precision_pct"]),
            "Recall (%)": float(item["recall_pct"]),
            "F1-Score (%)": float(item["f1_pct"]),
            "Support": int(item["support"]),
        })
    rows.sort(key=lambda r: r["F1-Score (%)"], reverse=True)
    return rows


PER_CLASS_ROWS = _build_live_per_class_rows()

# Top Confusion Pairs loaded live from models/model_metadata.json (Calibrated LinearSVC, 85.44%)
def _build_live_confusion_pairs() -> list[dict]:
    fallback = [
        {"Pair": "Narsingdi → Kishoreganj", "Errors": 123, "Rate (%)": 14.14, "Cluster": "Central–Haor"},
        {"Pair": "Kishoreganj → Narsingdi", "Errors": 104, "Rate (%)": 7.69, "Cluster": "Central–Haor"},
        {"Pair": "Narsingdi → Tangail", "Errors": 67, "Rate (%)": 7.70, "Cluster": "Central–Haor"},
        {"Pair": "Tangail → Kishoreganj", "Errors": 52, "Rate (%)": 6.36, "Cluster": "Central–Haor"},
        {"Pair": "Tangail → Rangpuri", "Errors": 49, "Rate (%)": 6.00, "Cluster": "North–Central"},
        {"Pair": "Tangail → Narsingdi", "Errors": 48, "Rate (%)": 5.88, "Cluster": "Central–Haor"},
        {"Pair": "Mymensingh → Std. Bangla", "Errors": 45, "Rate (%)": 9.76, "Cluster": "Std. Proximity"},
    ]
    raw_cp = LIVE_MODEL_INFO.get("top_confusion_pairs")
    if not raw_cp:
        return fallback
    rows = []
    haor = {"Kishoreganj", "Narsingdi", "Tangail"}
    for item in raw_cp:
        pair = str(item["Pair"]).replace("Standard_Bangla", "Std. Bangla")
        parts = [p.strip() for p in pair.split("→")]
        if "Std. Bangla" in parts:
            clus = "Std. Proximity"
        elif len(parts) == 2 and parts[0] in haor and parts[1] in haor:
            clus = "Central–Haor"
        else:
            clus = "Regional"
        rows.append({"Pair": pair, "Errors": int(item["Errors"]), "Rate (%)": float(item["Rate (%)"]), "Cluster": clus})
    return rows


TOP_CONFUSION_PAIRS = _build_live_confusion_pairs()

# Leak-Free Dual-Mode Vanilla RAG MT Benchmark (loaded from results/step1_audit_metrics.json)
LIVE_RAG_INDEX_SIZE = 42775
_STEP1_PATH = os.path.join(_ROOT_DIR, "results", "step1_audit_metrics.json")


def _load_step1_audit() -> dict:
    if os.path.exists(_STEP1_PATH):
        try:
            with open(_STEP1_PATH, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            pass
    return {}


STEP1_AUDIT = _load_step1_audit()


def _build_rag_lf_rows() -> list[dict]:
    fallback = [
        {"Variety": "Sylheti", "Unrouted chrF++": 86.95, "Routed chrF++": 29.30, "Unrouted BLEU": 74.98, "Routed BLEU": 10.22, "Unrouted Dial@1 (%)": 7.28},
        {"Variety": "Barishali", "Unrouted chrF++": 86.25, "Routed chrF++": 30.37, "Unrouted BLEU": 74.65, "Routed BLEU": 10.13, "Unrouted Dial@1 (%)": 10.19},
        {"Variety": "Mymensingh", "Unrouted chrF++": 83.46, "Routed chrF++": 32.60, "Unrouted BLEU": 67.35, "Routed BLEU": 11.34, "Unrouted Dial@1 (%)": 13.08},
        {"Variety": "Chittagonian", "Unrouted chrF++": 70.05, "Routed chrF++": 66.35, "Unrouted BLEU": 57.71, "Routed BLEU": 56.55, "Unrouted Dial@1 (%)": 77.54},
        {"Variety": "Noakhailla", "Unrouted chrF++": 39.03, "Routed chrF++": 23.52, "Unrouted BLEU": 24.40, "Routed BLEU": 4.93, "Unrouted Dial@1 (%)": 45.11},
        {"Variety": "Chakma", "Unrouted chrF++": 31.55, "Routed chrF++": 31.55, "Unrouted BLEU": 18.04, "Routed BLEU": 18.04, "Unrouted Dial@1 (%)": 100.00},
        {"Variety": "Overall", "Unrouted chrF++": 59.29, "Routed chrF++": 47.33, "Unrouted BLEU": 46.20, "Routed BLEU": 33.62, "Unrouted Dial@1 (%)": 72.24},
    ]
    rag_lf = STEP1_AUDIT.get("rag_mt_evaluation", {}).get("leak_free_test")
    if not rag_lf:
        return fallback
    u, r = rag_lf["unrouted"], rag_lf["routed"]
    order = ["Sylheti", "Barishali", "Mymensingh", "Chittagonian", "Noakhailla", "Chakma"]
    rows = []
    for d in order:
        du, dr = u["per_dialect"][d], r["per_dialect"][d]
        rows.append({
            "Variety": d,
            "Unrouted chrF++": float(du["chrf_pp"]),
            "Routed chrF++": float(dr["chrf_pp"]),
            "Unrouted BLEU": float(du["sacrebleu_intl"]),
            "Routed BLEU": float(dr["sacrebleu_intl"]),
            "Unrouted Dial@1 (%)": float(du["dial_at_1_pct"]),
        })
    uo, ro = u["overall"], r["overall"]
    rows.append({
        "Variety": "Overall",
        "Unrouted chrF++": float(uo["chrf_pp"]),
        "Routed chrF++": float(ro["chrf_pp"]),
        "Unrouted BLEU": float(uo["sacrebleu_intl"]),
        "Routed BLEU": float(ro["sacrebleu_intl"]),
        "Unrouted Dial@1 (%)": float(uo["dial_at_1_pct"]),
    })
    return rows


RAG_BENCHMARK_ROWS = _build_rag_lf_rows()

# Peer-Reviewed Source Corpora (from README.md & main.tex)
SOURCE_CORPORA_ROWS = [
    {
        "Benchmark / Study": "ChatgaiyyaBench",
        "Authors / Source": "Zaman et al. (Hugging Face: AsifZaman1912/ChatgaiyyaBench)",
        "Dialects Covered": "Chittagonian",
        "Contribution in Master": "30,250 unique parallel pairs (after deduplication)",
        "Script": "Bengali",
    },
    {
        "Benchmark / Study": "Vashantor Benchmark",
        "Authors / Source": "Faria / Mukaffi et al. (zmsali/bangla-dialect-normalization)",
        "Dialects Covered": "Barishali, Chittagonian, Mymensingh, Noakhailla, Sylheti",
        "Contribution in Master": "12,496 parallel pairs + English & Banglish",
        "Script": "Bengali",
    },
    {
        "Benchmark / Study": "ChakmaNMT",
        "Authors / Source": "Amlan et al. (amlan107/chakma-nmt-complete-dataset)",
        "Dialects Covered": "Chakma (Indigenous)",
        "Contribution in Master": "14,777 parallel pairs + 12,311 classification sentences",
        "Script": "Chakma (U+11100–U+1114F)",
    },
    {
        "Benchmark / Study": "BanglaDial",
        "Authors / Source": "Mahi et al. (GitHub: Mehraj-Hossain-Mahi/BanglaDial)",
        "Dialects Covered": "11 Regional Dialects + Standard Bengali",
        "Contribution in Master": "61,523 classification sentences",
        "Script": "Bengali",
    },
    {
        "Benchmark / Study": "BanglaDialecto",
        "Authors / Source": "Ahad / Samin et al. (GitHub: jawad-ibn-ahad/BanglaDialecto)",
        "Dialects Covered": "Noakhailla",
        "Contribution in Master": "2,496 parallel normalization pairs (unique after dedup)",
        "Script": "Bengali",
    },
]

# Neural Sequence Models Summary (10 epochs, OneCycleLR, Masked Mean+Max Pool)
NEURAL_MODELS_SUMMARY = [
    {
        "Architecture": "PyTorch TextCNN",
        "Config": "64-D Embed · Conv1D k∈{2,3,4} (64 filters each) · Global MaxPool",
        "Test Acc (%)": 76.87,
        "Macro-F1 (%)": 74.11,
        "Runtime (s)": 53.16,
    },
    {
        "Architecture": "PyTorch BiGRU",
        "Config": "64-D Embed · Bidirectional GRU (H=64×2) · Masked Mean+Max Pool",
        "Test Acc (%)": 77.02,
        "Macro-F1 (%)": 73.65,
        "Runtime (s)": 101.78,
    },
    {
        "Architecture": "PyTorch BiLSTM",
        "Config": "64-D Embed · Bidirectional LSTM (H=64×2) · Masked Mean+Max Pool",
        "Test Acc (%)": 77.26,
        "Macro-F1 (%)": 74.29,
        "Runtime (s)": 83.78,
    },
]

FIGURE_META = {
    "fig1": {
        "file": "fig1_system_architecture.png",
        "badge": "FIG 01",
        "title": "সিস্টেম আর্কিটেকচার",
        "tag": "4-Stage Pipeline",
        "caption": "৫ কর্পাস একত্রীকরণ, ইউনিকোড ক্লিনিং, Sparse বনাম Neural মডেলিং ও Dual-Mode RAG অনুবাদ।",
    },
    "fig2": {
        "file": "fig2_dataset_analysis.png",
        "badge": "FIG 02",
        "title": "কর্পাস অডিট ও শ্রেণি ভারসাম্য",
        "tag": "73.8k Clean",
        "caption": "১৩ শ্রেণির স্প্লিট (Chakma–Rajshahi ১৩.৮৬:১ অনুপাত), ৬০,০১৯ প্যারালাল জোড়া ও বাক্যের দৈর্ঘ্য।",
    },
    "fig3": {
        "file": "fig3_tokenization_and_neural.png",
        "badge": "FIG 03",
        "title": "ইউনিকোড টোকেনাইজেশন ও নিউরাল এনকোডার",
        "tag": "+25.4% F1 Fix",
        "caption": "ডিফল্ট regex সমস্যা সমাধানকারী Unicode pattern ও Sparse বনাম Neural আর্কিটেকচার।",
    },
    "fig4": {
        "file": "fig4_rag_architecture.png",
        "badge": "FIG 04",
        "title": "ডুয়াল-মোড RAG পাইপলাইন",
        "tag": "42,775 Live Index",
        "caption": "Mode A (Cross-Dialect প্রমিত বাংলা) বনাম Mode B (Routed উপভাষা শৈলী) ও লেক্সিকন ফলব্যাক।",
    },
    "fig5": {
        "file": "fig5_ablation_and_models.png",
        "badge": "FIG 05",
        "title": "অ্যাব্লেশন স্টাডি ও ১০-মডেল বেঞ্চমার্ক",
        "tag": "85.44% Acc",
        "caption": "Unicode ও Feature অ্যাব্লেশন এবং Sparse, Neural ও Pretrained Transformer (BanglaBERT, XLM-R)-এর তুলনা।",
    },
    "fig6": {
        "file": "fig6_dl_learning_curves.png",
        "badge": "FIG 06",
        "title": "ডিপ লার্নিং লার্নিং কার্ভ (১০ ইপক)",
        "tag": "TextCNN · RNN",
        "caption": "TextCNN, BiLSTM ও BiGRU মডেলের ১০ ইপকের Accuracy ও Macro-F1 কনভার্জেন্স।",
    },
    "fig7": {
        "file": "fig7_confusion_matrix.png",
        "badge": "FIG 07",
        "title": "১৩×১৩ কনফিউশন ম্যাট্রিক্স (Cal. LinearSVC)",
        "tag": "85.44% Live",
        "caption": "লাইভ Calibrated LinearSVC (১১,০৭২ টেস্ট): নরসিংদী → কিশোরগঞ্জ (১৪%), কিশোরগঞ্জ → নরসিংদী (৮%) ও প্রমিত নৈকট্য।",
    },
    "fig8": {
        "file": "fig8_per_class_and_rag.png",
        "badge": "FIG 08",
        "title": "প্রতি-শ্রেণি স্কোর ও Leak-Free RAG (chrF++)",
        "tag": "13 Classes · RAG",
        "caption": "১৩ শ্রেণির লাইভ P/R/F1 (Chakma ১০০.০% – Narsingdi ৬৯.৮%) এবং ৩,৭৫৩ অদেখা কুয়েরিতে Unrouted vs Routed chrF++।",
    },
    "fig9": {
        "file": "fig9_studio_interface.png",
        "badge": "FIG 09",
        "title": "BanglaDialect Studio ওয়েব ইন্টারফেস",
        "tag": "Live App",
        "caption": "ইন্টারেক্টিভ শনাক্তকরণ, সূচক শব্দ ব্যাখ্যা, প্রমিত রূপান্তর ও নিউরাল ভয়েসসহ ডেপ্লয়েড স্টুডিও।",
    },
}
