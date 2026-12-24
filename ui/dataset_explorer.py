"""Dataset Explorer view for inspecting all three BanglaLRL-Master corpora."""

import html
import json
import math
import os

import altair as alt
import pandas as pd
import streamlit as st

from ui.benchmarks import FIGURE_META, SOURCE_CORPORA_ROWS
from ui.theme import (
    apply_altair_theme,
    render_figure_card,
    render_insight_card,
    render_kpi_strip,
    split_badge_html,
    to_bn,
)


@st.cache_data(show_spinner="LLM Instruction ডেটাসেট লোড হচ্ছে (১২০,০৩৮টি রেকর্ড)...")
def load_llm_instruction_data(jsonl_path: str) -> pd.DataFrame:
    """Load the 120k Alpaca instruction dataset fast via Parquet cache (JSONL fallback)."""
    parquet_path = os.path.splitext(jsonl_path)[0] + ".parquet"
    if os.path.exists(parquet_path):
        return pd.read_parquet(parquet_path)
    if not os.path.exists(jsonl_path):
        return pd.DataFrame()
    records = []
    with open(jsonl_path, "r", encoding="utf-8") as fh:
        for idx, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            item["id"] = f"INS_{idx:06d}"
            records.append(item)
    df = pd.DataFrame(records)
    cols = ["id", "dialect", "task", "instruction", "input", "output", "split"]
    existing = [c for c in cols if c in df.columns]
    return df[existing]


@st.cache_data
def prepare_cls_audit(_df_cls: pd.DataFrame) -> pd.DataFrame:
    """Precompute noise-tag flags and word counts for the classification corpus."""
    if _df_cls.empty:
        return pd.DataFrame()
    texts = _df_cls["text"].astype(str)
    out = _df_cls.copy()
    out["word_count"] = texts.str.split().str.len().astype(int)
    out["has_noise_tag"] = texts.str.contains(r"<.*?>", regex=True)
    return out


@st.cache_data
def compute_corpus_summary(_df_cls_audit: pd.DataFrame, _df_par: pd.DataFrame) -> dict:
    """Compute cached summary tables for interactive Altair charts."""
    summary = {}
    if not _df_cls_audit.empty:
        cls_split = (
            _df_cls_audit.groupby(["label", "split"], observed=True)
            .size()
            .reset_index(name="count")
        )
        cls_totals = (
            _df_cls_audit.groupby("label", observed=True)
            .agg(total=("id", "count"), noisy=("has_noise_tag", "sum"), avg_words=("word_count", "mean"))
            .reset_index()
            .sort_values("total", ascending=False)
        )
        summary["cls_split"] = cls_split
        summary["cls_totals"] = cls_totals

        wc = _df_cls_audit["word_count"].clip(upper=26).value_counts().reset_index()
        wc.columns = ["words", "sentences"]
        summary["word_hist"] = wc.sort_values("words")

        noisy_only = cls_totals[cls_totals["noisy"] > 0].copy()
        summary["noisy_by_class"] = noisy_only

    if not _df_par.empty:
        par_counts = (
            _df_par.groupby(["language_or_dialect", "source_dataset"], observed=True)
            .size()
            .reset_index(name="pairs")
        )
        summary["par_counts"] = par_counts
    return summary


def _reset_page_on_filter_change():
    st.session_state["explorer_page"] = 1
    st.session_state["jump_page_input"] = 1


def _on_jump_page(total_pages: int = 1):
    raw_val = int(st.session_state.get("jump_page_input", 1) or 1)
    clamped = min(total_pages, max(1, raw_val))
    if raw_val > total_pages:
        st.toast(f"সর্বোচ্চ পৃষ্ঠা {to_bn(total_pages)} — শেষ পৃষ্ঠায় যাওয়া হয়েছে")
    elif raw_val < 1:
        st.toast("সর্বনিম্ন পৃষ্ঠা ১ — প্রথম পৃষ্ঠায় যাওয়া হয়েছে")
    st.session_state["explorer_page"] = clamped
    st.session_state["jump_page_input"] = clamped


def _go_page(delta: int, total_pages: int):
    cur = int(st.session_state.get("explorer_page", 1))
    new_p = min(total_pages, max(1, cur + delta))
    st.session_state["explorer_page"] = new_p
    st.session_state["jump_page_input"] = new_p


@st.cache_data
def _get_valid_pairs(cache_tag: str, _df: pd.DataFrame, d_col: str, s_col: str) -> set[tuple[str, str]]:
    if _df.empty or d_col not in _df.columns or s_col not in _df.columns:
        return set()
    uniq = _df[[d_col, s_col]].dropna().astype(str).drop_duplicates()
    return set(zip(uniq[d_col], uniq[s_col]))


def _on_dialect_filter_change(corpus_choice: str, valid_pairs: set[tuple[str, str]]):
    _reset_page_on_filter_change()
    d_val = st.session_state.get(f"flt_dialect_{corpus_choice}", "সব (All)")
    s_val = st.session_state.get(f"flt_src_{corpus_choice}", "সব সোর্স")
    if d_val != "সব (All)" and s_val != "সব সোর্স" and (d_val, s_val) not in valid_pairs:
        st.session_state[f"flt_src_{corpus_choice}"] = "সব সোর্স"
        st.toast(f"{d_val}-এর জন্য সোর্স ফিল্টার রিসেট করা হয়েছে")


def _on_source_filter_change(corpus_choice: str, valid_pairs: set[tuple[str, str]]):
    _reset_page_on_filter_change()
    d_val = st.session_state.get(f"flt_dialect_{corpus_choice}", "সব (All)")
    s_val = st.session_state.get(f"flt_src_{corpus_choice}", "সব সোর্স")
    if d_val != "সব (All)" and s_val != "সব সোর্স" and (d_val, s_val) not in valid_pairs:
        st.session_state[f"flt_dialect_{corpus_choice}"] = "সব (All)"
        st.toast(f"{s_val}-এর জন্য উপভাষা ফিল্টার রিসেট করা হয়েছে")


def _reset_all_filters(corpus_choice: str, extra_default: str):
    _reset_page_on_filter_change()
    st.session_state[f"flt_dialect_{corpus_choice}"] = "সব (All)"
    st.session_state[f"flt_split_{corpus_choice}"] = "সব (All)"
    st.session_state[f"flt_src_{corpus_choice}"] = "সব সোর্স"
    st.session_state[f"flt_extra_{corpus_choice}"] = extra_default
    st.session_state[f"flt_search_{corpus_choice}"] = ""
    st.session_state[f"flt_order_{corpus_choice}"] = "ক্রমানুসারে"


def _render_source_table() -> None:
    """Render the 5 peer-reviewed benchmark datasets table using editorial styling."""
    headers = ["Benchmark / Study", "Authors / Source", "Dialects Covered", "Contribution in Master", "Script"]
    th_html = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    rows_html = []
    for row in SOURCE_CORPORA_ROWS:
        rows_html.append(
            "<tr>"
            f"<td><strong>{html.escape(row['Benchmark / Study'])}</strong></td>"
            f"<td>{html.escape(row['Authors / Source'])}</td>"
            f"<td>{html.escape(row['Dialects Covered'])}</td>"
            f"<td>{html.escape(row['Contribution in Master'])}</td>"
            f"<td><span class='ed-pill'>{html.escape(row['Script'])}</span></td>"
            "</tr>"
        )
    st.markdown(
        f'<div class="ed-table-wrap"><table class="ed-table"><thead><tr>{th_html}</tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody></table></div>',
        unsafe_allow_html=True,
    )


@st.dialog("📥 CSV ডাউনলোড নিশ্চিতকরণ")
def _open_csv_download_dialog(
    df_export: pd.DataFrame,
    corpus_label: str,
    scope_label: str,
    file_name: str,
    t: dict,
) -> None:
    """Ask user confirmation inside a colorful modal before triggering CSV download."""
    csv_bytes = df_export.to_csv(index=False).encode("utf-8-sig")
    size_kb = max(1.0, len(csv_bytes) / 1024.0)
    size_str = f"{size_kb / 1024.0:.2f} MB" if size_kb >= 1024.0 else f"{size_kb:.0f} KB"

    st.markdown(
        f'<div class="dlg-summary-card">'
        f'<div class="dlg-top-strip"></div>'
        f'<div class="dlg-body">'
        f'<div class="dlg-question">আপনি কি এই CSV ফাইলটি ডাউনলোড করতে চান?</div>'
        f'<div class="dlg-pills">'
        f'<span class="dlg-pill dlg-pill-blue">📂 {html.escape(corpus_label)}</span>'
        f'<span class="dlg-pill dlg-pill-green">📊 {html.escape(scope_label)} · {to_bn(f"{len(df_export):,}")} সারি</span>'
        f'<span class="dlg-pill dlg-pill-amber">💾 ~{to_bn(size_str)}</span>'
        f'</div>'
        f'<div class="dlg-filename">📄 ফাইল: <code>{html.escape(file_name)}</code></div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    d1, d2 = st.columns([1.45, 1.0], gap="small")
    with d1:
        st.download_button(
            "⬇️ হ্যাঁ, ডাউনলোড করুন",
            data=csv_bytes,
            file_name=file_name,
            mime="text/csv",
            key="dlg_confirm_download",
            type="primary",
            width="stretch",
        )
    with d2:
        if st.button("✕ বাতিল করুন", key="dlg_cancel_download", width="stretch"):
            st.rerun()


_DIALECT_BADGE_COLORS = {
    "Chakma": ("#FFF1F2", "#9F1239", "#351524", "#FDA4AF"),
    "Chittagonian": ("#ECFDF5", "#065F46", "#0F2B24", "#6EE7B7"),
    "Noakhailla": ("#EFF6FF", "#1E40AF", "#12233E", "#93C5FD"),
    "Barishali": ("#FFFBEB", "#92400E", "#30230D", "#FDE68A"),
    "Sylheti": ("#F5F3FF", "#5B21B6", "#231B3B", "#C4B5FD"),
    "Rangpuri": ("#ECFEFF", "#155E75", "#0E2934", "#67E8F9"),
    "Kishoreganj": ("#EEF2FF", "#3730A3", "#1A2040", "#A5B4FC"),
    "Mymensingh": ("#F0FDFA", "#115E59", "#0F2929", "#5EEAD4"),
    "Tangail": ("#FDF4FF", "#86198F", "#2E1538", "#F0ABFC"),
    "Narsingdi": ("#FFF7ED", "#9A3412", "#331D0F", "#FDBA74"),
    "Narail": ("#F7FEE7", "#3F6212", "#1E2B10", "#BEF264"),
    "Rajshahi": ("#FEF2F2", "#991B1B", "#35161A", "#FCA5A5"),
    "Standard_Bangla": ("#F0FDF4", "#0F766E", "#102725", "#5EEAD4"),
    "Standard Bangla": ("#F0FDF4", "#0F766E", "#102725", "#5EEAD4"),
    "Standard Bengali": ("#F0FDF4", "#0F766E", "#102725", "#5EEAD4"),
}

_SPLIT_BADGE_COLORS = {
    "train": ("#DCFCE7", "#166534", "#102E24", "#34D399"),
    "test": ("#DBEAFE", "#1D4ED8", "#142642", "#60A5FA"),
    "validation": ("#FEF3C7", "#B45309", "#32240E", "#FBBF24"),
}


def _style_dataset_page(df: pd.DataFrame, is_dark: bool):
    """Apply colorful, high-contrast theme-aware styling to the paginated dataset view."""
    n = len(df)
    row_even_bg = "#121A28" if is_dark else "#FFFFFF"
    row_odd_bg = "#162032" if is_dark else "#F8FAFC"
    text_main = "#F8FAFC" if is_dark else "#0F172A"
    text_muted = "#CBD5E1" if is_dark else "#334155"
    id_css = (
        "background-color: #182338; color: #93C5FD; font-weight: 700;"
        if is_dark
        else "background-color: #EEF2FF; color: #3730A3; font-weight: 700;"
    )
    src_css = (
        "background-color: #1F1B3A; color: #C4B5FD; font-weight: 600;"
        if is_dark
        else "background-color: #F5F3FF; color: #5B21B6; font-weight: 600;"
    )
    cat_css = (
        "background-color: #112638; color: #7DD3FC; font-weight: 600;"
        if is_dark
        else "background-color: #F0F9FF; color: #0369A1; font-weight: 600;"
    )
    tgt_css = (
        "background-color: #0F2625; color: #6EE7B7; font-weight: 600;"
        if is_dark
        else "background-color: #F0FDFA; color: #064E3B; font-weight: 600;"
    )
    noise_true_css = (
        "background-color: #32240E; color: #FBBF24; font-weight: 700;"
        if is_dark
        else "background-color: #FEF3C7; color: #B45309; font-weight: 700;"
    )
    fallback_dialect = ("#F1F5F9", "#334155", "#1E293B", "#CBD5E1")
    fallback_split = ("#F1F5F9", "#334155", "#1E293B", "#CBD5E1")

    def _style_matrix(frame: pd.DataFrame) -> pd.DataFrame:
        zebra = [row_even_bg if i % 2 == 0 else row_odd_bg for i in range(n)]
        styles = {}
        for col in frame.columns:
            if col == "id":
                styles[col] = [id_css] * n
            elif col in ("label", "language_or_dialect", "dialect"):
                vals = frame[col].astype(str).tolist()
                col_css = []
                for v in vals:
                    lbg, lfg, dbg, dfg = _DIALECT_BADGE_COLORS.get(v, fallback_dialect)
                    bg, fg = (dbg, dfg) if is_dark else (lbg, lfg)
                    col_css.append(f"background-color: {bg}; color: {fg}; font-weight: 700;")
                styles[col] = col_css
            elif col == "split":
                vals = frame[col].astype(str).tolist()
                col_css = []
                for v in vals:
                    lbg, lfg, dbg, dfg = _SPLIT_BADGE_COLORS.get(v, fallback_split)
                    bg, fg = (dbg, dfg) if is_dark else (lbg, lfg)
                    col_css.append(f"background-color: {bg}; color: {fg}; font-weight: 700;")
                styles[col] = col_css
            elif col in ("source_dataset", "task"):
                styles[col] = [src_css] * n
            elif col in ("category", "script"):
                styles[col] = [cat_css] * n
            elif col in ("standard_bangla", "output"):
                styles[col] = [tgt_css] * n
            elif col == "has_noise_tag":
                vals = frame[col].tolist()
                styles[col] = [noise_true_css if bool(v) else f"background-color: {bg};" for v, bg in zip(vals, zebra)]
            elif col in ("text", "dialect_text", "instruction", "input"):
                styles[col] = [f"background-color: {bg}; color: {text_main}; font-weight: 600;" for bg in zebra]
            elif col == "word_count":
                styles[col] = [f"background-color: {bg}; color: {text_main}; font-weight: 600;" for bg in zebra]
            else:
                styles[col] = [f"background-color: {bg}; color: {text_muted};" for bg in zebra]
        return pd.DataFrame(styles, index=frame.index)

    return df.style.apply(_style_matrix, axis=None)


def _render_full_browser(df_cls_audit: pd.DataFrame, df_par: pd.DataFrame, app_dir: str, t: dict) -> None:
    """Render searchable, multi-facet filtered, paginated full dataset browser."""
    corpus_label = st.segmented_control(
        "করপাস নির্বাচন",
        options=[
            "🏷️ Classification (৭৩.৮k)",
            "🔄 Parallel (৬০.০k)",
            "🤖 LLM Pairs (১২০k)",
        ],
        default="🏷️ Classification (৭৩.৮k)",
        required=True,
        key="explorer_corpus_choice",
        on_change=_reset_page_on_filter_change,
        label_visibility="collapsed",
        width="stretch",
    )
    if not corpus_label:
        corpus_label = "🏷️ Classification (৭৩.৮k)"

    if "Classification" in corpus_label:
        corpus_choice = "Classification"
        base_df = df_cls_audit
        dialect_col = "label"
        source_col = "source_dataset"
        search_cols = ["id", "text", "label", "source_dataset"]
    elif "Parallel" in corpus_label:
        corpus_choice = "Parallel"
        base_df = df_par
        dialect_col = "language_or_dialect"
        source_col = "source_dataset"
        search_cols = ["id", "dialect_text", "standard_bangla", "english", "dialect_banglish", "language_or_dialect"]
    else:
        corpus_choice = "LLM"
        jsonl_path = os.path.join(app_dir, "data", "master_llm_instruction_dataset.jsonl")
        base_df = load_llm_instruction_data(jsonl_path)
        dialect_col = "dialect"
        source_col = "task"
        search_cols = ["id", "instruction", "input", "output", "dialect"]

    if base_df.empty:
        st.warning("নির্বাচিত ডেটাসেট ফাইলটি পাওয়া যায়নি।")
        return

    valid_pairs = _get_valid_pairs(f"{corpus_choice}_{len(base_df)}", base_df, dialect_col, source_col)
    if corpus_choice == "Classification":
        extra_opts = ["সব রেকর্ড (All)", "শুধু পরিষ্কার (No <> tags)", "শুধু নয়েজ ট্যাগসহ (<>)"]
        extra_lbl = "অডিট"
    elif corpus_choice == "Parallel":
        extra_opts = ["সব জোড়া (All)", "ইংরেজি অনুবাদসহ", "বাংলিশসহ (Romanized)", "শুধু চাকমা লিপি"]
        extra_lbl = "ধরন"
    else:
        extra_opts = ["সব পেয়ার (All)", "ছোট বাক্য (≤ ৬ শব্দ)", "বড় বাক্য (> ৬ শব্দ)"]
        extra_lbl = "দৈর্ঘ্য"

    # --- Filter Controls ---
    with st.container(key="ed_soft_browser_filters"):
        c1, c2, c3, c4 = st.columns([1.35, 1.0, 1.35, 1.3], gap="small")
        with c1:
            dialects = ["সব (All)"] + sorted(base_df[dialect_col].dropna().astype(str).unique().tolist())
            sel_dialect = st.selectbox(
                "উপভাষা",
                options=dialects,
                key=f"flt_dialect_{corpus_choice}",
                on_change=_on_dialect_filter_change,
                args=(corpus_choice, valid_pairs),
            )
        with c2:
            splits = ["সব (All)"] + sorted(base_df["split"].dropna().astype(str).unique().tolist())
            sel_split = st.selectbox(
                "স্প্লিট",
                options=splits,
                key=f"flt_split_{corpus_choice}",
                on_change=_reset_page_on_filter_change,
            )
        with c3:
            sources = ["সব সোর্স"] + sorted(base_df[source_col].dropna().astype(str).unique().tolist())
            src_title = "টাস্ক" if corpus_choice == "LLM" else "সোর্স"
            sel_source = st.selectbox(
                src_title,
                options=sources,
                key=f"flt_src_{corpus_choice}",
                on_change=_on_source_filter_change,
                args=(corpus_choice, valid_pairs),
            )
        with c4:
            sel_extra = st.selectbox(
                extra_lbl,
                options=extra_opts,
                key=f"flt_extra_{corpus_choice}",
                on_change=_reset_page_on_filter_change,
            )

        s1, s2, s3, s4 = st.columns([2.3, 0.95, 1.0, 0.75], gap="small", vertical_alignment="bottom")
        with s1:
            search_q = st.text_input(
                "শব্দ খুঁজুন",
                placeholder="হানি, অ্যাঁই, water...",
                key=f"flt_search_{corpus_choice}",
                on_change=_reset_page_on_filter_change,
            )
        with s2:
            page_size = st.selectbox(
                "সারি / পৃষ্ঠা",
                options=[50, 100, 250, 500, 1000],
                index=1,
                key="explorer_page_size",
                on_change=_reset_page_on_filter_change,
            )
        with s3:
            sample_order = st.selectbox(
                "ক্রম",
                options=["ক্রমানুসারে", "এলোমেলো"],
                key=f"flt_order_{corpus_choice}",
                on_change=_reset_page_on_filter_change,
            )
        with s4:
            st.button(
                "🔄 রিসেট",
                key=f"btn_flt_reset_{corpus_choice}",
                help="সব ফিল্টার ও সার্চ রিসেট করুন",
                on_click=_reset_all_filters,
                args=(corpus_choice, extra_opts[0]),
                width="stretch",
            )

    # --- Apply Filtering ---
    mask = pd.Series(True, index=base_df.index)
    if sel_dialect != "সব (All)":
        mask &= base_df[dialect_col].astype(str) == sel_dialect
    if sel_split != "সব (All)":
        mask &= base_df["split"].astype(str) == sel_split
    if sel_source != "সব সোর্স":
        mask &= base_df[source_col].astype(str) == sel_source

    if corpus_choice == "Classification":
        if sel_extra == "শুধু পরিষ্কার (No <> tags)":
            mask &= ~base_df["has_noise_tag"]
        elif sel_extra == "শুধু নয়েজ ট্যাগসহ (<>)":
            mask &= base_df["has_noise_tag"]
    elif corpus_choice == "Parallel":
        if sel_extra == "ইংরেজি অনুবাদসহ":
            mask &= base_df["english"].astype(str).str.strip().str.len() > 0
        elif sel_extra == "বাংলিশসহ (Romanized)":
            mask &= base_df["dialect_banglish"].astype(str).str.strip().str.len() > 0
        elif sel_extra == "শুধু চাকমা লিপি":
            mask &= base_df["script"].astype(str) == "Chakma Script"
    else:
        wc_series = base_df["input"].astype(str).str.split().str.len()
        if sel_extra == "ছোট বাক্য (≤ ৬ শব্দ)":
            mask &= wc_series <= 6
        elif sel_extra == "বড় বাক্য (> ৬ শব্দ)":
            mask &= wc_series > 6

    q_clean = search_q.strip()
    if q_clean:
        q_mask = pd.Series(False, index=base_df.index)
        for col in search_cols:
            if col in base_df.columns:
                q_mask |= base_df[col].astype(str).str.contains(q_clean, case=False, regex=False, na=False)
        mask &= q_mask

    filtered_df = base_df[mask]
    if sample_order.startswith("এলোমেলো") and not filtered_df.empty:
        filtered_df = filtered_df.sample(frac=1.0, random_state=42)

    total_rows = len(base_df)
    matched_rows = len(filtered_df)
    total_pages = max(1, math.ceil(matched_rows / page_size))

    if "explorer_page" not in st.session_state:
        st.session_state["explorer_page"] = 1
    current_page = min(max(1, int(st.session_state["explorer_page"])), total_pages)
    st.session_state["explorer_page"] = current_page
    if st.session_state.get("jump_page_input") != current_page:
        st.session_state["jump_page_input"] = current_page

    start_idx = (current_page - 1) * page_size
    end_idx = min(start_idx + page_size, matched_rows)
    page_df = filtered_df.iloc[start_idx:end_idx].reset_index(drop=True)

    # --- Pagination & Status Strip ---
    match_val = f"{to_bn(f'{matched_rows:,}')} / {to_bn(f'{total_rows:,}')}"
    st.markdown(
        f'<div class="match-status-strip">'
        f'{split_badge_html("🔎 মিল", match_val, tone="emerald")}'
        f'{split_badge_html(f"📄 পৃষ্ঠা {to_bn(current_page)}", f"সর্বোচ্চ সীমা {to_bn(total_pages)}", tone="indigo")}'
        f'</div>',
        unsafe_allow_html=True,
    )

    p1, p2, p3, p4, p5 = st.columns([0.95, 1.05, 0.95, 1.15, 1.25], gap="small", vertical_alignment="center")
    with p1:
        st.button(
            "◀ পূর্ববর্তী",
            key="btn_prev_page",
            disabled=(current_page <= 1),
            on_click=_go_page,
            args=(-1, total_pages),
            width="stretch",
        )
    with p2:
        st.number_input(
            "পৃষ্ঠা নম্বর",
            min_value=1,
            step=1,
            key="jump_page_input",
            on_change=_on_jump_page,
            args=(total_pages,),
            help=f"১ থেকে {to_bn(total_pages)} পর্যন্ত যেকোনো পৃষ্ঠায় যান",
            label_visibility="collapsed",
        )
    with p3:
        st.button(
            "পরবর্তী ▶",
            key="btn_next_page",
            disabled=(current_page >= total_pages),
            on_click=_go_page,
            args=(1, total_pages),
            width="stretch",
        )
    with p4:
        if st.button(
            "📥 এই পৃষ্ঠা (CSV)",
            key="btn_page_csv_dlg",
            disabled=page_df.empty,
            width="stretch",
        ):
            _open_csv_download_dialog(
                page_df,
                corpus_choice,
                f"বর্তমান পৃষ্ঠা ({to_bn(current_page)})",
                f"BanglaLRL_{corpus_choice}_page{current_page}.csv",
                t,
            )
    with p5:
        if st.button(
            f"📦 সব CSV ({to_bn(f'{matched_rows:,}')})",
            key="btn_full_csv_dlg",
            disabled=filtered_df.empty,
            width="stretch",
        ):
            _open_csv_download_dialog(
                filtered_df,
                corpus_choice,
                "সব ফিল্টারকৃত সারি",
                f"BanglaLRL_{corpus_choice}_filtered.csv",
                t,
            )

    if page_df.empty:
        ec1, ec2 = st.columns([3.0, 1.0], gap="small", vertical_alignment="center")
        with ec1:
            st.info("এই ফিল্টার সমন্বয়ে কোনো বাক্য পাওয়া যায়নি। পাশের বাটনে ক্লিক করে ফিল্টার রিসেট করতে পারেন।")
        with ec2:
            st.button(
                "🔄 সব ফিল্টার রিসেট",
                key=f"btn_empty_reset_{corpus_choice}",
                on_click=_reset_all_filters,
                args=(corpus_choice, extra_opts[0]),
                width="stretch",
            )
        return

    # --- Expanded Colorful Dataset Showcase Table ---
    if corpus_choice == "Classification":
        col_cfg = {
            "id": st.column_config.TextColumn("🆔 ID", width=96, pinned=True),
            "text": st.column_config.TextColumn("💬 Sentence / Text", width=280),
            "label": st.column_config.TextColumn("🗣️ Dialect", width=120),
            "category": st.column_config.TextColumn("📂 Category", width=144),
            "source_dataset": st.column_config.TextColumn("📚 Source", width=98),
            "split": st.column_config.TextColumn("🔀 Split", width=72),
            "word_count": st.column_config.ProgressColumn(
                "📏 Words",
                width=88,
                format="%d",
                min_value=0,
                max_value=26,
                color=t["CHART_PRIMARY"],
            ),
            "has_noise_tag": st.column_config.CheckboxColumn("🏷️ <> Tag", width=78),
        }
    elif corpus_choice == "Parallel":
        col_cfg = {
            "id": st.column_config.TextColumn("🆔 ID", width=96, pinned=True),
            "language_or_dialect": st.column_config.TextColumn("🗣️ Dialect", width=124),
            "script": st.column_config.TextColumn("✍️ Script", width=118),
            "dialect_text": st.column_config.TextColumn("💬 Dialect Text", width=290),
            "standard_bangla": st.column_config.TextColumn("✨ Standard Bangla", width=290),
            "english": st.column_config.TextColumn("🌐 English", width=230),
            "dialect_banglish": st.column_config.TextColumn("🔤 Banglish", width=165),
            "source_dataset": st.column_config.TextColumn("📚 Source", width=116),
            "split": st.column_config.TextColumn("🔀 Split", width=80),
        }
    else:
        col_cfg = {
            "id": st.column_config.TextColumn("🆔 ID", width=96, pinned=True),
            "dialect": st.column_config.TextColumn("🗣️ Dialect", width=124),
            "task": st.column_config.TextColumn("⚡ Task", width=205),
            "instruction": st.column_config.TextColumn("📋 Instruction", width=300),
            "input": st.column_config.TextColumn("📥 Input", width=280),
            "output": st.column_config.TextColumn("📤 Output", width=280),
            "split": st.column_config.TextColumn("🔀 Split", width=80),
        }

    display_cols = [c for c in col_cfg.keys() if c in page_df.columns]
    styled_page = _style_dataset_page(page_df[display_cols], bool(t.get("is_dark")))
    corpus_badge_map = {
        "Classification": ("🏷️ Classification", "টেবিল", "blue"),
        "Parallel": ("🔄 Parallel", "অনুবাদ টেবিল", "blue"),
        "LLM": ("🤖 LLM Instruction", "টেবিল", "violet"),
    }
    cb_l, cb_r, cb_tone = corpus_badge_map.get(corpus_choice, ("📂 Dataset", "টেবিল", "blue"))
    tbl_ver = int(st.session_state.get(f"tbl_reset_ver_{corpus_choice}", 0))
    row_span_val = f"{to_bn(f'{start_idx + 1:,}')}–{to_bn(f'{end_idx:,}')}"
    with st.container(key="ed_card_dataset_table"):
        st.markdown(
            f'<div class="table-top-strip"></div>'
            f'<div class="table-banner-head">'
            f'<div class="table-banner-left">'
            f'{split_badge_html(cb_l, cb_r, tone=cb_tone)}'
            f'{split_badge_html("সারি", row_span_val, tone="emerald")}'
            f'</div>'
            f'{split_badge_html("💡 টিপস", "সেলে ডাবল-ক্লিক করে পুরো লেখা দেখুন", tone="indigo", compact=True)}'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.dataframe(
            styled_page,
            width="stretch",
            height=640,
            row_height=44,
            hide_index=True,
            column_config=col_cfg,
            key=f"df_viewer_{corpus_choice}_{tbl_ver}",
        )
        c_tbl_hint, c_tbl_rst = st.columns([3.65, 1.05], gap="small", vertical_alignment="center")
        with c_tbl_hint:
            st.markdown(
                '<div class="table-footer-hint-wrap">'
                '<span class="table-footer-hint">👁️ লুকানো কলাম ফেরাতে ওপরে <span class="hint-chip">কলাম</span> চাপুন · Sort / Pin / Width আগের অবস্থায় আনতে রিসেট করুন</span>'
                '</div>',
                unsafe_allow_html=True,
            )
        with c_tbl_rst:
            if st.button(
                "🔄 টেবিল রিসেট",
                key=f"btn_table_reset_{corpus_choice}",
                help="সব লুকানো কলাম ফেরান এবং Sort / Pin / Column width আগের অবস্থায় আনুন",
                width="stretch",
            ):
                st.session_state[f"tbl_reset_ver_{corpus_choice}"] = tbl_ver + 1
                st.toast("টেবিলের সব কলাম ও সাজানো অবস্থান রিসেট করা হয়েছে")
                st.rerun()


def _render_corpus_audit(summary: dict, app_dir: str, t: dict) -> None:
    """Render interactive Altair distribution charts, quality audit, and Figure 2."""
    col_left, col_right = st.columns([1.18, 1.0], gap="large")

    with col_left:
        with st.container(key="ed_card_exp_cls"):
            st.markdown(
                f'<div class="pane-header"><span class="pane-title">১৩ উপভাষার বিভাজন</span>'
                f'{split_badge_html("মোট", "৭৩,৮৩৪ বাক্য", tone="emerald", compact=True)}</div>',
                unsafe_allow_html=True,
            )
            cls_split = summary.get("cls_split", pd.DataFrame())
            cls_totals = summary.get("cls_totals", pd.DataFrame())
            if not cls_split.empty:
                order = cls_totals["label"].tolist()
                chart_cls = (
                    alt.Chart(cls_split)
                    .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
                    .encode(
                        y=alt.Y("label:N", sort=order, title=None, axis=alt.Axis(labelPadding=8)),
                        x=alt.X("count:Q", title="Sentence Count"),
                        color=alt.Color(
                            "split:N",
                            title=None,
                            legend=alt.Legend(orient="top", direction="horizontal"),
                            scale=alt.Scale(
                                domain=["train", "test"],
                                range=[t["CHART_PRIMARY"], t["CHART_SECONDARY"]],
                            ),
                        ),
                        tooltip=[
                            alt.Tooltip("label:N", title="Dialect"),
                            alt.Tooltip("split:N", title="Split"),
                            alt.Tooltip("count:Q", title="Sentences", format=","),
                        ],
                    )
                    .properties(height=430)
                )
                st.altair_chart(apply_altair_theme(chart_cls, t), width="stretch", theme=None)

    with col_right:
        with st.container(key="ed_card_exp_par"):
            st.markdown(
                f'<div class="pane-header"><span class="pane-title">প্যারালাল কর্পাস বণ্টন</span>'
                f'{split_badge_html("মোট", "৬০,০১৯ জোড়া", tone="blue", compact=True)}</div>',
                unsafe_allow_html=True,
            )
            par_counts = summary.get("par_counts", pd.DataFrame())
            if not par_counts.empty:
                chart_par = (
                    alt.Chart(par_counts)
                    .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
                    .encode(
                        y=alt.Y("language_or_dialect:N", sort="-x", title=None, axis=alt.Axis(labelPadding=8)),
                        x=alt.X("pairs:Q", title="Parallel Pairs"),
                        color=alt.Color(
                            "source_dataset:N",
                            title=None,
                            legend=alt.Legend(orient="top", direction="horizontal", columns=2),
                            scale=alt.Scale(
                                range=[t["CHART_PRIMARY"], t["CHART_SECONDARY"], t["CHART_TERTIARY"], t["CHART_QUATERNARY"]]
                            ),
                        ),
                        tooltip=[
                            alt.Tooltip("language_or_dialect:N", title="Variety"),
                            alt.Tooltip("source_dataset:N", title="Source"),
                            alt.Tooltip("pairs:Q", title="Pairs", format=","),
                        ],
                    )
                    .properties(height=215)
                )
                st.altair_chart(apply_altair_theme(chart_par, t), width="stretch", theme=None)

        with st.container(key="ed_card_exp_wc"):
            st.markdown(
                f'<div class="pane-header"><span class="pane-title">বাক্যের শব্দদৈর্ঘ্য</span>'
                f'{split_badge_html("গড়", "৫.৭৪ শব্দ", tone="indigo", compact=True)}</div>',
                unsafe_allow_html=True,
            )
            word_hist = summary.get("word_hist", pd.DataFrame())
            if not word_hist.empty:
                chart_wc = (
                    alt.Chart(word_hist)
                    .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, color=t["CHART_PRIMARY"])
                    .encode(
                        x=alt.X(
                            "words:O",
                            title="Words per Sentence (26 = 26+)",
                            axis=alt.Axis(values=[1, 5, 10, 15, 20, 26], labelAngle=0),
                        ),
                        y=alt.Y("sentences:Q", title="Frequency"),
                        tooltip=[
                            alt.Tooltip("words:O", title="Words"),
                            alt.Tooltip("sentences:Q", title="Sentences", format=","),
                        ],
                    )
                    .properties(height=165)
                )
                st.altair_chart(apply_altair_theme(chart_wc, t), width="stretch", theme=None)

    render_insight_card(
        "কর্পাস অডিট সারসংক্ষেপ",
        "• <b>শ্রেণি অনুপাত (১৩.৮৬:১):</b> Chakma (১২,৩১১) বনাম Rajshahi (৮৮৮) — <code>class_weight='balanced'</code> ব্যবহৃত।<br>"
        "• <b>নয়েজ ট্যাগ (&lt;&gt;):</b> ৭টি শ্রেণিতে ৩,৬৪৯টি স্পিচ বিরতি ট্যাগ চিহ্নিত (ব্রাউজারে ফিল্টারযোগ্য)।",
    )

    noisy_df = summary.get("noisy_by_class", pd.DataFrame())
    if not noisy_df.empty:
        c_n1, c_n2 = st.columns([1.0, 1.32], gap="large")
        with c_n1:
            with st.container(key="ed_card_exp_noisy"):
                st.markdown(
                    f'<div class="pane-header"><span class="pane-title">&lt;&gt; নয়েজ ট্যাগ</span>'
                    f'{split_badge_html("৩,৬৪৯ বাক্য", "৭ শ্রেণি", tone="amber", compact=True)}</div>',
                    unsafe_allow_html=True,
                )
                chart_noisy = (
                    alt.Chart(noisy_df)
                    .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, color=t["CHART_TERTIARY"])
                    .encode(
                        y=alt.Y("label:N", sort="-x", title=None, axis=alt.Axis(labelPadding=8)),
                        x=alt.X("noisy:Q", title="Noisy <> Rows"),
                        tooltip=[
                            alt.Tooltip("label:N", title="Dialect"),
                            alt.Tooltip("noisy:Q", title="Noisy <> Rows", format=","),
                            alt.Tooltip("total:Q", title="Total Class Rows", format=","),
                        ],
                    )
                    .properties(height=250)
                )
                st.altair_chart(apply_altair_theme(chart_noisy, t), width="stretch", theme=None)
        with c_n2:
            f2 = FIGURE_META["fig2"]
            fig2_path = os.path.join(app_dir, "paper", "figures", f2["file"])
            render_figure_card(fig2_path, f2["badge"], f2["title"], f2["tag"], f2["caption"], t)
    else:
        f2 = FIGURE_META["fig2"]
        fig2_path = os.path.join(app_dir, "paper", "figures", f2["file"])
        render_figure_card(fig2_path, f2["badge"], f2["title"], f2["tag"], f2["caption"], t)

    st.markdown(
        f'<div class="pane-header"><span class="pane-title">৫টি মূল রিসার্চ ডেটাসেট</span>'
        f'{split_badge_html("সমন্বয়", "BanglaLRL-Master", tone="violet", compact=True)}</div>',
        unsafe_allow_html=True,
    )
    _render_source_table()


def render_dataset_explorer(df_cls: pd.DataFrame, df_par: pd.DataFrame, app_dir: str, t: dict) -> None:
    """Entry point for the Dataset Explorer view."""
    df_cls_audit = prepare_cls_audit(df_cls)
    summary = compute_corpus_summary(df_cls_audit, df_par)

    noisy_total = int(df_cls_audit["has_noise_tag"].sum()) if not df_cls_audit.empty else 3649
    render_kpi_strip([
        {
            "label": "Classification",
            "value": to_bn(f"{len(df_cls):,}"),
            "sub": "১৩ শ্রেণি · ৮৫/১৫ স্প্লিট",
            "accent": True,
        },
        {
            "label": "Parallel Pairs",
            "value": to_bn(f"{len(df_par):,}"),
            "sub": "৬ ভাষা · প্রমিত ও ইংরেজি",
            "accent": False,
        },
        {
            "label": "LLM Instructions",
            "value": to_bn("120,038"),
            "sub": "Alpaca JSONL · দ্বিমুখী",
            "accent": False,
        },
        {
            "label": "Sources & Scripts",
            "value": to_bn("৫ সোর্স · ২ লিপি"),
            "sub": f"বাংলা ও চাকমা · {to_bn(f'{noisy_total:,}')} ট্যাগ",
            "accent": False,
        },
    ])

    tab_browse, tab_audit = st.tabs([
        "🔍 ডেটাসেট দেখুন",
        "📈 চার্ট ও গ্রাফ",
    ])

    with tab_browse:
        _render_full_browser(df_cls_audit, df_par, app_dir, t)

    with tab_audit:
        _render_corpus_audit(summary, app_dir, t)
