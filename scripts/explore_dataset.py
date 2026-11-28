"""
Explore Dataset Script
Quick inspection and summary statistics for the compiled Bengali Low-Resource Language & Dialect Dataset.
"""

import os
import pandas as pd
import json

data_dir = "data"
parallel_file = os.path.join(data_dir, "master_parallel_corpus.csv")
cls_file = os.path.join(data_dir, "master_dialect_classification.csv")
inst_file = os.path.join(data_dir, "master_llm_instruction_dataset.jsonl")

print("=" * 70)
print("1. MASTER PARALLEL CORPUS (Machine Translation / Normalization)")
print("=" * 70)
if os.path.exists(parallel_file):
    df_par = pd.read_csv(parallel_file)
    print(f"Total Parallel Pairs: {len(df_par):,}")
    print("\n[Dialect / Language Distribution]:")
    print(df_par['language_or_dialect'].value_counts())
    print("\n[Split Distribution]:")
    print(df_par['split'].value_counts())
    print("\n[Sample Record (Chittagonian)]:")
    ctg_sample = df_par[df_par['language_or_dialect'] == 'Chittagonian'].iloc[0]
    print(f"  Dialect Text: {ctg_sample['dialect_text']}")
    print(f"  Standard Bangla: {ctg_sample['standard_bangla']}")
    
    print("\n[Sample Record (Chakma)]:")
    ccp_sample = df_par[df_par['language_or_dialect'] == 'Chakma'].iloc[0]
    print(f"  Dialect Text: {ccp_sample['dialect_text']}")
    print(f"  Standard Bangla: {ccp_sample['standard_bangla']}")
    print(f"  English: {ccp_sample['english']}")
else:
    print("Parallel corpus file not found yet.")

print("\n" + "=" * 70)
print("2. MASTER CLASSIFICATION CORPUS (Dialect Identification / NLP)")
print("=" * 70)
if os.path.exists(cls_file):
    df_cls = pd.read_csv(cls_file)
    print(f"Total Sentences: {len(df_cls):,}")
    print("\n[Label Distribution across Regions]:")
    print(df_cls['label'].value_counts())
    print("\n[Split Distribution]:")
    print(df_cls['split'].value_counts())
else:
    print("Classification corpus file not found yet.")

print("\n" + "=" * 70)
print("3. MASTER LLM INSTRUCTION PAIRS (Fine-Tuning / Benchmarking)")
print("=" * 70)
if os.path.exists(inst_file):
    with open(inst_file, 'r', encoding='utf-8') as f:
        first_line = json.loads(f.readline())
        second_line = json.loads(f.readline())
    print("Sample Dialect-to-Standard Instruction Pair:")
    print(json.dumps(first_line, ensure_ascii=False, indent=2))
    print("\nSample Standard-to-Dialect Generation Pair:")
    print(json.dumps(second_line, ensure_ascii=False, indent=2))
else:
    print("Instruction file not found yet.")
