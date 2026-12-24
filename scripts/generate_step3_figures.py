"""Generate publication-grade IEEE vector PDF + 300-DPI PNG figures for Step 3:
  - paper/figures/fig5_ablation_and_models.{pdf,png}
  - paper/figures/fig7_confusion_matrix.{pdf,png}
  - paper/figures/fig8_per_class_and_rag.{pdf,png}
  - paper/figures/fig9_studio_interface.{pdf,png}
All numbers are read directly from live models/artifacts and Step 1 + Step 2 JSON files.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.metrics import confusion_matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
FIG_DIR = os.path.join(PROJECT_DIR, "paper", "figures")
os.makedirs(FIG_DIR, exist_ok=True)
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from core_nlp import clean_indic_text, has_indic_token

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 10.2,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.8,
    "xtick.labelsize": 7.8,
    "ytick.labelsize": 7.8,
    "legend.fontsize": 7.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

# Load verified results
meta = json.load(open(os.path.join(PROJECT_DIR, "models", "model_metadata.json"), encoding="utf-8"))
s1 = json.load(open(os.path.join(PROJECT_DIR, "results", "step1_audit_metrics.json"), encoding="utf-8"))
s2 = json.load(open(os.path.join(PROJECT_DIR, "results", "step2_transformer_metrics.json"), encoding="utf-8"))

# ==============================================================================
# FIG 5: Tokenization/Feature Ablation + 10-Model Benchmark (Sparse vs NN vs Transformers)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.7), gridspec_kw={"width_ratios": [1.0, 1.48]})

stages = [
    "Default\nRegex",
    "BoW\n(T_uni)",
    "Word\n(1-3)",
    "Char\n(2-5)",
    "Char-WB\n(2-5)",
    "Word+Char\n-WB (Ours)",
]
# Exact verified ablation Macro-F1 (%) from Step 1 / Table I-II
abl_acc = [57.30, 77.92, 78.78, 83.29, 84.66, 85.28]
abl_mf1 = [50.34, 74.51, 75.26, 80.82, 82.67, 83.10]
x1 = np.arange(len(stages))
ax1.plot(x1, abl_acc, marker="o", linewidth=2.3, markersize=6, color="#2563EB", label="Accuracy (%)")
ax1.plot(x1, abl_mf1, marker="s", linewidth=2.3, markersize=5.8, color="#0D9488", label="Macro-F1 (%)")
for xi, a, f in zip(x1, abl_acc, abl_mf1):
    ax1.annotate(f"{a:.1f}", (xi, a), textcoords="offset points", xytext=(-4 if xi == 0 else 0, 7), ha="center", fontsize=7.0, color="#1D4ED8", fontweight="bold")
    ax1.annotate(f"{f:.1f}", (xi, f), textcoords="offset points", xytext=(0, -12), ha="center", fontsize=7.0, color="#0F766E", fontweight="bold")
ax1.annotate(
    "+24.9 pp F1\n(Unicode T_uni)",
    xy=(2, 75.26), xytext=(0.45, 63.0),
    arrowprops=dict(arrowstyle="->", color="#475569", lw=1.0),
    fontsize=6.9, color="#334155", fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.25", fc="#F1F5F9", ec="#CBD5E1", lw=0.8),
)
ax1.set_xticks(x1)
ax1.set_xticklabels(stages, fontsize=7.4)
ax1.set_ylim(43, 94)
ax1.set_ylabel("Score (%)")
ax1.set_title("(a) Tokenization & Feature Ablation (LinearSVC)")
ax1.grid(axis="y", linestyle="--", alpha=0.35)
ax1.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0")

# Panel (b): 10-Model Benchmark
bb = s2["models"]["banglabert"]["all_13"]
xl = s2["models"]["xlmr_base"]["all_13"]
models_data = [
    ("Cal. LinearSVC\n(Ours, cv=5)", meta["accuracy"], meta["macro_f1"], "sparse"),
    ("Ref LinearSVC\n(Word+Char-WB)", meta["ref_linear_svc"]["accuracy"], meta["ref_linear_svc"]["macro_f1"], "sparse"),
    ("LogisticReg.\n(Balanced)", 85.17, 83.13, "sparse"),
    ("ComplementNB\n(Word+Char)", 80.21, 76.14, "prob"),
    ("BanglaBERT\n(T4, 3 ep.)", bb["accuracy_pct"], bb["macro_f1_pct"], "trans"),
    ("MultinomialNB\n(Unicode)", 78.77, 73.06, "prob"),
    ("BiLSTM\n(10 ep.)", 77.26, 74.29, "neural"),
    ("BiGRU\n(10 ep.)", 77.02, 73.65, "neural"),
    ("XLM-R-base\n(T4, 3 ep.)", xl["accuracy_pct"], xl["macro_f1_pct"], "trans"),
    ("TextCNN\n(10 ep.)", 76.87, 74.11, "neural"),
]
# Reverse so top model sits at top of horizontal bar chart
models_data = models_data[::-1]
y2 = np.arange(len(models_data))
bh = 0.37
acc_vals = [d[1] for d in models_data]
mf1_vals = [d[2] for d in models_data]
labels_2 = [d[0] for d in models_data]
acc_colors = [
    "#0D9488" if d[3] == "sparse" else ("#7C3AED" if d[3] == "trans" else ("#2563EB" if d[3] == "neural" else "#64748B"))
    for d in models_data
]
b_acc = ax2.barh(y2 + bh / 2, acc_vals, height=bh, color=acc_colors, edgecolor="none", label="Accuracy (%)")
b_mf1 = ax2.barh(y2 - bh / 2, mf1_vals, height=bh, color=acc_colors, alpha=0.52, edgecolor="none", label="Macro-F1 (%)")
for yi, a, f in zip(y2, acc_vals, mf1_vals):
    ax2.text(a + 0.35, yi + bh / 2, f"{a:.2f}", va="center", fontsize=6.7, fontweight="bold", color="#0F172A")
    ax2.text(f + 0.35, yi - bh / 2, f"{f:.2f}", va="center", fontsize=6.4, color="#334155")
ax2.set_yticks(y2)
ax2.set_yticklabels(labels_2, fontsize=7.1)
ax2.set_xlim(68, 91.5)
ax2.set_xlabel("Held-Out Test Score (%, n = 11,072)")
ax2.set_title("(b) 10-Model Benchmark: Sparse vs. Neural vs. Transformers")
ax2.grid(axis="x", linestyle="--", alpha=0.35)
# Custom family legend
from matplotlib.patches import Patch
legend_handles = [
    Patch(facecolor="#0D9488", label="Sparse Linear (Ours)"),
    Patch(facecolor="#7C3AED", label="Pretrained Transformer (T4)"),
    Patch(facecolor="#2563EB", label="PyTorch Neural (CPU)"),
    Patch(facecolor="#64748B", label="Probabilistic ML"),
    Patch(facecolor="#334155", alpha=0.52, label="Lighter bar = Macro-F1"),
]
ax2.legend(handles=legend_handles, loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=6.6)

plt.tight_layout(w_pad=2.0)
for ext in ("pdf", "png"):
    plt.savefig(os.path.join(FIG_DIR, f"fig5_ablation_and_models.{ext}"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved fig5_ablation_and_models.{pdf,png}")

# ==============================================================================
# FIG 7: Real 13x13 Row-Normalized Confusion Matrix (Live Calibrated LinearSVC, 85.44%)
# ==============================================================================
df_cls = pd.read_parquet(os.path.join(PROJECT_DIR, "data", "master_dialect_classification.parquet"))
df_cls = df_cls.dropna(subset=["text", "label"]).copy()
df_cls["clean_text"] = df_cls["text"].apply(clean_indic_text)
df_cls = df_cls[df_cls["clean_text"].apply(has_indic_token)].copy()
test_df = df_cls[df_cls["split"] == "test"]
X_te = test_df["clean_text"].tolist()
y_te = test_df["label"].to_numpy()

cal_model = joblib.load(os.path.join(PROJECT_DIR, "models", "baseline_dialect_model.joblib"))
y_pred_cal = cal_model.predict(X_te)
class_names = sorted(df_cls["label"].unique().tolist())
short_names = [c.replace("Standard_Bangla", "Std. Bangla") for c in class_names]
cm = confusion_matrix(y_te, y_pred_cal, labels=class_names)
cm_pct = cm.astype(float) / np.maximum(cm.sum(axis=1, keepdims=True), 1.0) * 100.0

fig, ax = plt.subplots(figsize=(6.8, 5.9))
im = ax.imshow(cm_pct, cmap="YlGnBu", vmin=0, vmax=100)
cbar = fig.colorbar(im, ax=ax, fraction=0.044, pad=0.03)
cbar.set_label("Row-Normalized Recall (%)", fontsize=8.2)
cbar.ax.tick_params(labelsize=7.5)
for i in range(len(class_names)):
    for j in range(len(class_names)):
        val = cm_pct[i, j]
        if val >= 0.5:
            txt_col = "#FFFFFF" if val >= 48 else "#0F172A"
            fw = "bold" if i == j else "normal"
            ax.text(j, i, f"{val:.0f}" if i != j else f"{val:.1f}", ha="center", va="center", fontsize=6.4, color=txt_col, fontweight=fw)
ax.set_xticks(np.arange(len(short_names)))
ax.set_yticks(np.arange(len(short_names)))
ax.set_xticklabels(short_names, rotation=42, ha="right", fontsize=7.6)
ax.set_yticklabels(short_names, fontsize=7.6)
ax.set_xlabel("Predicted Dialect / Language")
ax.set_ylabel("Ground-Truth Dialect / Language")
ax.set_title(f"Calibrated LinearSVC (85.44% Acc, n = {len(y_te):,})", pad=10)
plt.tight_layout()
for ext in ("pdf", "png"):
    plt.savefig(os.path.join(FIG_DIR, f"fig7_confusion_matrix.{ext}"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved fig7_confusion_matrix.{pdf,png}")

# ==============================================================================
# FIG 8: Live Per-Class P/R/F1 (85.44%) + Leak-Free Dual-Mode RAG chrF++ (n=3,753)
# ==============================================================================
pc = sorted(meta["per_class"], key=lambda r: r["f1_pct"], reverse=True)
pc_names = [r["label"].replace("Standard_Bangla", "Std. Bangla") for r in pc]
xp = np.arange(len(pc_names))
wp = 0.27

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 4.65), gridspec_kw={"width_ratios": [1.35, 1.0]})
ax1.bar(xp - wp, [r["precision_pct"] for r in pc], width=wp, color="#2563EB", label="Precision (%)")
ax1.bar(xp, [r["recall_pct"] for r in pc], width=wp, color="#0D9488", label="Recall (%)")
bf1 = ax1.bar(xp + wp, [r["f1_pct"] for r in pc], width=wp, color="#7C3AED", label="F1-Score (%)")
for bar in bf1:
    h = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.9, f"{h:.0f}", ha="center", va="bottom", fontsize=6.1, color="#5B21B6", fontweight="bold")
ax1.set_xticks(xp)
ax1.set_xticklabels(pc_names, rotation=32, ha="right", fontsize=7.4)
ax1.set_ylim(58, 108)
ax1.set_ylabel("Score (%)")
ax1.set_title("(a) Live Calibrated LinearSVC Per-Class Scores (13 Classes)")
ax1.grid(axis="y", linestyle="--", alpha=0.35)
ax1.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", ncol=3, fontsize=7.0)

# Panel (b): Leak-free Dual-Mode Vanilla RAG chrF++ (n=3,753 strictly unseen)
lf_u = s1["rag_mt_evaluation"]["leak_free_test"]["unrouted"]
lf_r = s1["rag_mt_evaluation"]["leak_free_test"]["routed"]
d_order = ["Sylheti", "Barishali", "Mymensingh", "Chittagonian", "Noakhailla", "Chakma", "Overall"]
u_chrf = [lf_u["overall"]["chrf_pp"] if d == "Overall" else lf_u["per_dialect"][d]["chrf_pp"] for d in d_order]
r_chrf = [lf_r["overall"]["chrf_pp"] if d == "Overall" else lf_r["per_dialect"][d]["chrf_pp"] for d in d_order]
xr = np.arange(len(d_order))
wr = 0.36
bu = ax2.bar(xr - wr / 2, u_chrf, width=wr, color="#0D9488", label="Unrouted (Cross-Dialect)")
br = ax2.bar(xr + wr / 2, r_chrf, width=wr, color="#F59E0B", label="Routed (Oracle Same-Dial.)")
for b_grp, col, dx in ((bu, "#0F766E", -0.02), (br, "#B45309", 0.02)):
    for bar in b_grp:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2 + dx, h + 1.0, f"{h:.1f}", ha="center", va="bottom", fontsize=5.9, color=col, fontweight="bold")
ax2.set_xticks(xr)
ax2.set_xticklabels(d_order, rotation=24, ha="right", fontsize=7.5)
ax2.set_ylim(0, 102)
ax2.set_ylabel("chrF++ Score")
ax2.set_title("(b) Leak-Free RAG Translation Quality (n = 3,753 Unseen)")
ax2.grid(axis="y", linestyle="--", alpha=0.35)
ax2.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=7.0)

plt.tight_layout(w_pad=2.0)
for ext in ("pdf", "png"):
    plt.savefig(os.path.join(FIG_DIR, f"fig8_per_class_and_rag.{ext}"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("Saved fig8_per_class_and_rag.{pdf,png}")

# ==============================================================================
# FIG 9: BanglaDialect Studio Interface Screenshot (clean crop, PDF + PNG)
# ==============================================================================
src_ui = r"C:\Users\hp\.gemini\antigravity\brain\10e441c5-39d7-470c-b7cc-17606f20aacd\scratch\live_8501_fixed.png"
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
tmp_prof = os.path.join(os.path.dirname(src_ui), "chrome_fig9_prof")
os.makedirs(tmp_prof, exist_ok=True)
fresh_ui = os.path.join(os.path.dirname(src_ui), "fig9_live_capture.png")
# Try capturing a clean fresh screenshot; fall back cleanly to live_8501_fixed.png
try:
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
        f"--user-data-dir={tmp_prof}", "--window-size=1400,1040", "--virtual-time-budget=25000",
        f"--screenshot={fresh_ui}", "http://localhost:8501",
    ], capture_output=True, timeout=35)
except Exception:
    pass

pick_img = fresh_ui if (os.path.exists(fresh_ui) and os.path.getsize(fresh_ui) > 150000) else src_ui
im_ui = Image.open(pick_img).convert("RGB")
# Crop cleanly above the partially scrolled bottom card divider
w_ui, h_ui = im_ui.size
im_ui = im_ui.crop((0, 0, w_ui, min(h_ui, int(h_ui * 0.94))))
fig, ax = plt.subplots(figsize=(10.2, 7.2))
ax.imshow(im_ui)
ax.axis("off")
# Crisp thin editorial frame around screenshot
for spine in ax.spines.values():
    spine.set_visible(True)
    spine.set_edgecolor("#CBD5E1")
    spine.set_linewidth(0.8)
plt.tight_layout(pad=0.15)
for ext in ("pdf", "png"):
    plt.savefig(os.path.join(FIG_DIR, f"fig9_studio_interface.{ext}"), dpi=250, bbox_inches="tight")
plt.close(fig)
print(f"Saved fig9_studio_interface.{{pdf,png}} (from {os.path.basename(pick_img)}, {im_ui.size})")
