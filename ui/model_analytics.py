"""Model Analytics, Evaluation Metrics, Confusion Matrix, Learning Curves, and RAG view."""

import html
import os

import altair as alt
import pandas as pd
import streamlit as st

from ui.benchmarks import (
    FEATURE_ABLATION_ROWS,
    FIGURE_META,
    LIVE_MODEL_INFO,
    MODEL_BENCHMARK_ROWS,
    NEURAL_MODELS_SUMMARY,
    PER_CLASS_ROWS,
    RAG_BENCHMARK_ROWS,
    STEP1_AUDIT,
    TOP_CONFUSION_PAIRS,
)
from ui.theme import (
    apply_altair_theme,
    render_figure_card,
    render_insight_card,
    render_kpi_strip,
    split_badge_html,
    to_bn,
)


def _render_editorial_table(
    headers: list[str],
    rows: list[list[str]],
    highlight_flags: list[bool] | None = None,
    num_cols: set[int] | None = None,
    compact: bool = False,
) -> None:
    """Render a clean theme-aware HTML table with optional highlighted best rows and numeric alignment."""
    num_cols = num_cols or set()
    th_html = "".join(
        f'<th class="{"num-col" if i in num_cols else ""}">{html.escape(h)}</th>'
        for i, h in enumerate(headers)
    )
    tr_html = []
    for idx, cells in enumerate(rows):
        is_best = bool(highlight_flags and highlight_flags[idx])
        tr_cls = ' class="row-best"' if is_best else ""
        td_html = "".join(
            f'<td class="{"num-col" if i in num_cols else ""}">{c}</td>'
            for i, c in enumerate(cells)
        )
        tr_html.append(f"<tr{tr_cls}>{td_html}</tr>")
    tbl_cls = "ed-table ed-table-compact" if compact else "ed-table"
    st.markdown(
        f'<div class="ed-table-wrap"><table class="{tbl_cls}"><thead><tr>{th_html}</tr></thead>'
        f'<tbody>{"".join(tr_html)}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def _fig_path(app_dir: str, fig_key: str) -> tuple[str, dict]:
    meta = FIGURE_META[fig_key]
    return os.path.join(app_dir, "paper", "figures", meta["file"]), meta


def _render_subtab_benchmark(app_dir: str, t: dict) -> None:
    df_bench = pd.DataFrame(MODEL_BENCHMARK_ROWS)
    n_models = len(MODEL_BENCHMARK_ROWS)
    pair_rows = []
    y_ticks = []
    label_expr_parts = []
    for i, r in enumerate(MODEL_BENCHMARK_ROWS):
        base_y = (n_models - 1 - i) * 3
        y_ticks.append(base_y)
        display_short = f"★ {r['Short']}" if r["Best"] else r["Short"]
        safe_short = display_short.replace("'", "\\'")
        label_expr_parts.append(f"abs(datum.value - {base_y}) < 0.05 ? '{safe_short}' : ")
        pair_rows.append({**r, "Metric": "Accuracy (%)", "Score": r["Accuracy (%)"], "x0": 65.0, "y_pos": base_y + 0.58})
        pair_rows.append({**r, "Metric": "Macro-F1 (%)", "Score": r["Macro-F1 (%)"], "x0": 65.0, "y_pos": base_y - 0.58})
    df_pair = pd.DataFrame(pair_rows)
    y_label_expr = "".join(label_expr_parts) + "''"

    c1, c2 = st.columns([1.15, 1.0], gap="large")
    with c1:
        with st.container(key="ed_card_bench_bars"):
            st.markdown(
                f'<div class="pane-header"><span class="pane-title">Accuracy বনাম Macro-F1</span>'
                f'{split_badge_html("১১,০৭২ টেস্ট", "১৩ শ্রেণি", tone="emerald", compact=True)}</div>',
                unsafe_allow_html=True,
            )
            base_bars = alt.Chart(df_pair).encode(
                y=alt.Y(
                    "y_pos:Q",
                    scale=alt.Scale(domain=[-1.5, (n_models - 1) * 3 + 1.5]),
                    title=None,
                    axis=alt.Axis(
                        values=y_ticks,
                        labelExpr=y_label_expr,
                        grid=False,
                        ticks=False,
                        domain=False,
                        labelPadding=10,
                    ),
                ),
                x=alt.X("Score:Q", scale=alt.Scale(domain=[65, 89], nice=False), title="Score (%)"),
            )
            bars = base_bars.mark_bar(
                orient="horizontal",
                height=12.5,
                cornerRadiusTopRight=4,
                cornerRadiusBottomRight=4,
            ).encode(
                x2="x0:Q",
                color=alt.Color(
                    "Metric:N",
                    title=None,
                    legend=alt.Legend(orient="top", direction="horizontal"),
                    scale=alt.Scale(
                        domain=["Accuracy (%)", "Macro-F1 (%)"],
                        range=[t["CHART_PRIMARY"], "#6366F1"],
                    ),
                ),
                tooltip=[
                    alt.Tooltip("Short:N", title="Model"),
                    alt.Tooltip("Model Family:N", title="Family"),
                    alt.Tooltip("Metric:N", title="Metric"),
                    alt.Tooltip("Score:Q", title="Score (%)", format=".2f"),
                    alt.Tooltip("Time (s):Q", title="Runtime (s)", format=".2f"),
                ],
            )
            labels = base_bars.mark_text(
                align="left",
                baseline="middle",
                dx=5,
                fontSize=10.8,
                fontWeight="bold",
                color=t["TEXT_MAIN"],
            ).encode(text=alt.Text("Score:Q", format=".2f"))

            st.altair_chart(
                apply_altair_theme((bars + labels).properties(height=440), t),
                width="stretch",
                theme=None,
            )

    with c2:
        with st.container(key="ed_card_bench_eff"):
            st.markdown(
                f'<div class="pane-header"><span class="pane-title">Accuracy বনাম Runtime</span>'
                f'{split_badge_html("সেরা", "দ্রুত ও নির্ভুল", tone="emerald", compact=True)}</div>',
                unsafe_allow_html=True,
            )
            # Explicit shared scales on EVERY layer so Vega-Lite never resets y-domain to 0..90
            x_scale = alt.Scale(type="log", domain=[1, 1600], nice=False, clamp=True)
            y_scale = alt.Scale(domain=[74, 88], nice=False, zero=False, clamp=True)
            x_ticks = [1, 2, 5, 10, 20, 50, 100, 250, 500, 1000]

            # Coordinates on log-x [1..1600] and linear-y [74..88] with generous padding (zero overlap)
            eff_pos = {
                "Ref LinearSVC":  (9.68,   84.22, "center_bot"),
                "Cal. LinearSVC": (23.15,  86.42, "center_top"),
                "LogisticReg":    (58.0,   85.17, "left"),
                "ComplementNB":   (11.5,   80.21, "left"),
                "MultinomialNB":  (1.55,   77.45, "left"),
                "TextCNN":        (39.0,   75.75, "right"),
                "BiLSTM":         (83.78,  78.38, "center_top"),
                "BiGRU":          (130.0,  75.85, "left"),
                "BanglaBERT":     (540.0,  79.95, "center_top"),
                "XLM-R-base":     (950.0,  75.55, "center_bot"),
            }
            df_eff = df_bench.copy()
            df_eff["lbl_x"] = df_eff["Short"].map(lambda s: eff_pos.get(s, (20.0, 80.0, "left"))[0])
            df_eff["lbl_y"] = df_eff["Short"].map(lambda s: eff_pos.get(s, (20.0, 80.0, "left"))[1])
            df_eff["lbl_group"] = df_eff["Short"].map(lambda s: eff_pos.get(s, (20.0, 80.0, "left"))[2])

            # Subtle highlighted "Best Zone" (fast + high accuracy)
            zone_df = pd.DataFrame([{"x1": 1.25, "x2": 50.0, "y1": 83.4, "y2": 87.55}])
            zone_box = (
                alt.Chart(zone_df)
                .mark_rect(
                    fill="#10B981",
                    fillOpacity=0.07 if not t["is_dark"] else 0.12,
                    stroke="#10B981",
                    strokeOpacity=0.45,
                    strokeDash=[4, 3],
                    strokeWidth=1.2,
                    cornerRadius=8,
                )
                .encode(
                    x=alt.X("x1:Q", scale=x_scale, axis=alt.Axis(values=x_ticks, format="~d"), title="Time (seconds, log scale)"),
                    x2="x2:Q",
                    y=alt.Y("y1:Q", scale=y_scale, title="Accuracy (%)"),
                    y2="y2:Q",
                )
            )
            zone_lbl = (
                alt.Chart(pd.DataFrame([{"x": 1.5, "y": 87.22, "txt": "★ Best Zone"}]))
                .mark_text(align="left", baseline="top", fontSize=10.5, fontWeight=700, color="#059669" if not t["is_dark"] else "#34D399")
                .encode(x=alt.X("x:Q", scale=x_scale), y=alt.Y("y:Q", scale=y_scale), text="txt:N")
            )

            # Subtle dashed leader lines connecting offset labels cleanly to their exact dots
            leaders = (
                alt.Chart(df_eff)
                .mark_rule(stroke=t["TEXT_MUTED"], strokeOpacity=0.38, strokeWidth=0.9, strokeDash=[2, 2])
                .encode(
                    x=alt.X("Time (s):Q", scale=x_scale),
                    x2="lbl_x:Q",
                    y=alt.Y("Accuracy (%):Q", scale=y_scale),
                    y2="lbl_y:Q",
                )
            )

            pts = (
                alt.Chart(df_eff)
                .mark_circle(opacity=0.95, stroke=t["TEXT_MAIN"], strokeWidth=1.15)
                .encode(
                    x=alt.X("Time (s):Q", scale=x_scale, axis=alt.Axis(values=x_ticks, format="~d"), title="Time (seconds, log scale)"),
                    y=alt.Y("Accuracy (%):Q", scale=y_scale, title="Accuracy (%)"),
                    size=alt.Size("Macro-F1 (%):Q", scale=alt.Scale(range=[110, 235]), legend=None),
                    color=alt.Color(
                        "Model Family:N",
                        title=None,
                        legend=alt.Legend(orient="top", direction="horizontal", columns=2, labelLimit=240, columnPadding=14),
                        scale=alt.Scale(
                            range=[
                                t["CHART_PRIMARY"],
                                t["CHART_SECONDARY"],
                                t["CHART_TERTIARY"],
                                t["CHART_QUATERNARY"],
                                "#7C3AED",
                            ]
                        ),
                    ),
                    tooltip=[
                        alt.Tooltip("Model:N", title="Architecture"),
                        alt.Tooltip("Accuracy (%):Q", format=".2f"),
                        alt.Tooltip("Macro-F1 (%):Q", format=".2f"),
                        alt.Tooltip("Weighted-F1 (%):Q", format=".2f"),
                        alt.Tooltip("Time (s):Q", format=".2f"),
                    ],
                )
            )
            lbl_shared = {"fontSize": 10.6, "fontWeight": 700, "color": t["TEXT_MAIN"]}
            lbl_left = (
                alt.Chart(df_eff[df_eff["lbl_group"] == "left"])
                .mark_text(align="left", baseline="middle", **lbl_shared)
                .encode(x=alt.X("lbl_x:Q", scale=x_scale), y=alt.Y("lbl_y:Q", scale=y_scale), text="Short:N")
            )
            lbl_right = (
                alt.Chart(df_eff[df_eff["lbl_group"] == "right"])
                .mark_text(align="right", baseline="middle", **lbl_shared)
                .encode(x=alt.X("lbl_x:Q", scale=x_scale), y=alt.Y("lbl_y:Q", scale=y_scale), text="Short:N")
            )
            lbl_top = (
                alt.Chart(df_eff[df_eff["lbl_group"] == "center_top"])
                .mark_text(align="center", baseline="bottom", **lbl_shared)
                .encode(x=alt.X("lbl_x:Q", scale=x_scale), y=alt.Y("lbl_y:Q", scale=y_scale), text="Short:N")
            )
            lbl_bot = (
                alt.Chart(df_eff[df_eff["lbl_group"] == "center_bot"])
                .mark_text(align="center", baseline="top", **lbl_shared)
                .encode(x=alt.X("lbl_x:Q", scale=x_scale), y=alt.Y("lbl_y:Q", scale=y_scale), text="Short:N")
            )

            eff_chart = alt.layer(zone_box, zone_lbl, leaders, pts, lbl_left, lbl_right, lbl_top, lbl_bot).properties(height=440)
            st.altair_chart(
                apply_altair_theme(eff_chart, t),
                width="stretch",
                theme=None,
            )

    headers = ["Model Family", "Architecture & Features", "Acc (%)", "Mac-P", "Mac-R", "Mac-F1", "W-F1", "Time (s)"]
    table_rows = []
    flags = []
    for r in MODEL_BENCHMARK_ROWS:
        badge = ' <span class="ed-pill">Proposed Best</span>' if r["Best"] else ""
        mp_txt = f"{r['Macro-P (%)']:.2f}%" if r["Macro-P (%)"] > 0 else "—"
        mr_txt = f"{r['Macro-R (%)']:.2f}%" if r["Macro-R (%)"] > 0 else "—"
        table_rows.append([
            html.escape(r["Model Family"]),
            f"<strong>{html.escape(r['Model'])}</strong>{badge}" if r["Best"] else html.escape(r["Model"]),
            f"{r['Accuracy (%)']:.2f}%",
            mp_txt,
            mr_txt,
            f"{r['Macro-F1 (%)']:.2f}%",
            f"{r['Weighted-F1 (%)']:.2f}%",
            f"{r['Time (s)']:.2f}s",
        ])
        flags.append(bool(r["Best"]))
    _render_editorial_table(headers, table_rows, flags, num_cols={2, 3, 4, 5, 6, 7})

    # Compact Research Rigor Card (Leakage · 12-Class BN-only · 5-Fold CV · McNemar)
    cal_ev = STEP1_AUDIT.get("model_evaluations", {}).get("Calibrated_LinearSVC_cv5", {})
    cv13 = STEP1_AUDIT.get("five_fold_cv_ref_linearsvc", {}).get("all_13", {})
    leak_cls = STEP1_AUDIT.get("leakage_audit", {}).get("classification", {})
    lf13_acc = cal_ev.get("leak_free_13", {}).get("accuracy_pct", 86.85)
    lf13_n = cal_ev.get("leak_free_13", {}).get("n", 10848)
    bn12_acc = cal_ev.get("bengali_only_12", {}).get("accuracy_pct", 82.56)
    bn12_mf1 = cal_ev.get("bengali_only_12", {}).get("macro_f1_pct", 81.86)
    cv_mean = cv13.get("acc_mean", 84.93)
    cv_std = cv13.get("acc_std", 0.25)
    cv_mf1 = cv13.get("macro_f1_mean", 82.77)
    cv_mf1_std = cv13.get("macro_f1_std", 0.42)
    ov_cnt = leak_cls.get("test_clean_overlap_with_train_rows", 224)
    ov_pct = leak_cls.get("test_clean_overlap_pct", 2.02)
    render_insight_card(
        "🔬 রিসার্চ যাচাই (Leakage · 12-Class · 5-Fold CV · McNemar)",
        f"• <b>Leak-Free টেস্ট (n={lf13_n:,}):</b> <b>{lf13_acc:.2f}%</b> Acc (ওভারল্যাপ {ov_cnt} সারি / {ov_pct:.2f}% বাদ দিলেও স্কোর বাড়ে)<br>"
        f"• <b>12-Class Bengali-Only (Chakma বাদ):</b> <b>{bn12_acc:.2f}%</b> Acc · <b>{bn12_mf1:.2f}%</b> Macro-F1 · <b>0</b> বাংলা→Chakma ভুল<br>"
        f"• <b>5-Fold Stratified CV (Ref SVC, 73,812):</b> <b>{cv_mean:.2f} ± {cv_std:.2f}%</b> Acc · <b>{cv_mf1:.2f} ± {cv_mf1_std:.2f}%</b> Macro-F1<br>"
        f"• <b>McNemar Significance:</b> Unicode T<sub>uni</sub> vs Default Regex <b>p &lt; 10<sup>-300</sup></b> · Word+Char-WB vs Word-Only <b>p = 3.81×10<sup>-116</sup></b>",
    )

    p5, m5 = _fig_path(app_dir, "fig5")
    render_figure_card(p5, m5["badge"], m5["title"], m5["tag"], m5["caption"], t)


def _render_subtab_confusion_and_per_class(app_dir: str, t: dict) -> None:
    c_cm, c_err = st.columns([1.14, 1.0], gap="large")

    with c_cm:
        p7, m7 = _fig_path(app_dir, "fig7")
        render_figure_card(p7, m7["badge"], m7["title"], m7["tag"], m7["caption"], t)

    with c_err:
        top3_parts = []
        for r in PER_CLASS_ROWS[:3]:
            f1_bn = to_bn(format(r["F1-Score (%)"], ".2f"))
            top3_parts.append(f"{html.escape(r['Bangla Name'])} <b>{f1_bn}%</b>")
        top3_txt = " · ".join(top3_parts)
        render_insight_card(
            "📍 লাইভ মডেল বিশ্লেষণ (৮৫.৪৪%)",
            f"• <b>সর্বোচ্চ F1:</b> {top3_txt}<br>"
            "• <b>নিকটবর্তী ক্লাস্টার (Live FIG 07):</b> নরসিংদী → কিশোরগঞ্জ (১৪.১%) ও টাঙ্গাইল (৭.৭%)",
        )

        with st.container(key="ed_card_cm_errors"):
            st.markdown(
                f'<div class="pane-header"><span class="pane-title">শীর্ষ কনফিউশন জোড়া</span>'
                f'{split_badge_html("Live", "FIG 07", tone="indigo", compact=True)}</div>',
                unsafe_allow_html=True,
            )
            err_headers = ["Confusion Pair", "Err", "Rate", "Cluster"]
            err_rows = []
            for r in TOP_CONFUSION_PAIRS:
                rate_cls = "ed-pill ed-pill-rose" if r["Rate (%)"] >= 8.0 else "ed-pill ed-pill-amber"
                clus_cls = "ed-pill ed-pill-blue" if "Haor" in r["Cluster"] else "ed-pill"
                err_rows.append([
                    f"<strong>{html.escape(r['Pair'])}</strong>",
                    to_bn(str(r["Errors"])),
                    f"<span class='{rate_cls}'>{r['Rate (%)']:.2f}%</span>",
                    f"<span class='{clus_cls}'>{html.escape(r['Cluster'])}</span>",
                ])
            _render_editorial_table(err_headers, err_rows, num_cols={1, 2}, compact=True)

    with st.container(key="ed_card_per_class"):
        live_acc_str = f"{LIVE_MODEL_INFO['accuracy']:.2f}%"
        live_n_bn = to_bn(f"{LIVE_MODEL_INFO['test_samples']:,}")
        st.markdown(
            f'<div class="pane-header"><span class="pane-title">১৩ শ্রেণির Precision, Recall ও F1</span>'
            f'{split_badge_html("Live Calibrated SVC", f"{live_acc_str} · {live_n_bn} টেস্ট", tone="emerald", compact=True)}</div>',
            unsafe_allow_html=True,
        )
        pc_headers = ["Dialect / Language", "বাংলা নাম", "Precision (%)", "Recall (%)", "F1-Score (%)", "Test Support"]
        pc_rows = [
            [
                f"<strong>{html.escape(r['Dialect / Language'])}</strong>",
                html.escape(r["Bangla Name"]),
                f"{r['Precision (%)']:.2f}%",
                f"{r['Recall (%)']:.2f}%",
                f"<strong>{r['F1-Score (%)']:.2f}%</strong>",
                f"{r['Support']:,}",
            ]
            for r in PER_CLASS_ROWS
        ]
        live_mp = LIVE_MODEL_INFO.get("macro_precision")
        live_mr = LIVE_MODEL_INFO.get("macro_recall")
        live_mf1 = LIVE_MODEL_INFO["macro_f1"]
        live_wf1 = LIVE_MODEL_INFO["weighted_f1"]
        live_acc = LIVE_MODEL_INFO["accuracy"]
        live_n_str = f"{LIVE_MODEL_INFO['test_samples']:,}"
        pc_rows.append([
            "<strong>Macro Average (Live)</strong>",
            "সকল ১৩ শ্রেণি (গড়)",
            f"{live_mp:.2f}%" if live_mp is not None else "—",
            f"{live_mr:.2f}%" if live_mr is not None else "—",
            f"<strong>{live_mf1:.2f}%</strong>",
            live_n_str,
        ])
        pc_rows.append([
            "<strong>Weighted Average (Live)</strong>",
            "স্যাম্পল-ওয়েটেড গড়",
            "—",
            f"{live_acc:.2f}%",
            f"<strong>{live_wf1:.2f}%</strong>",
            live_n_str,
        ])
        pc_flags = [False] * len(PER_CLASS_ROWS) + [True, True]
        _render_editorial_table(pc_headers, pc_rows, pc_flags, num_cols={2, 3, 4, 5})


def _render_subtab_learning_curves(app_dir: str, t: dict) -> None:
    p6, m6 = _fig_path(app_dir, "fig6")
    render_figure_card(p6, m6["badge"], m6["title"], m6["tag"], m6["caption"], t)

    with st.container(key="ed_card_nn_summary"):
        st.markdown(
            f'<div class="pane-header"><span class="pane-title">নিউরাল মডেল সারসংক্ষেপ (PyTorch)</span>'
            f'{split_badge_html("10 Epochs", "OneCycleLR", tone="violet", compact=True)}</div>',
            unsafe_allow_html=True,
        )
        nn_headers = ["Architecture", "Network Configuration", "Test Acc", "Macro-F1", "Runtime"]
        nn_rows = []
        for idx, r in enumerate(NEURAL_MODELS_SUMMARY):
            is_best = idx == len(NEURAL_MODELS_SUMMARY) - 1
            badge = ' <span class="ed-pill">Best Neural</span>' if is_best else ""
            nn_rows.append([
                f"<strong>{html.escape(r['Architecture'])}</strong>{badge}",
                html.escape(r["Config"]),
                f"<strong>{r['Test Acc (%)']:.2f}%</strong>" if is_best else f"{r['Test Acc (%)']:.2f}%",
                f"<strong>{r['Macro-F1 (%)']:.2f}%</strong>" if is_best else f"{r['Macro-F1 (%)']:.2f}%",
                f"{r['Runtime (s)']:.2f}s",
            ])
        _render_editorial_table(nn_headers, nn_rows, [False, False, True], num_cols={2, 3, 4})


def _render_subtab_ablation(app_dir: str, t: dict) -> None:
    c1, c2 = st.columns([1.0, 1.22], gap="large")

    with c1:
        with st.container(key="ed_card_abl_tok"):
            st.markdown(
                f'<div class="pane-header"><span class="pane-title">Brahmic Unicode Tokenizer</span>'
                f'{split_badge_html("Unicode Gain", "+25.4% F1", tone="emerald", compact=True)}</div>',
                unsafe_allow_html=True,
            )
            tok_df = pd.DataFrame([
                {"Tokenizer": "Default Regex", "Model": "MultinomialNB", "Macro-F1": 46.50},
                {"Tokenizer": "Unicode T_uni (Ours)", "Model": "MultinomialNB", "Macro-F1": 73.06},
                {"Tokenizer": "Default Regex", "Model": "LinearSVC", "Macro-F1": 50.27},
                {"Tokenizer": "Unicode T_uni (Ours)", "Model": "LinearSVC", "Macro-F1": 75.67},
            ])
            base_tok = alt.Chart(tok_df).encode(
                x=alt.X("Model:N", title=None, axis=alt.Axis(labelAngle=0)),
                xOffset="Tokenizer:N",
                y=alt.Y("Macro-F1:Q", scale=alt.Scale(domain=[0, 88]), title="Macro-F1 (%)"),
            )
            bars_tok = base_tok.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                color=alt.Color(
                    "Tokenizer:N",
                    title=None,
                    legend=alt.Legend(orient="top", direction="horizontal"),
                    scale=alt.Scale(
                        domain=["Default Regex", "Unicode T_uni (Ours)"],
                        range=[t["CHART_MUTED"], t["CHART_PRIMARY"]],
                    ),
                ),
                tooltip=["Model:N", "Tokenizer:N", "Macro-F1:Q"],
            )
            txt_tok = base_tok.mark_text(dy=-6, fontSize=10, fontWeight="bold", color=t["TEXT_MAIN"]).encode(
                text=alt.Text("Macro-F1:Q", format=".1f")
            )
            st.altair_chart(apply_altair_theme((bars_tok + txt_tok).properties(height=275), t), width="stretch", theme=None)

    with c2:
        with st.container(key="ed_card_abl_feat"):
            st.markdown(
                f'<div class="pane-header"><span class="pane-title">Feature Granularity (LinearSVC)</span>'
                f'{split_badge_html("Macro-F1", "74.51% → 83.10%", tone="blue", compact=True)}</div>',
                unsafe_allow_html=True,
            )
            short_stage_map = {
                "1. BoW Unigram+Bigram (Unicode)": "1. BoW",
                "2. Word TF-IDF (1–3, Unicode)": "2. Word",
                "3. Char TF-IDF (2–5)": "3. Char",
                "4. Word (1–3) + Char (2–5) Fusion": "4. Word+Char",
                "5. Char-WB TF-IDF (2–5)": "5. Char-WB",
                "6. Word (1–3) + Char-WB (2–5) [Proposed]": "6. Fusion (Ours)",
            }
            feat_df = pd.DataFrame(FEATURE_ABLATION_ROWS)
            feat_df["ShortStage"] = feat_df["Stage"].map(short_stage_map)
            feat_melt = feat_df.melt(
                id_vars=["Stage", "ShortStage"],
                value_vars=["Accuracy (%)", "Macro-F1 (%)"],
                var_name="Metric",
                value_name="Score",
            )
            stage_order = [short_stage_map[r["Stage"]] for r in FEATURE_ABLATION_ROWS]
            chart_feat = (
                alt.Chart(feat_melt)
                .mark_line(point=alt.OverlayMarkDef(size=75), strokeWidth=2.6)
                .encode(
                    x=alt.X("ShortStage:N", sort=stage_order, title=None, axis=alt.Axis(labelAngle=-14)),
                    y=alt.Y("Score:Q", scale=alt.Scale(domain=[73, 87]), title="Score (%)"),
                    color=alt.Color(
                        "Metric:N",
                        title=None,
                        legend=alt.Legend(orient="top", direction="horizontal"),
                        scale=alt.Scale(
                            domain=["Accuracy (%)", "Macro-F1 (%)"],
                            range=[t["CHART_SECONDARY"], t["CHART_PRIMARY"]],
                        ),
                    ),
                    tooltip=["Stage:N", "Metric:N", "Score:Q"],
                )
                .properties(height=275)
            )
            st.altair_chart(apply_altair_theme(chart_feat, t), width="stretch", theme=None)

    p3, m3 = _fig_path(app_dir, "fig3")
    render_figure_card(p3, m3["badge"], m3["title"], m3["tag"], m3["caption"], t)


def _render_subtab_architecture_rag(app_dir: str, t: dict) -> None:
    p1, m1 = _fig_path(app_dir, "fig1")
    render_figure_card(p1, m1["badge"], m1["title"], m1["tag"], m1["caption"], t)

    p4, m4 = _fig_path(app_dir, "fig4")
    render_figure_card(p4, m4["badge"], m4["title"], m4["tag"], m4["caption"], t)

    with st.container(key="ed_card_rag_chart"):
        st.markdown(
            f'<div class="pane-header"><span class="pane-title">Leak-Free Dual-Mode RAG বেঞ্চমার্ক</span>'
            f'{split_badge_html("৩,৭৫৩ অদেখা কুয়েরি", "লাইভ ৪২,৭৭৫ পেয়ার", tone="violet", compact=True)}</div>',
            unsafe_allow_html=True,
        )
        df_rag = pd.DataFrame(RAG_BENCHMARK_ROWS)
        df_rag_melt = df_rag.melt(
            id_vars=["Variety"],
            value_vars=["Unrouted chrF++", "Routed chrF++", "Unrouted BLEU"],
            var_name="RAG Metric",
            value_name="Score",
        )
        rag_order = [r["Variety"] for r in RAG_BENCHMARK_ROWS]
        chart_rag = (
            alt.Chart(df_rag_melt)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Variety:N", sort=rag_order, title=None, axis=alt.Axis(labelAngle=0)),
                xOffset="RAG Metric:N",
                y=alt.Y("Score:Q", scale=alt.Scale(domain=[0, 100]), title="MT Score (0–100)"),
                color=alt.Color(
                    "RAG Metric:N",
                    title=None,
                    legend=alt.Legend(orient="top", direction="horizontal"),
                    scale=alt.Scale(
                        domain=["Unrouted chrF++", "Routed chrF++", "Unrouted BLEU"],
                        range=[t["CHART_PRIMARY"], t["CHART_TERTIARY"], t["CHART_SECONDARY"]],
                    ),
                ),
                tooltip=["Variety:N", "RAG Metric:N", alt.Tooltip("Score:Q", format=".2f")],
            )
            .properties(height=320)
        )
        st.altair_chart(apply_altair_theme(chart_rag, t), width="stretch", theme=None)


def render_model_analytics(app_dir: str, t: dict) -> None:
    """Entry point for Model Performance, Confusion Matrix, Learning Curves, and Architecture view."""
    live_acc = f"{LIVE_MODEL_INFO['accuracy']:.2f}%"
    live_mf1 = f"{LIVE_MODEL_INFO['macro_f1']:.2f}%"
    live_n = to_bn(f"{LIVE_MODEL_INFO['test_samples']:,}")
    ref_rt = float(LIVE_MODEL_INFO.get("ref_linear_svc", {}).get("runtime_s", 9.68))
    live_rt = float(LIVE_MODEL_INFO.get("runtime_s", 23.15))
    render_kpi_strip([
        {
            "label": "Live Model Acc",
            "value": live_acc,
            "sub": f"Calibrated SVC · {live_n} টেস্ট",
            "accent": True,
        },
        {
            "label": "Live Macro-F1",
            "value": live_mf1,
            "sub": "Paper Ref SVC: ৮৫.২৮% / ৮৩.১০%",
            "accent": False,
        },
        {
            "label": "Unicode Gain",
            "value": "+25.40%",
            "sub": "LinearSVC Macro-F1 বুস্ট",
            "accent": False,
        },
        {
            "label": "Ref SVC Speed",
            "value": f"{ref_rt:.2f} sec",
            "sub": f"Calibrated CV: {live_rt:.2f} sec",
            "accent": False,
        },
    ])

    subtab_options = [
        "🏆 মডেল তুলনা",
        "🎯 শ্রেণি ও ভুল",
        "📉 নিউরাল গ্রাফ",
        "🧪 ফিচার পরীক্ষা",
        "🧬 সিস্টেম ও RAG",
    ]
    active_sub = st.segmented_control(
        "অ্যানালিটিক্স ট্যাব",
        options=subtab_options,
        default=subtab_options[0],
        required=True,
        key="analytics_subtab",
        label_visibility="collapsed",
        width="stretch",
    )
    if active_sub == subtab_options[1]:
        _render_subtab_confusion_and_per_class(app_dir, t)
    elif active_sub == subtab_options[2]:
        _render_subtab_learning_curves(app_dir, t)
    elif active_sub == subtab_options[3]:
        _render_subtab_ablation(app_dir, t)
    elif active_sub == subtab_options[4]:
        _render_subtab_architecture_rag(app_dir, t)
    else:
        _render_subtab_benchmark(app_dir, t)
