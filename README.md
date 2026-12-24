# 🇧🇩 BanglaLRL-Master: Multi-Dialect & Low-Resource Language Benchmark Dataset

A comprehensive, research-grade, consolidated benchmark corpus for low-resource languages and regional dialects of Bangladesh.

---

## 📌 1. Dataset Overview

This dataset consolidates authentic, peer-reviewed, and community-verified corpora into three unified, research-ready formats:

| Dataset File | Format | Total Records | Purpose |
| :--- | :--- | :--- | :--- |
| [`data/master_parallel_corpus.csv`](data/master_parallel_corpus.csv) | CSV / Parquet | **60,019** pairs | Machine Translation (NMT), Normalization, Cross-Lingual Evaluation |
| [`data/master_dialect_classification.csv`](data/master_dialect_classification.csv) | CSV / Parquet | **73,834** sentences | Dialect Identification (DID), Classification, Domain Adaptation |
| [`data/master_llm_instruction_dataset.jsonl`](data/master_llm_instruction_dataset.jsonl) | JSONL / Parquet (ZSTD cache) | **120,038** pairs | LLM Fine-Tuning (Llama-3, Gemma, Mistral), Zero/Few-shot Benchmark |

---

## 🗺️ 2. Languages & Regional Dialects Covered

### A. Regional Dialects (উপভাষা)
1. **Chittagonian (চাটগাঁইয়া)** — 32,750 parallel pairs, 8,735 classification sentences
2. **Noakhailla (নোয়াখাইল্লা)** — 4,995 parallel pairs, 2,498 classification sentences
3. **Barishali (বরিশাইল্লা)** — 2,499 parallel pairs, 4,146 classification sentences
4. **Sylheti (সিলেটি)** — 2,499 parallel pairs, 3,798 classification sentences
5. **Mymensingh (ময়মনসিংহ)** — 2,499 parallel pairs, 3,212 classification sentences
6. **Rangpuri (রংপুরী)** — 5,902 classification sentences
7. **Kishoreganj (কিশোরগঞ্জ)** — 8,745 classification sentences
8. **Narail (নড়াইল)** — 7,828 classification sentences
9. **Narsingdi (নরসিংদী)** — 5,858 classification sentences
10. **Tangail (টাঙ্গাইল)** — 5,517 classification sentences
11. **Rajshahi (রাজশাহী)** — 888 classification sentences

### B. Indigenous / Tribal Languages (ক্ষুদ্র নৃগোষ্ঠীর ভাষা)
* **Chakma (চাঙমা / 𑄌𑄋𑄴𑄟)** — **14,777 parallel pairs** and **12,311 classification sentences** in authentic Chakma Unicode script mapped to Standard Bengali and English.

### C. Standard Bengali (প্রমিত বাংলা)
* Reference standard texts for ground truth normalization and translation.

---

## 📊 3. Dataset Schemas

### 3.1 Master Parallel Corpus (`master_parallel_corpus.csv` / `.parquet`)
| Column | Description | Example |
| :--- | :--- | :--- |
| `id` | Unique ID | `PAR_000001` |
| `language_or_dialect` | Dialect or Language name | `Chittagonian` |
| `category` | Regional Dialect / Indigenous Language | `Regional Dialect` |
| `script` | Bengali / Chakma Script | `Bengali` |
| `dialect_text` | Source sentence in dialect | `অ্যাঁই ভাত ন হাইয়্যুম অ্যাঁর মনত জ্বালা` |
| `standard_bangla` | Target sentence in Standard Bengali | `আমি ভাত খাবো না রাগ করছি আমার মনে জ্বালা` |
| `english` | English translation (where available) | `I will not eat rice, I am angry...` |
| `dialect_banglish` | Romanized/Banglish text (where available) | `Aai bhat no haiyum...` |
| `source_dataset` | Original authentic source | `ChatgaiyyaBench` |
| `split` | Pre-defined split | `train` (80%), `validation` (10%), `test` (10%) |

### 3.2 Master Classification Corpus (`master_dialect_classification.csv`)
| Column | Description |
| :--- | :--- |
| `id` | Unique ID (`CLS_000001`) |
| `text` | Dialect sentence |
| `label` | Region / Dialect label (13 classes) |
| `category` | `Regional Dialect`, `Indigenous Language`, or `Standard Bengali` |
| `source_dataset` | Original source corpus |
| `split` | `train` (85%), `test` (15%) |

### 3.3 LLM Instruction Dataset (`master_llm_instruction_dataset.jsonl`)
Standard Alpaca instruction format:
```json
{
  "instruction": "নিচের Chittagonian ভাষার বাক্যটিকে প্রমিত বাংলায় (Standard Bengali) রূপান্তর বা অনুবাদ করুন।",
  "input": "অ্যাঁই ভাত ন হাইয়্যুম অ্যাঁর মনত জ্বালা",
  "output": "আমি ভাত খাবো না রাগ করছি আমার মনে জ্বালা",
  "task": "dialect_to_standard_translation",
  "dialect": "Chittagonian",
  "split": "train"
}
```

---

## 🚀 4. How to Use

### Launch Interactive Web Studio (Streamlit):
```bash
python -m streamlit run app.py
```
Open `http://localhost:8501` in your browser (`.streamlit/config.toml` sets `showEmailPrompt=false` and `gatherUsageStats=false`).

### Quick Exploration:
```bash
python scripts/explore_dataset.py
```

### Loading in Python (Pandas):
```python
import pandas as pd

# Load parallel dataset
df_parallel = pd.read_parquet("data/master_parallel_corpus.parquet")
print(df_parallel.head())

# Load classification dataset
df_cls = pd.read_parquet("data/master_dialect_classification.parquet")
print(df_cls['label'].value_counts())
```

### Train the Upgraded Live Model (Word + Char-WB TF-IDF + 5-Fold Calibrated LinearSVC):
```bash
python scripts/train_baseline.py
```
* **Cleaned Split:** 62,740 train / 11,072 test across 13 classes (Bengali + Chakma Unicode `T_uni`).
* **Paper Ref `LinearSVC(C=0.45)`:** **85.28%** Accuracy · **83.10%** Macro-F1 · **85.33%** Weighted-F1 (9.68s).
* **Live Production `Calibrated LinearSVC (cv=5)`:** **85.44%** Accuracy · **83.25%** Macro-F1 · **85.42%** Weighted-F1 (23.15s) — saved to `models/baseline_dialect_model.joblib` with verified metrics in `models/model_metadata.json`.

### Key Studio & Project Modules:
* [`core_nlp.py`](core_nlp.py) — Shared multi-script Unicode cleaner/tokenizer, expanded regional lexicon fallback, cached coefficient word-cue explainability, and Dual-Mode Vanilla RAG retriever (`unrouted` / `routed`, dtype-matched `float32`).
* [`app.py`](app.py) — Interactive Translation Studio (equal side-by-side single mode, full-width 2-column batch grid, live Dual-Mode RAG fallback, neural male TTS via `edge-tts` — `bn-BD-PradeepNeural` / `en-US-AndrewNeural` with `gTTS` fallback & native `st.audio`, `.txt`/`.csv` batch uploader, and CSV download confirmation).
* [`ui/`](ui/) — Modular theme tokens (`theme.py`), Dataset Explorer (`dataset_explorer.py`, fast Parquet loader for 120k LLM pairs), Model Analytics (`model_analytics.py`, lazy `st.segmented_control` sub-tabs synced live with `models/model_metadata.json`), and verified benchmark tables (`benchmarks.py`).
* **Precomputed Speed Caches:** `models/rag_index.joblib` (`17.16 MB`, `42,775` cleaned multi-word parallel pairs) and `data/master_llm_instruction_dataset.parquet` (`3.59 MB`, ZSTD cache for `120,038` JSONL records).
* [`BanglaDialect_Colab_Kaggle.ipynb`](BanglaDialect_Colab_Kaggle.ipynb) — Complete single-file executed Colab notebook containing the full end-to-end NLP lab & project code (Parts I–IX).

---

## 📚 5. Authentic Sources & Citations

This master benchmark aggregates and standardizes the following peer-reviewed works:

1. **ChatgaiyyaBench**:
   * *Citation:* Zaman, A., et al. "ChatgaiyyaBench: A Benchmark for Chittagonian Dialect NLP". Hugging Face: `AsifZaman1912/ChatgaiyyaBench`.
2. **Vashantor Benchmark**:
   * *Citation:* Mukaffi, M. Z., Ali, Z. M. S., et al. "Vashantor: A Large-scale Multilingual Benchmark Dataset for Bengali Regional Dialects". Hugging Face: `zmsali/bangla-dialect-normalization`.
3. **ChakmaNMT**:
   * *Citation:* Amlan, A., et al. "Neural Machine Translation for Low-Resource Chakma Language". Hugging Face: `amlan107/chakma-nmt-complete-dataset`.
4. **BanglaDial**:
   * *Citation:* Mahi, M. H., et al. "BanglaDial: A Merged and Imbalanced Text Dataset for Bengali Regional Dialect Analysis". GitHub: `Mehraj-Hossain-Mahi/BanglaDial`.
5. **BanglaDialecto**:
   * *Citation:* Ahad, J. I., et al. "BanglaDialecto: Speech & Parallel Normalization for Dialects of Bangladesh". GitHub: `jawad-ibn-ahad/BanglaDialecto`.

---

## ⚖️ 6. License & Ethics
* **Codebase & Studio UI:** Licensed under the [MIT License](LICENSE).
* **Dataset & Citations:** Intended for non-commercial academic research, linguistic preservation, and AI benchmarking. Please cite the respective original research works when publishing papers using this master dataset.
