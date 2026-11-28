# 🇧🇩 BanglaLRL-Master: Multi-Dialect & Low-Resource Language Benchmark Dataset

A comprehensive, research-grade, consolidated benchmark corpus for low-resource languages and regional dialects of Bangladesh.

---

## 📌 1. Dataset Overview

This dataset consolidates authentic, peer-reviewed, and community-verified corpora into three unified, research-ready formats:

| Dataset File | Format | Total Records | Purpose |
| :--- | :--- | :--- | :--- |
| [`data/master_parallel_corpus.csv`](data/master_parallel_corpus.csv) | CSV / Parquet | **60,019** pairs | Machine Translation (NMT), Normalization, Cross-Lingual Evaluation |
| [`data/master_dialect_classification.csv`](data/master_dialect_classification.csv) | CSV / Parquet | **73,834** sentences | Dialect Identification (DID), Classification, Domain Adaptation |
| [`data/master_llm_instruction_dataset.jsonl`](data/master_llm_instruction_dataset.jsonl) | JSONL (Alpaca) | **120,038** pairs | LLM Fine-Tuning (Llama-3, Gemma, Mistral), Zero/Few-shot Benchmark |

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

### Running the Baseline Model:
```bash
python scripts/train_baseline.py
```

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
