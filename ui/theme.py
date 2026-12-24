"""Shared Editorial Studio theme tokens, CSS generator, and Altair/figure helpers."""

import base64
import html
import os
import streamlit as st

_BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def to_bn(value):
    """Format ASCII digits as Bengali numerals for consistent UI typography."""
    return str(value).translate(_BN_DIGITS)


def get_theme_tokens(is_dark: bool) -> dict:
    """Return high-contrast Day/Dark color tokens for the Premium Studio UI."""
    if is_dark:
        return {
            "is_dark": True,
            "APP_BG": "#060A14",
            "APP_GRADIENT": (
                "radial-gradient(60% 50% at 8% 4%, rgba(20, 184, 166, 0.24) 0%, rgba(16, 185, 129, 0.08) 48%, transparent 74%), "
                "radial-gradient(56% 48% at 92% 6%, rgba(56, 189, 248, 0.22) 0%, rgba(59, 130, 246, 0.08) 48%, transparent 74%), "
                "radial-gradient(54% 48% at 86% 92%, rgba(139, 92, 246, 0.22) 0%, rgba(99, 102, 241, 0.08) 50%, transparent 75%), "
                "radial-gradient(44% 40% at 16% 88%, rgba(244, 63, 94, 0.11) 0%, transparent 72%), "
                "linear-gradient(155deg, #060A14 0%, #0A1324 52%, #0D1126 100%)"
            ),
            "CARD_BG": "#121A28",
            "CARD_BORDER": "#27354D",
            "CARD_SHADOW": "0 10px 32px rgba(0, 0, 0, 0.48), 0 1px 2px rgba(0, 0, 0, 0.32)",
            "SOFT_SURFACE": "#192233",
            "SOFT_BORDER": "#2E3D56",
            "TEXT_MAIN": "#F8FAFC",
            "TEXT_MUTED": "#CBD5E1",
            "TEXT_FAINT": "#94A3B8",
            "TEXTAREA_BG": "#0E1420",
            "TEXTAREA_BORDER": "#334155",
            "TEXTAREA_COLOR": "#F8FAFC",
            "PLACEHOLDER_COLOR": "#94A3B8",
            "CHIP_BG": "#182132",
            "CHIP_BORDER": "#334155",
            "CHIP_TEXT": "#F8FAFC",
            "CHIP_HOVER_BG": "#233046",
            "CHIP_HOVER_BORDER": "#2DD4BF",
            "CTA_BG": "linear-gradient(125deg, #10B981 0%, #0EA5E9 48%, #6366F1 100%)",
            "CTA_SOLID": "#0D9488",
            "CTA_TEXT": "#FFFFFF",
            "CTA_SHADOW": "0 8px 24px rgba(14, 165, 233, 0.40)",
            "SPOTLIGHT_BG": "linear-gradient(135deg, rgba(45, 212, 191, 0.13) 0%, rgba(56, 189, 248, 0.08) 100%)",
            "SPOTLIGHT_BORDER": "rgba(45, 212, 191, 0.30)",
            "SPOTLIGHT_TEXT": "#FFFFFF",
            "CUE_BG": "rgba(99, 102, 241, 0.16)",
            "CUE_BORDER": "rgba(129, 140, 248, 0.36)",
            "CUE_TEXT": "#E0E7FF",
            "PROB_FILL": "linear-gradient(90deg, #2DD4BF 0%, #38BDF8 55%, #818CF8 100%)",
            "INPUT_ACCENT": "#60A5FA",
            "META_BG": "#192233",
            "META_BORDER": "#2E3D56",
            "OUTPUT_CARD_BG": "#121926",
            "OUTPUT_BORDER": "#273449",
            "OUTPUT_ACCENT": "#2DD4BF",
            "OUTPUT_HERO_TEXT": "#FFFFFF",
            "OUTPUT_TAG": "#2DD4BF",
            "COMP_BG": "#0E1420",
            "COMP_BORDER": "#273449",
            "MENU_BG": "#182132",
            "MENU_HOVER_BG": "#233046",
            "MENU_TEXT": "#F8FAFC",
            "CONF_HIGH_BG": "rgba(16, 185, 129, 0.16)",
            "CONF_HIGH_BD": "rgba(16, 185, 129, 0.38)",
            "CONF_HIGH_TX": "#34D399",
            "CONF_MID_BG": "rgba(245, 158, 11, 0.16)",
            "CONF_MID_BD": "rgba(245, 158, 11, 0.38)",
            "CONF_MID_TX": "#FBBF24",
            "CONF_LOW_BG": "rgba(96, 165, 250, 0.14)",
            "CONF_LOW_BD": "rgba(96, 165, 250, 0.36)",
            "CONF_LOW_TX": "#93C5FD",
            "CHART_PRIMARY": "#2DD4BF",
            "CHART_SECONDARY": "#60A5FA",
            "CHART_TERTIARY": "#FBBF24",
            "CHART_QUATERNARY": "#A78BFA",
            "CHART_MUTED": "#64748B",
            "CHART_GRID": "#222E40",
            "ROW_HIGHLIGHT_BG": "rgba(45, 212, 191, 0.11)",
            "FIG_PLATE_BG": "#FFFFFF",
            "THEME_LABEL": "☀️ লাইট",
        }
    return {
        "is_dark": False,
        "APP_BG": "#F0F6FF",
        "APP_GRADIENT": (
            "radial-gradient(62% 52% at 6% 4%, rgba(16, 185, 129, 0.22) 0%, rgba(16, 185, 129, 0.07) 48%, transparent 74%), "
            "radial-gradient(58% 50% at 94% 6%, rgba(14, 165, 233, 0.22) 0%, rgba(56, 189, 248, 0.08) 48%, transparent 74%), "
            "radial-gradient(52% 44% at 48% 42%, rgba(244, 114, 182, 0.09) 0%, transparent 70%), "
            "radial-gradient(56% 48% at 88% 92%, rgba(139, 92, 246, 0.19) 0%, rgba(167, 139, 250, 0.07) 50%, transparent 75%), "
            "radial-gradient(48% 42% at 14% 88%, rgba(45, 212, 191, 0.15) 0%, transparent 72%), "
            "linear-gradient(155deg, #ECFEF6 0%, #F0F6FF 48%, #F4EFFF 100%)"
        ),
        "CARD_BG": "#FFFFFF",
        "CARD_BORDER": "#E2E8F0",
        "CARD_SHADOW": "0 2px 6px rgba(15, 23, 42, 0.04), 0 12px 32px rgba(15, 23, 42, 0.06)",
        "SOFT_SURFACE": "#F8FAFC",
        "SOFT_BORDER": "#CBD5E1",
        "TEXT_MAIN": "#0F172A",
        "TEXT_MUTED": "#334155",
        "TEXT_FAINT": "#475569",
        "TEXTAREA_BG": "#FFFFFF",
        "TEXTAREA_BORDER": "#CBD5E1",
        "TEXTAREA_COLOR": "#0F172A",
        "PLACEHOLDER_COLOR": "#64748B",
        "CHIP_BG": "#FFFFFF",
        "CHIP_BORDER": "#CBD5E1",
        "CHIP_TEXT": "#0F172A",
        "CHIP_HOVER_BG": "#F8FAFC",
        "CHIP_HOVER_BORDER": "#0D9488",
        "CTA_BG": "linear-gradient(125deg, #059669 0%, #0EA5E9 48%, #6366F1 100%)",
        "CTA_SOLID": "#0D9488",
        "CTA_TEXT": "#FFFFFF",
        "CTA_SHADOW": "0 8px 22px rgba(14, 165, 233, 0.30)",
        "SPOTLIGHT_BG": "linear-gradient(135deg, rgba(16, 185, 129, 0.09) 0%, rgba(14, 165, 233, 0.06) 100%)",
        "SPOTLIGHT_BORDER": "rgba(13, 148, 136, 0.26)",
        "SPOTLIGHT_TEXT": "#064E3B",
        "CUE_BG": "#EEF2FF",
        "CUE_BORDER": "#C7D2FE",
        "CUE_TEXT": "#3730A3",
        "PROB_FILL": "linear-gradient(90deg, #0D9488 0%, #0284C7 55%, #4F46E5 100%)",
        "INPUT_ACCENT": "#2563EB",
        "META_BG": "#ECFDF5",
        "META_BORDER": "#6EE7B7",
        "OUTPUT_CARD_BG": "#FFFFFF",
        "OUTPUT_BORDER": "#CBD5E1",
        "OUTPUT_ACCENT": "#0F766E",
        "OUTPUT_HERO_TEXT": "#0F172A",
        "OUTPUT_TAG": "#0F766E",
        "COMP_BG": "#F8FAFC",
        "COMP_BORDER": "#E2E8F0",
        "MENU_BG": "#FFFFFF",
        "MENU_HOVER_BG": "#F1F5F9",
        "MENU_TEXT": "#0F172A",
        "CONF_HIGH_BG": "#DCFCE7",
        "CONF_HIGH_BD": "#86EFAC",
        "CONF_HIGH_TX": "#166534",
        "CONF_MID_BG": "#FEF3C7",
        "CONF_MID_BD": "#FCD34D",
        "CONF_MID_TX": "#92400E",
        "CONF_LOW_BG": "#EFF6FF",
        "CONF_LOW_BD": "#BFDBFE",
        "CONF_LOW_TX": "#1E40AF",
        "CHART_PRIMARY": "#0F766E",
        "CHART_SECONDARY": "#1B365D",
        "CHART_TERTIARY": "#D97706",
        "CHART_QUATERNARY": "#6366F1",
        "CHART_MUTED": "#64748B",
        "CHART_GRID": "#E2E8F0",
        "ROW_HIGHLIGHT_BG": "rgba(15, 118, 110, 0.08)",
        "FIG_PLATE_BG": "#FFFFFF",
        "THEME_LABEL": "🌙 ডার্ক",
    }


def _nav_tabs_jewel_css(t: dict) -> str:
    """Generate colorful pastel-to-vibrant jewel pill CSS for top nav, corpus tabs, and sub-tabs."""
    is_dark = bool(t["is_dark"])
    if is_dark:
        palettes = [
            ("rgba(16,185,129,0.16)", "rgba(52,211,153,0.40)", "#6EE7B7", "rgba(16,185,129,0.28)", "linear-gradient(135deg,#059669 0%,#0D9488 100%)", "0 8px 24px rgba(16,185,129,0.40)"),
            ("rgba(244,63,94,0.16)", "rgba(251,113,133,0.40)", "#FDA4AF", "rgba(244,63,94,0.28)", "linear-gradient(135deg,#E11D48 0%,#EC4899 100%)", "0 8px 24px rgba(244,63,94,0.40)"),
            ("rgba(59,130,246,0.16)", "rgba(96,165,250,0.40)", "#93C5FD", "rgba(59,130,246,0.28)", "linear-gradient(135deg,#2563EB 0%,#0EA5E9 100%)", "0 8px 24px rgba(59,130,246,0.40)"),
            ("rgba(245,158,11,0.16)", "rgba(251,191,36,0.40)", "#FDE68A", "rgba(245,158,11,0.28)", "linear-gradient(135deg,#D97706 0%,#EA580C 100%)", "0 8px 24px rgba(245,158,11,0.38)"),
            ("rgba(139,92,246,0.18)", "rgba(192,132,252,0.44)", "#DDD6FE", "rgba(139,92,246,0.30)", "linear-gradient(135deg,#4F46E5 0%,#7C3AED 55%,#C026D3 100%)", "0 8px 24px rgba(124,58,237,0.44)"),
        ]
    else:
        palettes = [
            ("linear-gradient(135deg,#ECFDF5 0%,#D1FAE5 100%)", "#6EE7B7", "#065F46", "linear-gradient(135deg,#D1FAE5 0%,#A7F3D0 100%)", "linear-gradient(135deg,#059669 0%,#0D9488 100%)", "0 8px 22px rgba(5,150,105,0.34)"),
            ("linear-gradient(135deg,#FFF1F2 0%,#FFE4E6 100%)", "#FDA4AF", "#9F1239", "linear-gradient(135deg,#FFE4E6 0%,#FECDD3 100%)", "linear-gradient(135deg,#E11D48 0%,#EC4899 100%)", "0 8px 22px rgba(225,29,72,0.34)"),
            ("linear-gradient(135deg,#EFF6FF 0%,#DBEAFE 100%)", "#93C5FD", "#1E40AF", "linear-gradient(135deg,#DBEAFE 0%,#BFDBFE 100%)", "linear-gradient(135deg,#2563EB 0%,#0EA5E9 100%)", "0 8px 22px rgba(37,99,235,0.34)"),
            ("linear-gradient(135deg,#FFFBEB 0%,#FEF3C7 100%)", "#FCD34D", "#92400E", "linear-gradient(135deg,#FEF3C7 0%,#FDE68A 100%)", "linear-gradient(135deg,#D97706 0%,#EA580C 100%)", "0 8px 22px rgba(217,119,6,0.34)"),
            ("linear-gradient(135deg,#F5F3FF 0%,#EDE9FE 55%,#FAE8FF 100%)", "#C4B5FD", "#5B21B6", "linear-gradient(135deg,#EDE9FE 0%,#F3E8FF 100%)", "linear-gradient(135deg,#4F46E5 0%,#7C3AED 55%,#C026D3 100%)", "0 8px 24px rgba(124,58,237,0.36)"),
        ]

    spec = "inset 0 1px 0 rgba(255,255,255,0.16)" if is_dark else "inset 0 1.5px 0 rgba(255,255,255,0.88)"
    rules = []

    def _emit_pill_rules(base_sel: str, active_list: list[str], p_idx: int) -> None:
        bg, bd, tx, hbg, grad, sh = palettes[p_idx]
        active_sel = ", ".join(active_list)
        active_desc = ", ".join(f"{s} *, {s}:hover *" for s in active_list)
        active_hover = ", ".join(f"{s}:hover" for s in active_list)
        rules.append(
            f"{base_sel} {{\n"
            f"    background: {bg} !important;\n"
            f"    border: 1.5px solid {bd} !important;\n"
            f"    color: {tx} !important;\n"
            f"    box-shadow: {spec}, 0 3px 10px rgba(15,23,42,0.04) !important;\n"
            f"}}\n"
            f"{base_sel} * {{\n"
            f"    color: {tx} !important;\n"
            f"    font-weight: 700 !important;\n"
            f"}}\n"
            f"{base_sel}:hover {{\n"
            f"    background: {hbg} !important;\n"
            f"    border-color: {tx} !important;\n"
            f"    transform: translateY(-2px) !important;\n"
            f"    box-shadow: {spec}, {sh} !important;\n"
            f"}}\n"
            f"{active_sel} {{\n"
            f"    background: {grad} !important;\n"
            f"    border: 1.5px solid rgba(255,255,255,0.36) !important;\n"
            f"    color: #FFFFFF !important;\n"
            f"    box-shadow: inset 0 1.5px 0 rgba(255,255,255,0.36), {sh} !important;\n"
            f"}}\n"
            f"{active_desc} {{\n"
            f"    color: #FFFFFF !important;\n"
            f"    font-weight: 700 !important;\n"
            f"    text-shadow: 0 1px 2px rgba(15,23,42,0.22) !important;\n"
            f"}}\n"
            f"{active_hover} {{\n"
            f"    background: {grad} !important;\n"
            f"    border: 1.5px solid rgba(255,255,255,0.45) !important;\n"
            f"    filter: brightness(1.06) !important;\n"
            f"    transform: translateY(-2px) !important;\n"
            f"}}"
        )

    _seg_attrs = (
        "[data-selected]",
        "[aria-checked='true']",
        "[aria-pressed='true']",
        "[data-testid='stBaseButton-segmented_controlActive']",
        "[kind='segmented_controlActive']",
    )

    for nth, pid in enumerate((4, 2, 0), start=1):
        b = f".st-key-main_nav_view div[data-testid='stButtonGroup'] button:nth-of-type({nth})"
        _emit_pill_rules(b, [f"{b}{attr}" for attr in _seg_attrs], pid)

    for nth, pid in enumerate((2, 0, 4), start=1):
        b = f".st-key-explorer_corpus_choice div[data-testid='stButtonGroup'] button:nth-of-type({nth})"
        _emit_pill_rules(b, [f"{b}{attr}" for attr in _seg_attrs], pid)

    for nth in range(1, 6):
        b = f"div[data-testid='stTabs'] [role='tablist'] [role='tab']:nth-of-type({nth})"
        _emit_pill_rules(b, [f"{b}[data-selected]", f"{b}[aria-selected='true']"], nth - 1)
        bs = f".st-key-analytics_subtab div[data-testid='stButtonGroup'] button:nth-of-type({nth})"
        _emit_pill_rules(bs, [f"{bs}{attr}" for attr in _seg_attrs], nth - 1)

    return "\n".join(rules)


def _split_badge_css(t: dict) -> str:
    """Build Light/Dark theme CSS for unified Two-Tone Split Badges."""
    is_dark = bool(t["is_dark"])
    tones = {
        "emerald": ("linear-gradient(135deg,#059669 0%,#0D9488 100%)", "#10B981", "#ECFDF5", "#065F46", "#6EE7B7", "rgba(16,185,129,0.16)", "#6EE7B7", "rgba(52,211,153,0.44)", "rgba(16,185,129,0.16)"),
        "blue":    ("linear-gradient(135deg,#2563EB 0%,#0EA5E9 100%)", "#3B82F6", "#EFF6FF", "#1E40AF", "#93C5FD", "rgba(59,130,246,0.16)", "#93C5FD", "rgba(96,165,250,0.44)", "rgba(37,99,235,0.16)"),
        "indigo":  ("linear-gradient(135deg,#4F46E5 0%,#6366F1 100%)", "#6366F1", "#EEF2FF", "#3730A3", "#A5B4FC", "rgba(99,102,241,0.18)", "#C7D2FE", "rgba(129,140,248,0.44)", "rgba(79,70,229,0.18)"),
        "violet":  ("linear-gradient(135deg,#7C3AED 0%,#C026D3 100%)", "#8B5CF6", "#F5F3FF", "#5B21B6", "#C4B5FD", "rgba(139,92,246,0.18)", "#DDD6FE", "rgba(167,139,250,0.44)", "rgba(124,58,237,0.18)"),
        "amber":   ("linear-gradient(135deg,#D97706 0%,#EA580C 100%)", "#F59E0B", "#FFFBEB", "#92400E", "#FCD34D", "rgba(245,158,11,0.18)", "#FDE68A", "rgba(251,191,36,0.44)", "rgba(217,119,6,0.16)"),
        "rose":    ("linear-gradient(135deg,#E11D48 0%,#EC4899 100%)", "#F43F5E", "#FFF1F2", "#9F1239", "#FDA4AF", "rgba(244,63,94,0.18)", "#FDA4AF", "rgba(251,113,133,0.44)", "rgba(225,29,72,0.16)"),
    }
    rules = [
        ".split-badge {\n"
        "    display: inline-flex;\n"
        "    align-items: stretch;\n"
        "    border-radius: 10px;\n"
        "    overflow: hidden;\n"
        "    font-size: 0.98rem;\n"
        "    font-weight: 700;\n"
        "    line-height: 1.25;\n"
        "    max-width: 100%;\n"
        "    flex-shrink: 0;\n"
        "    transition: transform 0.18s ease, box-shadow 0.18s ease;\n"
        "}\n"
        ".split-badge:hover {\n"
        "    transform: translateY(-1px);\n"
        "}\n"
        ".split-badge-left, .split-badge-right {\n"
        "    display: inline-flex;\n"
        "    align-items: center;\n"
        "    padding: 5px 12px;\n"
        "    white-space: nowrap;\n"
        "}\n"
        ".split-badge-left {\n"
        "    color: #FFFFFF;\n"
        "    text-shadow: 0 1px 1px rgba(15, 23, 42, 0.22);\n"
        "}\n"
        ".split-badge.split-badge-sm {\n"
        "    border-radius: 9px;\n"
        "    font-size: 0.87rem;\n"
        "}\n"
        ".split-badge.split-badge-sm .split-badge-left,\n"
        ".split-badge.split-badge-sm .split-badge-right {\n"
        "    padding: 4px 10px;\n"
        "}\n"
        "@media (max-width: 640px) {\n"
        "    .split-badge-right { white-space: normal; }\n"
        "}"
    ]
    for name, (l_grad, l_bd, r_bg_l, r_tx_l, sep_l, r_bg_d, r_tx_d, bd_d, sh) in tones.items():
        bd = bd_d if is_dark else l_bd
        r_bg = r_bg_d if is_dark else r_bg_l
        r_tx = r_tx_d if is_dark else r_tx_l
        sep = bd_d if is_dark else sep_l
        rules.append(
            f".split-badge-{name} {{\n"
            f"    border: 1.5px solid {bd};\n"
            f"    box-shadow: 0 3px 10px {sh};\n"
            f"}}\n"
            f".split-badge-{name} .split-badge-left {{\n"
            f"    background: {l_grad};\n"
            f"}}\n"
            f".split-badge-{name} .split-badge-right {{\n"
            f"    background: {r_bg};\n"
            f"    color: {r_tx};\n"
            f"    border-left: 1px solid {sep};\n"
            f"}}"
        )
    return "\n".join(rules)


def _studio_jewel_css(t: dict) -> str:
    """Build parameterized CSS for colorful jewel-toned dialect chips & action pills."""
    is_dark = bool(t["is_dark"])
    if is_dark:
        dialect_palettes = [
            ("0", "rgba(16,185,129,0.16)", "rgba(52,211,153,0.42)", "#6EE7B7", "linear-gradient(135deg,#059669 0%,#0D9488 100%)", "0 6px 20px rgba(16,185,129,0.40)"),
            ("1", "rgba(59,130,246,0.16)", "rgba(96,165,250,0.42)", "#93C5FD", "linear-gradient(135deg,#2563EB 0%,#0284C7 100%)", "0 6px 20px rgba(59,130,246,0.40)"),
            ("2", "rgba(139,92,246,0.17)", "rgba(167,139,250,0.42)", "#C4B5FD", "linear-gradient(135deg,#7C3AED 0%,#4F46E5 100%)", "0 6px 20px rgba(139,92,246,0.40)"),
            ("3", "rgba(245,158,11,0.16)", "rgba(251,191,36,0.42)", "#FDE68A", "linear-gradient(135deg,#D97706 0%,#EA580C 100%)", "0 6px 20px rgba(245,158,11,0.38)"),
            ("4", "rgba(244,63,94,0.16)", "rgba(251,113,133,0.42)", "#FDA4AF", "linear-gradient(135deg,#E11D48 0%,#DB2777 100%)", "0 6px 20px rgba(244,63,94,0.40)"),
        ]
        action_pills = [
            ("div.st-key-btn_same_next button", "rgba(14,165,233,0.16)", "rgba(56,189,248,0.42)", "#7DD3FC", "rgba(14,165,233,0.26)"),
            ("div.st-key-btn_shuffle button", "rgba(245,158,11,0.16)", "rgba(251,191,36,0.42)", "#FDE68A", "rgba(245,158,11,0.26)"),
            (".st-key-ed_soft_studio_controls div[data-testid='stPopover'] button", "rgba(139,92,246,0.16)", "rgba(167,139,250,0.42)", "#C4B5FD", "rgba(139,92,246,0.26)"),
            ("div.st-key-btn_same_5 button", "rgba(16,185,129,0.16)", "rgba(52,211,153,0.42)", "#6EE7B7", "rgba(16,185,129,0.28)"),
            ("div.st-key-btn_multi_load button", "rgba(59,130,246,0.16)", "rgba(96,165,250,0.42)", "#93C5FD", "rgba(59,130,246,0.28)"),
            ("div.st-key-btn_clear button", "rgba(244,63,94,0.15)", "rgba(251,113,133,0.40)", "#FDA4AF", "rgba(244,63,94,0.25)"),
            ("div.st-key-copy_btn button", "rgba(20,184,166,0.16)", "rgba(45,212,191,0.42)", "#5EEAD4", "rgba(20,184,166,0.26)"),
            ("div.st-key-tts_btn_bn button", "rgba(30,41,59,0.72)", "rgba(148,163,184,0.32)", "#E2E8F0", "rgba(51,65,85,0.85)"),
            ("div.st-key-tts_btn_en button", "rgba(30,41,59,0.72)", "rgba(148,163,184,0.32)", "#E2E8F0", "rgba(51,65,85,0.85)"),
            ("div.st-key-btn_load_uploaded_batch button", "rgba(245,158,11,0.18)", "rgba(251,191,36,0.45)", "#FDE68A", "rgba(245,158,11,0.30)"),
            ("div.st-key-copy_batch_btn button", "rgba(16,185,129,0.16)", "rgba(52,211,153,0.42)", "#6EE7B7", "rgba(16,185,129,0.26)"),
            ("div.st-key-btn_batch_csv_dlg button", "rgba(59,130,246,0.16)", "rgba(96,165,250,0.42)", "#93C5FD", "rgba(59,130,246,0.26)"),
            ("div.st-key-dlg_batch_confirm_dl div[data-testid='stDownloadButton'] button", "linear-gradient(135deg,#059669 0%,#0D9488 100%)", "transparent", "#FFFFFF", "linear-gradient(135deg,#047857 0%,#0F766E 100%)"),
            ("div.st-key-dlg_batch_cancel_dl button", "rgba(244,63,94,0.16)", "rgba(251,113,133,0.42)", "#FDA4AF", "rgba(244,63,94,0.26)"),
            ("div.st-key-theme_toggle_btn button", "rgba(251,191,36,0.15)", "rgba(251,191,36,0.42)", "#FDE68A", "rgba(251,191,36,0.24)"),
            ("div.st-key-btn_prev_page button", "rgba(59,130,246,0.18)", "rgba(96,165,250,0.48)", "#93C5FD", "rgba(59,130,246,0.32)"),
            ("div.st-key-btn_next_page button", "rgba(139,92,246,0.18)", "rgba(167,139,250,0.48)", "#C4B5FD", "rgba(139,92,246,0.32)"),
            ("div.st-key-btn_page_csv_dlg button", "rgba(16,185,129,0.18)", "rgba(52,211,153,0.48)", "#6EE7B7", "rgba(16,185,129,0.32)"),
            ("div.st-key-btn_full_csv_dlg button", "rgba(245,158,11,0.18)", "rgba(251,191,36,0.48)", "#FDE68A", "rgba(245,158,11,0.32)"),
            ("div.st-key-dlg_confirm_download div[data-testid='stDownloadButton'] button", "linear-gradient(135deg,#059669 0%,#0D9488 100%)", "transparent", "#FFFFFF", "linear-gradient(135deg,#047857 0%,#0F766E 100%)"),
            ("div.st-key-dlg_cancel_download button", "rgba(244,63,94,0.16)", "rgba(251,113,133,0.42)", "#FDA4AF", "rgba(244,63,94,0.26)"),
            ("div[class*='st-key-btn_flt_reset_'] button", "linear-gradient(135deg,rgba(244,63,94,0.24) 0%,rgba(236,72,153,0.20) 100%)", "rgba(251,113,133,0.52)", "#FDA4AF", "linear-gradient(135deg,rgba(244,63,94,0.36) 0%,rgba(236,72,153,0.32) 100%)"),
            ("div[class*='st-key-btn_empty_reset_'] button", "linear-gradient(135deg,rgba(244,63,94,0.24) 0%,rgba(236,72,153,0.20) 100%)", "rgba(251,113,133,0.52)", "#FDA4AF", "linear-gradient(135deg,rgba(244,63,94,0.36) 0%,rgba(236,72,153,0.32) 100%)"),
            ("div[class*='st-key-btn_table_reset_'] button", "linear-gradient(135deg,rgba(244,63,94,0.24) 0%,rgba(236,72,153,0.20) 100%)", "rgba(251,113,133,0.52)", "#FDA4AF", "linear-gradient(135deg,rgba(244,63,94,0.36) 0%,rgba(236,72,153,0.32) 100%)"),
            ("div[class*='st-key-btn_fig_zoom_'] button", "rgba(59,130,246,0.16)", "rgba(96,165,250,0.42)", "#93C5FD", "rgba(59,130,246,0.28)"),
            ("div.st-key-dlg_close_fig_zoom button", "rgba(244,63,94,0.18)", "rgba(251,113,133,0.45)", "#FDA4AF", "rgba(244,63,94,0.28)"),
        ]
        drop_bg, drop_bd, drop_tx = "rgba(99,102,241,0.16)", "rgba(129,140,248,0.48)", "#E0E7FF"
        flt_bg, flt_bd = (
            "linear-gradient(90deg,#10B981 0%,#3B82F6 50%,#8B5CF6 100%) 0 0 / 100% 4px no-repeat, "
            "linear-gradient(180deg,rgba(59,130,246,0.13) 0%,#121926 72%)"
        ), "rgba(96,165,250,0.36)"
        flt_cols = [
            ("flt_dialect_", "rgba(52,211,153,0.46)", "#6EE7B7", "rgba(16,185,129,0.11)"),
            ("flt_split_", "rgba(96,165,250,0.46)", "#93C5FD", "rgba(59,130,246,0.11)"),
            ("flt_src_", "rgba(167,139,250,0.46)", "#C4B5FD", "rgba(139,92,246,0.11)"),
            ("flt_extra_", "rgba(251,191,36,0.46)", "#FDE68A", "rgba(245,158,11,0.11)"),
        ]
        search_bd, search_lbl, search_bg = "rgba(45,212,191,0.48)", "#5EEAD4", "rgba(20,184,166,0.09)"
    else:
        dialect_palettes = [
            ("0", "linear-gradient(135deg,#ECFDF5 0%,#D1FAE5 55%,#CCFBF1 100%)", "#6EE7B7", "#065F46", "linear-gradient(135deg,#059669 0%,#0D9488 100%)", "0 8px 22px rgba(5,150,105,0.36)"),
            ("1", "linear-gradient(135deg,#EFF6FF 0%,#DBEAFE 55%,#E0E7FF 100%)", "#93C5FD", "#1E40AF", "linear-gradient(135deg,#2563EB 0%,#0EA5E9 100%)", "0 8px 22px rgba(37,99,235,0.34)"),
            ("2", "linear-gradient(135deg,#F5F3FF 0%,#EDE9FE 55%,#FAE8FF 100%)", "#C4B5FD", "#5B21B6", "linear-gradient(135deg,#7C3AED 0%,#6366F1 100%)", "0 8px 22px rgba(124,58,237,0.34)"),
            ("3", "linear-gradient(135deg,#FFFBEB 0%,#FEF3C7 55%,#FFEDD5 100%)", "#FCD34D", "#92400E", "linear-gradient(135deg,#D97706 0%,#EA580C 100%)", "0 8px 22px rgba(217,119,6,0.34)"),
            ("4", "linear-gradient(135deg,#FFF1F2 0%,#FFE4E6 55%,#FCE7F3 100%)", "#FDA4AF", "#9F1239", "linear-gradient(135deg,#E11D48 0%,#EC4899 100%)", "0 8px 22px rgba(225,29,72,0.34)"),
        ]
        dialect_hovers = [
            ("linear-gradient(135deg,#D1FAE5 0%,#A7F3D0 100%)", "#10B981"),
            ("linear-gradient(135deg,#DBEAFE 0%,#BFDBFE 100%)", "#3B82F6"),
            ("linear-gradient(135deg,#EDE9FE 0%,#DDD6FE 100%)", "#8B5CF6"),
            ("linear-gradient(135deg,#FEF3C7 0%,#FDE68A 100%)", "#F59E0B"),
            ("linear-gradient(135deg,#FFE4E6 0%,#FECDD3 100%)", "#F43F5E"),
        ]
        action_pills = [
            ("div.st-key-btn_same_next button", "linear-gradient(135deg,#F0F9FF 0%,#E0F2FE 55%,#DBEAFE 100%)", "#7DD3FC", "#0369A1", "linear-gradient(135deg,#E0F2FE 0%,#BAE6FD 100%)"),
            ("div.st-key-btn_shuffle button", "linear-gradient(135deg,#FFFBEB 0%,#FEF3C7 55%,#FFEDD5 100%)", "#FCD34D", "#92400E", "linear-gradient(135deg,#FEF3C7 0%,#FDE68A 100%)"),
            (".st-key-ed_soft_studio_controls div[data-testid='stPopover'] button", "linear-gradient(135deg,#F5F3FF 0%,#EDE9FE 55%,#E0E7FF 100%)", "#C4B5FD", "#5B21B6", "linear-gradient(135deg,#EDE9FE 0%,#DDD6FE 100%)"),
            ("div.st-key-btn_same_5 button", "linear-gradient(135deg,#ECFDF5 0%,#D1FAE5 55%,#A7F3D0 100%)", "#6EE7B7", "#047857", "linear-gradient(135deg,#D1FAE5 0%,#A7F3D0 100%)"),
            ("div.st-key-btn_multi_load button", "linear-gradient(135deg,#EFF6FF 0%,#DBEAFE 55%,#BFDBFE 100%)", "#93C5FD", "#1D4ED8", "linear-gradient(135deg,#DBEAFE 0%,#BFDBFE 100%)"),
            ("div.st-key-btn_clear button", "linear-gradient(135deg,#FFF1F2 0%,#FFE4E6 55%,#FCE7F3 100%)", "#FECDD3", "#BE123C", "linear-gradient(135deg,#FFE4E6 0%,#FECDD3 100%)"),
            ("div.st-key-copy_btn button", "#ECFDF5", "#99F6E4", "#0F766E", "#CCFBF1"),
            ("div.st-key-tts_btn_bn button", "#FFFFFF", "#CBD5E1", "#0F172A", "#F1F5F9"),
            ("div.st-key-tts_btn_en button", "#FFFFFF", "#CBD5E1", "#0F172A", "#F1F5F9"),
            ("div.st-key-btn_load_uploaded_batch button", "linear-gradient(135deg,#FFFBEB 0%,#FEF3C7 55%,#FDE68A 100%)", "#FCD34D", "#92400E", "linear-gradient(135deg,#FEF3C7 0%,#FDE68A 100%)"),
            ("div.st-key-copy_batch_btn button", "linear-gradient(135deg,#ECFDF5 0%,#D1FAE5 55%,#CCFBF1 100%)", "#6EE7B7", "#065F46", "linear-gradient(135deg,#D1FAE5 0%,#A7F3D0 100%)"),
            ("div.st-key-btn_batch_csv_dlg button", "linear-gradient(135deg,#EFF6FF 0%,#DBEAFE 55%,#E0E7FF 100%)", "#93C5FD", "#1E40AF", "linear-gradient(135deg,#DBEAFE 0%,#BFDBFE 100%)"),
            ("div.st-key-dlg_batch_confirm_dl div[data-testid='stDownloadButton'] button", "linear-gradient(135deg,#059669 0%,#0D9488 100%)", "transparent", "#FFFFFF", "linear-gradient(135deg,#047857 0%,#0F766E 100%)"),
            ("div.st-key-dlg_batch_cancel_dl button", "linear-gradient(135deg,#FFF1F2 0%,#FFE4E6 100%)", "#FECDD3", "#BE123C", "#FECDD3"),
            ("div.st-key-theme_toggle_btn button", "linear-gradient(135deg,#EEF2FF 0%,#E0E7FF 55%,#F3E8FF 100%)", "#C7D2FE", "#3730A3", "linear-gradient(135deg,#E0E7FF 0%,#C7D2FE 100%)"),
            ("div.st-key-btn_prev_page button", "linear-gradient(135deg,#EFF6FF 0%,#DBEAFE 55%,#BFDBFE 100%)", "#93C5FD", "#1D4ED8", "linear-gradient(135deg,#DBEAFE 0%,#93C5FD 100%)"),
            ("div.st-key-btn_next_page button", "linear-gradient(135deg,#F5F3FF 0%,#EDE9FE 55%,#DDD6FE 100%)", "#C4B5FD", "#6D28D9", "linear-gradient(135deg,#EDE9FE 0%,#DDD6FE 100%)"),
            ("div.st-key-btn_page_csv_dlg button", "linear-gradient(135deg,#ECFDF5 0%,#D1FAE5 55%,#A7F3D0 100%)", "#6EE7B7", "#047857", "linear-gradient(135deg,#D1FAE5 0%,#A7F3D0 100%)"),
            ("div.st-key-btn_full_csv_dlg button", "linear-gradient(135deg,#FFFBEB 0%,#FEF3C7 55%,#FDE68A 100%)", "#FCD34D", "#B45309", "linear-gradient(135deg,#FEF3C7 0%,#FDE68A 100%)"),
            ("div.st-key-dlg_confirm_download div[data-testid='stDownloadButton'] button", "linear-gradient(135deg,#059669 0%,#0D9488 100%)", "transparent", "#FFFFFF", "linear-gradient(135deg,#047857 0%,#0F766E 100%)"),
            ("div.st-key-dlg_cancel_download button", "linear-gradient(135deg,#FFF1F2 0%,#FFE4E6 100%)", "#FECDD3", "#BE123C", "#FECDD3"),
            ("div[class*='st-key-btn_flt_reset_'] button", "linear-gradient(135deg,#FFF1F2 0%,#FFE4E6 55%,#FCE7F3 100%)", "#FDA4AF", "#BE123C", "linear-gradient(135deg,#FFE4E6 0%,#FECDD3 100%)"),
            ("div[class*='st-key-btn_empty_reset_'] button", "linear-gradient(135deg,#FFF1F2 0%,#FFE4E6 55%,#FCE7F3 100%)", "#FDA4AF", "#BE123C", "linear-gradient(135deg,#FFE4E6 0%,#FECDD3 100%)"),
            ("div[class*='st-key-btn_table_reset_'] button", "linear-gradient(135deg,#FFF1F2 0%,#FFE4E6 55%,#FCE7F3 100%)", "#FDA4AF", "#BE123C", "linear-gradient(135deg,#FFE4E6 0%,#FECDD3 100%)"),
            ("div[class*='st-key-btn_fig_zoom_'] button", "linear-gradient(135deg,#EFF6FF 0%,#DBEAFE 55%,#E0E7FF 100%)", "#93C5FD", "#1E40AF", "linear-gradient(135deg,#DBEAFE 0%,#BFDBFE 100%)"),
            ("div.st-key-dlg_close_fig_zoom button", "linear-gradient(135deg,#FFF1F2 0%,#FFE4E6 100%)", "#FECDD3", "#BE123C", "#FECDD3"),
        ]
        drop_bg, drop_bd, drop_tx = "linear-gradient(135deg,#F5F3FF 0%,#EEF2FF 100%)", "#A5B4FC", "#312E81"
        flt_bg, flt_bd = (
            "linear-gradient(90deg,#10B981 0%,#3B82F6 50%,#8B5CF6 100%) 0 0 / 100% 4px no-repeat, "
            "linear-gradient(160deg,rgba(236,253,245,0.62) 0%,rgba(239,246,255,0.72) 50%,rgba(245,243,255,0.62) 100%) #FFFFFF"
        ), "#BFDBFE"
        flt_cols = [
            ("flt_dialect_", "#34D399", "#047857", "linear-gradient(135deg,#F0FDF4 0%,#ECFDF5 100%)"),
            ("flt_split_", "#60A5FA", "#1D4ED8", "linear-gradient(135deg,#F0F9FF 0%,#EFF6FF 100%)"),
            ("flt_src_", "#A78BFA", "#6D28D9", "linear-gradient(135deg,#FAF5FF 0%,#F5F3FF 100%)"),
            ("flt_extra_", "#FBBF24", "#B45309", "linear-gradient(135deg,#FFFBEB 0%,#FEF3C7 50%)"),
        ]
        search_bd, search_lbl, search_bg = "#2DD4BF", "#0F766E", "linear-gradient(135deg,#F0FDFA 0%,#FFFFFF 65%)"

    rules = []
    spec_bevel = "inset 0 1px 0 rgba(255,255,255,0.16)" if is_dark else "inset 0 1.5px 0 rgba(255,255,255,0.88)"
    glows = [
        "0 10px 26px rgba(16,185,129,0.28)",
        "0 10px 26px rgba(59,130,246,0.28)",
        "0 10px 26px rgba(139,92,246,0.28)",
        "0 10px 26px rgba(245,158,11,0.28)",
        "0 10px 26px rgba(244,63,94,0.28)",
    ]
    dark_hovers = [
        ("rgba(16,185,129,0.28)", "#34D399"),
        ("rgba(59,130,246,0.28)", "#60A5FA"),
        ("rgba(139,92,246,0.29)", "#A78BFA"),
        ("rgba(245,158,11,0.28)", "#FBBF24"),
        ("rgba(244,63,94,0.28)", "#FB7185"),
    ]
    hover_list = dark_hovers if is_dark else dialect_hovers
    for idx, bg, bd, tx, grad, sh in dialect_palettes:
        sel = f".st-key-chip_btn_{idx}"
        hbg, hbd = hover_list[int(idx)]
        rules.append(
            f"{sel} button {{\n"
            f"    background: {bg} !important;\n"
            f"    border: 1.5px solid {bd} !important;\n"
            f"    color: {tx} !important;\n"
            f"    box-shadow: {spec_bevel}, 0 3px 10px rgba(15,23,42,0.05) !important;\n"
            f"}}\n"
            f"{sel} button * {{\n"
            f"    color: {tx} !important;\n"
            f"    font-weight: 700 !important;\n"
            f"}}\n"
            f"{sel} button:hover {{\n"
            f"    background: {hbg} !important;\n"
            f"    border-color: {hbd} !important;\n"
            f"    transform: translateY(-3px) scale(1.02) !important;\n"
            f"    box-shadow: {spec_bevel}, {glows[int(idx)]} !important;\n"
            f"}}\n"
            f"{sel} button[kind='primary'], {sel} button[data-testid='stBaseButton-primary'] {{\n"
            f"    background: {grad} !important;\n"
            f"    border: 1.5px solid rgba(255,255,255,0.32) !important;\n"
            f"    color: #FFFFFF !important;\n"
            f"    box-shadow: inset 0 1.5px 0 rgba(255,255,255,0.38), {sh} !important;\n"
            f"}}\n"
            f"{sel} button[kind='primary'] *, {sel} button[data-testid='stBaseButton-primary'] * {{\n"
            f"    color: #FFFFFF !important;\n"
            f"    font-weight: 700 !important;\n"
            f"}}\n"
            f"{sel} button[kind='primary']:hover, {sel} button[data-testid='stBaseButton-primary']:hover {{\n"
            f"    transform: translateY(-3px) scale(1.02) !important;\n"
            f"    filter: brightness(1.06) !important;\n"
            f"    box-shadow: inset 0 1.5px 0 rgba(255,255,255,0.44), {glows[int(idx)]} !important;\n"
            f"}}"
        )

    for sel, bg, bd, tx, hov in action_pills:
        rules.append(
            f"{sel} {{\n"
            f"    background: {bg} !important;\n"
            f"    border: 1.5px solid {bd} !important;\n"
            f"    color: {tx} !important;\n"
            f"    box-shadow: {spec_bevel}, 0 3px 10px rgba(15,23,42,0.05) !important;\n"
            f"}}\n"
            f"{sel} *, {sel} svg {{\n"
            f"    color: {tx} !important;\n"
            f"    font-weight: 700 !important;\n"
            f"}}\n"
            f"{sel}:hover {{\n"
            f"    background: {hov} !important;\n"
            f"    border-color: {tx} !important;\n"
            f"    transform: translateY(-3px) scale(1.02) !important;\n"
            f"    box-shadow: {spec_bevel}, 0 10px 24px rgba(15,23,42,0.14) !important;\n"
            f"}}"
        )

    for pref, cbd, clbl, cbg in flt_cols:
        rules.append(
            f"div[class*='st-key-{pref}'] label {{\n"
            f"    color: {clbl} !important;\n"
            f"    font-weight: 700 !important;\n"
            f"    font-size: 0.95rem !important;\n"
            f"}}\n"
            f"div[class*='st-key-{pref}'] div[data-testid='stSelectbox'] div:has(> input) {{\n"
            f"    background: {cbg} !important;\n"
            f"    border: 1.5px solid {cbd} !important;\n"
            f"    border-radius: 14px !important;\n"
            f"    box-shadow: {spec_bevel}, 0 3px 10px rgba(15,23,42,0.04) !important;\n"
            f"}}\n"
            f"div[class*='st-key-{pref}'] div[data-testid='stSelectbox'] div:has(> input):hover {{\n"
            f"    transform: translateY(-1px) !important;\n"
            f"    box-shadow: {spec_bevel}, 0 6px 16px rgba(15,23,42,0.08) !important;\n"
            f"}}"
        )

    step_btn_bg = "linear-gradient(135deg,#6366F1 0%,#4F46E5 100%)"
    step_btn_hov = "linear-gradient(135deg,#4F46E5 0%,#4338CA 100%)"
    rules.append(
        f".st-key-more_dropdown_choice div[data-testid='stSelectbox'] div:has(> input) {{\n"
        f"    background: {drop_bg} !important;\n"
        f"    border: 1.5px solid {drop_bd} !important;\n"
        f"    border-radius: 999px !important;\n"
        f"    padding: 0 16px !important;\n"
        f"    box-shadow: {spec_bevel}, 0 3px 10px rgba(15,23,42,0.04) !important;\n"
        f"}}\n"
        f".st-key-more_dropdown_choice div[data-testid='stSelectbox'] input {{\n"
        f"    color: {drop_tx} !important;\n"
        f"    font-weight: 700 !important;\n"
        f"}}\n"
        f"div.st-key-ed_soft_browser_filters {{\n"
        f"    background: {flt_bg} !important;\n"
        f"    border: 1.5px solid {flt_bd} !important;\n"
        f"    padding-top: 22px !important;\n"
        f"}}\n"
        f"div[class*='st-key-flt_search_'] label {{\n"
        f"    color: {search_lbl} !important;\n"
        f"    font-weight: 700 !important;\n"
        f"}}\n"
        f"div[class*='st-key-flt_search_'] div[data-baseweb='input'] {{\n"
        f"    background: {search_bg} !important;\n"
        f"    border: 1.5px solid {search_bd} !important;\n"
        f"    border-radius: 14px !important;\n"
        f"    box-shadow: {spec_bevel}, 0 3px 10px rgba(13,148,136,0.07) !important;\n"
        f"}}\n"
        f"div[class*='st-key-flt_search_'] div[data-baseweb='input']:focus-within {{\n"
        f"    box-shadow: 0 0 0 3px rgba(20,184,166,0.20) !important;\n"
        f"}}\n"
        f".st-key-explorer_page_size label, div[class*='st-key-flt_order_'] label {{\n"
        f"    color: {drop_tx} !important;\n"
        f"    font-weight: 700 !important;\n"
        f"}}\n"
        f".st-key-explorer_page_size div[data-testid='stSelectbox'] div:has(> input),\n"
        f"div[class*='st-key-flt_order_'] div[data-testid='stSelectbox'] div:has(> input) {{\n"
        f"    background: {drop_bg} !important;\n"
        f"    border: 1.5px solid {drop_bd} !important;\n"
        f"    border-radius: 14px !important;\n"
        f"    box-shadow: {spec_bevel}, 0 3px 10px rgba(99,102,241,0.06) !important;\n"
        f"}}\n"
        f".st-key-jump_page_input div[data-baseweb='input'] {{\n"
        f"    background: {drop_bg} !important;\n"
        f"    border: 1.5px solid {drop_bd} !important;\n"
        f"    border-radius: 999px !important;\n"
        f"    min-height: 46px !important;\n"
        f"    padding: 0 6px !important;\n"
        f"    overflow: hidden !important;\n"
        f"    box-shadow: {spec_bevel}, 0 4px 14px rgba(99,102,241,0.12) !important;\n"
        f"}}\n"
        f".st-key-jump_page_input div[data-baseweb='input']:hover {{\n"
        f"    box-shadow: {spec_bevel}, 0 8px 22px rgba(99,102,241,0.24) !important;\n"
        f"    transform: translateY(-1px) !important;\n"
        f"}}\n"
        f".st-key-jump_page_input input {{\n"
        f"    text-align: center !important;\n"
        f"    font-weight: 800 !important;\n"
        f"    font-size: 1.08rem !important;\n"
        f"    color: {drop_tx} !important;\n"
        f"}}\n"
        f".st-key-jump_page_input [data-testid='InputInstructions'] {{\n"
        f"    display: none !important;\n"
        f"}}\n"
        f".st-key-jump_page_input button {{\n"
        f"    background: {step_btn_bg} !important;\n"
        f"    color: #FFFFFF !important;\n"
        f"    border-radius: 999px !important;\n"
        f"    width: 32px !important;\n"
        f"    height: 32px !important;\n"
        f"    margin: 0 2px !important;\n"
        f"    box-shadow: 0 3px 8px rgba(79,70,229,0.28) !important;\n"
        f"    transition: background 0.18s ease, transform 0.18s ease, box-shadow 0.18s ease !important;\n"
        f"}}\n"
        f".st-key-jump_page_input button svg {{\n"
        f"    fill: #FFFFFF !important;\n"
        f"    color: #FFFFFF !important;\n"
        f"}}\n"
        f".st-key-jump_page_input button:hover {{\n"
        f"    background: {step_btn_hov} !important;\n"
        f"    transform: scale(1.08) !important;\n"
        f"    box-shadow: 0 5px 14px rgba(79,70,229,0.38) !important;\n"
        f"}}\n"
        f"div[role='dialog']:not([data-testid='stPopoverBody']) {{\n"
        f"    background: {t['CARD_BG']} !important;\n"
        f"    border: 1.5px solid {t['CARD_BORDER']} !important;\n"
        f"    border-radius: 20px !important;\n"
        f"    color: {t['TEXT_MAIN']} !important;\n"
        f"}}\n"
        f"div[role='dialog'] h1, div[role='dialog'] h2, div[role='dialog'] h3, "
        f"div[role='dialog'] [data-testid='stDialogHeader'] * {{\n"
        f"    color: {t['TEXT_MAIN']} !important;\n"
        f"    font-weight: 800 !important;\n"
        f"}}\n"
        f"div[role='dialog'] button[aria-label='Close'] svg {{\n"
        f"    fill: {t['TEXT_MUTED']} !important;\n"
        f"    color: {t['TEXT_MUTED']} !important;\n"
        f"}}"
    )
    return "\n".join(rules)


def get_app_css(t: dict) -> str:
    """Build complete theme-aware CSS with luxury typography & clean spacious hierarchy."""
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;500;600;700&family=Noto+Sans+Chakma&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stMain"], .main {{
    font-family: 'Hind Siliguri', 'Plus Jakarta Sans', 'Noto Sans Chakma', sans-serif !important;
    color: {t["TEXT_MAIN"]} !important;
    -webkit-font-smoothing: antialiased;
}}
html, body {{
    background: {t["APP_BG"]} !important;
}}
.stApp {{
    background: {t["APP_GRADIENT"]} !important;
    background-repeat: no-repeat !important;
    background-size: cover !important;
}}
[data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stMain"], .main {{
    background: transparent !important;
}}

.block-container {{
    padding-top: 1.4rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1280px !important;
}}

/* Brand Masthead */
.brand-wrap {{
    padding-bottom: 0.15rem;
}}
.brand-divider {{
    height: 1px;
    background: linear-gradient(90deg, {t["OUTPUT_ACCENT"]}33 0%, {t["CARD_BORDER"]} 35%, {t["CARD_BORDER"]} 100%);
    margin: 0.65rem 0 1.05rem 0;
    width: 100%;
}}
.brand-identity {{
    display: inline-flex;
    align-items: center;
    gap: 13px;
    flex-wrap: wrap;
}}
.bd-pill {{
    background: {t["CTA_BG"]};
    color: {t["CTA_TEXT"]};
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.96rem;
    font-weight: 800;
    letter-spacing: 0.07em;
    padding: 6px 13px;
    border-radius: 10px;
    box-shadow: {t["CTA_SHADOW"]};
}}
.brand-headline {{
    font-size: 2.35rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    background: linear-gradient(135deg, {t["TEXT_MAIN"]} 0%, {t["OUTPUT_ACCENT"]} 62%, {t["INPUT_ACCENT"]} 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.15;
}}
.brand-version-badge {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.86rem;
    font-weight: 700;
    color: {t["OUTPUT_ACCENT"]};
    background: {t["META_BG"]};
    border: 1px solid {t["META_BORDER"]};
    padding: 4px 13px;
    border-radius: 999px;
}}
.brand-subtext {{
    font-size: 1.08rem;
    color: {t["TEXT_MUTED"]};
    margin-top: 5px;
    line-height: 1.45;
}}

/* ============================================================================
   PRIMARY TOP NAVIGATION (st.segmented_control -> data-testid="stButtonGroup")
   ============================================================================ */
div[data-testid="stButtonGroup"] {{
    margin-bottom: 1.1rem !important;
    width: 100% !important;
}}
div[data-testid="stButtonGroup"] > div:last-child {{
    background: linear-gradient(90deg, rgba(16,185,129,0.08) 0%, rgba(59,130,246,0.08) 50%, rgba(139,92,246,0.08) 100%) {t["CARD_BG"]} !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 999px !important;
    padding: 7px !important;
    gap: 10px !important;
    box-shadow: {t["CARD_SHADOW"]} !important;
    width: 100% !important;
}}
div[data-testid="stButtonGroup"] button[data-variant="segmented_control"],
div[data-testid="stButtonGroup"] button[kind^="segmented_control"] {{
    position: relative !important;
    overflow: hidden !important;
    border-radius: 999px !important;
    font-weight: 700 !important;
    font-size: 1.07rem !important;
    min-height: 48px !important;
    padding: 8px 20px !important;
    margin: 0 !important;
    transition: all 0.24s cubic-bezier(0.22, 1, 0.36, 1) !important;
    cursor: pointer !important;
}}
div[data-testid="stButtonGroup"] button[data-variant="segmented_control"]::after,
div[data-testid="stButtonGroup"] button[kind^="segmented_control"]::after {{
    content: "" !important;
    position: absolute !important;
    top: 0 !important;
    left: -130% !important;
    width: 55% !important;
    height: 100% !important;
    background: linear-gradient(120deg, transparent 0%, rgba(255,255,255,0.40) 50%, transparent 100%) !important;
    transform: skewX(-24deg) !important;
    transition: left 0.55s cubic-bezier(0.22, 1, 0.36, 1) !important;
    pointer-events: none !important;
}}
div[data-testid="stButtonGroup"] button[data-variant="segmented_control"]:hover::after,
div[data-testid="stButtonGroup"] button[kind^="segmented_control"]:hover::after {{
    left: 145% !important;
}}
div[data-testid="stButtonGroup"] button[data-variant="segmented_control"] *,
div[data-testid="stButtonGroup"] button[kind^="segmented_control"] * {{
    color: inherit !important;
    font-weight: 700 !important;
    font-size: 1.07rem !important;
}}

/* Secondary Corpus Selector & Analytics Sub-Tabs */
.st-key-explorer_corpus_choice div[data-testid="stButtonGroup"] > div:last-child,
.st-key-analytics_subtab div[data-testid="stButtonGroup"] > div:last-child {{
    background: linear-gradient(180deg, {t["SOFT_SURFACE"]} 0%, {t["CARD_BG"]} 100%) !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 18px !important;
    padding: 6px !important;
    flex-wrap: wrap !important;
    box-shadow: {t["CARD_SHADOW"]} !important;
}}
.st-key-analytics_subtab div[data-testid="stButtonGroup"] button[data-variant="segmented_control"],
.st-key-analytics_subtab div[data-testid="stButtonGroup"] button[kind^="segmented_control"] {{
    min-height: 44px !important;
    padding: 7px 14px !important;
    font-size: 1.0rem !important;
    white-space: nowrap !important;
}}
.st-key-analytics_subtab div[data-testid="stButtonGroup"] button[data-variant="segmented_control"] *,
.st-key-analytics_subtab div[data-testid="stButtonGroup"] button[kind^="segmented_control"] * {{
    font-size: 1.0rem !important;
}}

/* ============================================================================
   SUB-TABS (st.tabs -> React Aria <div role="tab" data-testid="stTab">)
   ============================================================================ */
div[data-testid="stTabs"] [role="tablist"] {{
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 10px !important;
    background: linear-gradient(90deg, rgba(16,185,129,0.06) 0%, rgba(59,130,246,0.06) 50%, rgba(139,92,246,0.06) 100%) {t["CARD_BG"]} !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 18px !important;
    padding: 7px !important;
    margin-bottom: 1.15rem !important;
    box-shadow: {t["CARD_SHADOW"]} !important;
}}
div[data-testid="stTabs"] [role="tablist"]::after {{
    display: none !important;
}}
div[data-testid="stTabs"] [role="tab"],
div[data-testid="stTabs"] [data-testid="stTab"] {{
    position: relative !important;
    overflow: hidden !important;
    height: auto !important;
    min-height: 44px !important;
    padding: 8px 20px !important;
    border-radius: 13px !important;
    font-size: 1.03rem !important;
    font-weight: 700 !important;
    transition: all 0.24s cubic-bezier(0.22, 1, 0.36, 1) !important;
    cursor: pointer !important;
}}
div[data-testid="stTabs"] [role="tab"] p,
div[data-testid="stTabs"] [role="tab"] span,
div[data-testid="stTabs"] [data-testid="stTab"] * {{
    color: inherit !important;
    font-weight: 700 !important;
    font-size: 1.03rem !important;
    margin: 0 !important;
    line-height: 1.3 !important;
}}
div[data-testid="stTabs"] .react-aria-SelectionIndicator,
div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
div[data-testid="stTabs"] [data-baseweb="tab-border"] {{
    display: none !important;
}}

/* Colorful Jewel Navigation, Sub-Tab Pills & Two-Tone Split Badges */
{_nav_tabs_jewel_css(t)}
{_split_badge_css(t)}

/* ============================================================================
   UNIFIED EDITORIAL CONTAINER CARDS (st.container(key="ed_card_..."))
   ============================================================================ */
div[class*="st-key-ed_card_"] {{
    background: {t["CARD_BG"]} !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 18px !important;
    padding: 18px 20px !important;
    box-shadow: {t["CARD_SHADOW"]} !important;
    box-sizing: border-box !important;
    margin-bottom: 1.05rem !important;
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease, border-color 0.24s ease !important;
}}
div[class*="st-key-ed_card_"]:hover {{
    box-shadow: 0 14px 36px rgba(15, 23, 42, 0.10) !important;
}}
div[class*="st-key-ed_soft_"] {{
    background: {t["CARD_BG"]} !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 20px !important;
    padding: 16px 20px !important;
    box-shadow: {t["CARD_SHADOW"]} !important;
    box-sizing: border-box !important;
    margin-bottom: 1.05rem !important;
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease !important;
}}
div[class*="st-key-ed_soft_"]:hover {{
    box-shadow: 0 14px 36px rgba(15, 23, 42, 0.10) !important;
}}
div[class*="st-key-ed_card_fig_"] img {{
    border-radius: 12px !important;
    border: 1px solid {t["CARD_BORDER"]} !important;
    background: {t["FIG_PLATE_BG"]} !important;
    padding: 8px !important;
}}

/* Section Bar */
.section-meta-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 0.75rem;
}}
.section-meta-label {{
    font-size: 1.12rem;
    font-weight: 700;
    color: {t["TEXT_MAIN"]};
}}
.active-dialect-pill {{
    display: inline-flex;
    align-items: center;
    font-size: 0.96rem;
    font-weight: 700;
    color: {t["OUTPUT_ACCENT"]};
    background: {t["META_BG"]};
    border: 1px solid {t["META_BORDER"]};
    padding: 4px 14px;
    border-radius: 999px;
}}

/* Secondary Buttons, Download Buttons & Popover Trigger */
.stButton button,
div[data-testid="stDownloadButton"] button,
div[data-testid="stPopover"] button,
button[data-testid="stPopoverButton"] {{
    position: relative !important;
    background: {t["CHIP_BG"]} !important;
    border: 1.5px solid {t["CHIP_BORDER"]} !important;
    border-radius: 999px !important;
    padding: 8px 18px !important;
    min-height: 46px !important;
    box-shadow: {"inset 0 1px 0 rgba(255,255,255,0.14)" if t["is_dark"] else "inset 0 1.5px 0 rgba(255,255,255,0.85)"}, 0 3px 10px rgba(15, 23, 42, 0.05) !important;
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s cubic-bezier(0.22, 1, 0.36, 1), background 0.24s ease, border-color 0.22s ease, filter 0.22s ease !important;
    overflow: hidden !important;
    cursor: pointer !important;
}}
.stButton button::after,
div[data-testid="stDownloadButton"] button::after,
div[data-testid="stPopover"] button::after,
button[data-testid="stPopoverButton"]::after {{
    content: "" !important;
    position: absolute !important;
    top: 0 !important;
    left: -130% !important;
    width: 55% !important;
    height: 100% !important;
    background: linear-gradient(120deg, transparent 0%, rgba(255, 255, 255, 0.42) 50%, transparent 100%) !important;
    transform: skewX(-24deg) !important;
    transition: left 0.55s cubic-bezier(0.22, 1, 0.36, 1) !important;
    pointer-events: none !important;
}}
.stButton button:hover::after,
div[data-testid="stDownloadButton"] button:hover::after,
div[data-testid="stPopover"] button:hover::after,
button[data-testid="stPopoverButton"]:hover::after {{
    left: 145% !important;
}}
.stButton button,
.stButton button div,
.stButton button p,
.stButton button span,
div[data-testid="stDownloadButton"] button,
div[data-testid="stDownloadButton"] button *,
div[data-testid="stPopover"] button,
div[data-testid="stPopover"] button div,
div[data-testid="stPopover"] button p,
div[data-testid="stPopover"] button span,
button[data-testid="stPopoverButton"],
button[data-testid="stPopoverButton"] * {{
    color: {t["CHIP_TEXT"]} !important;
    font-size: 1.03rem !important;
    font-weight: 600 !important;
    line-height: 1.25 !important;
    white-space: normal !important;
    text-align: center !important;
    overflow: hidden !important;
}}
.stButton button svg,
div[data-testid="stDownloadButton"] button svg,
div[data-testid="stPopover"] button svg,
button[data-testid="stPopoverButton"] svg {{
    color: {t["CHIP_TEXT"]} !important;
    fill: currentColor !important;
}}
.stButton button:hover,
div[data-testid="stDownloadButton"] button:hover,
div[data-testid="stPopover"] button:hover,
button[data-testid="stPopoverButton"]:hover {{
    background-color: {t["CHIP_HOVER_BG"]} !important;
    border-color: {t["CHIP_HOVER_BORDER"]} !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 20px rgba(15, 23, 42, 0.10) !important;
}}
.stButton button:active,
div[data-testid="stDownloadButton"] button:active,
div[data-testid="stPopover"] button:active,
button[data-testid="stPopoverButton"]:active {{
    transform: translateY(0px) scale(0.98) !important;
    transition-duration: 0.08s !important;
}}

/* Primary Button */
.stButton button[kind="primary"],
.stButton button[data-testid="stBaseButton-primary"] {{
    background: {t["CTA_BG"]} !important;
    background-size: 165% auto !important;
    border: 1.5px solid rgba(255, 255, 255, 0.26) !important;
    border-radius: 999px !important;
    padding: 9px 22px !important;
    min-height: 46px !important;
    box-shadow: inset 0 1.5px 0 rgba(255, 255, 255, 0.34), {t["CTA_SHADOW"]} !important;
}}
.stButton button[kind="primary"],
.stButton button[kind="primary"] div,
.stButton button[kind="primary"] p,
.stButton button[kind="primary"] span,
.stButton button[data-testid="stBaseButton-primary"],
.stButton button[data-testid="stBaseButton-primary"] div,
.stButton button[data-testid="stBaseButton-primary"] p,
.stButton button[data-testid="stBaseButton-primary"] span {{
    color: {t["CTA_TEXT"]} !important;
    font-size: 1.05rem !important;
    font-weight: 700 !important;
}}
.stButton button[kind="primary"]:hover,
.stButton button[data-testid="stBaseButton-primary"]:hover {{
    background-position: right center !important;
    filter: brightness(1.05) !important;
    transform: translateY(-2px) !important;
    box-shadow: inset 0 1.5px 0 rgba(255, 255, 255, 0.42), 0 12px 28px rgba(37, 99, 235, 0.36) !important;
}}
.stButton button[kind="primary"]:active,
.stButton button[data-testid="stBaseButton-primary"]:active {{
    transform: translateY(0px) scale(0.982) !important;
    transition-duration: 0.08s !important;
}}

/* Selectbox (Streamlit 1.67 React Aria DOM) */
div[data-testid="stSelectbox"] label,
div[data-testid="stTextInput"] label,
div[data-testid="stNumberInput"] label,
div[data-testid="stRadio"] > label {{
    color: {t["TEXT_MUTED"]} !important;
    font-size: 0.96rem !important;
    font-weight: 600 !important;
}}
div[data-testid="stSelectbox"] div:has(> input) {{
    background-color: {t["CHIP_BG"]} !important;
    border: 1px solid {t["CHIP_BORDER"]} !important;
    border-radius: 14px !important;
    min-height: 46px !important;
    padding: 0 13px !important;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03) !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}}
div[data-testid="stSelectbox"] div:has(> input):hover {{
    box-shadow: 0 6px 16px rgba(37, 99, 235, 0.10) !important;
}}
div[data-testid="stSelectbox"] input {{
    color: {t["CHIP_TEXT"]} !important;
    background: transparent !important;
    font-size: 1.02rem !important;
    font-weight: 600 !important;
    font-family: 'Hind Siliguri', sans-serif !important;
}}
div[data-testid="stSelectbox"] input::placeholder {{
    color: {t["TEXT_MUTED"]} !important;
    opacity: 1 !important;
}}
div[data-testid="stSelectbox"] button {{
    background: transparent !important;
    border: none !important;
    min-height: auto !important;
    padding: 2px !important;
    color: {t["CHIP_TEXT"]} !important;
}}
div[data-testid="stSelectbox"] svg {{
    color: {t["CHIP_TEXT"]} !important;
    fill: currentColor !important;
}}

/* TextInput & NumberInput */
div[data-testid="stTextInput"] div[data-baseweb="input"],
div[data-testid="stNumberInput"] div[data-baseweb="input"] {{
    background-color: {t["TEXTAREA_BG"]} !important;
    border: 1px solid {t["TEXTAREA_BORDER"]} !important;
    border-radius: 14px !important;
    min-height: 46px !important;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03) !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}}
div[data-testid="stTextInput"] div[data-baseweb="input"]:hover {{
    box-shadow: 0 6px 16px rgba(13, 148, 136, 0.10) !important;
}}
div[data-testid="stNumberInput"] [data-testid="InputInstructions"] {{
    display: none !important;
}}
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {{
    color: {t["TEXTAREA_COLOR"]} !important;
    background-color: transparent !important;
    font-size: 1.02rem !important;
    font-weight: 500 !important;
}}
div[data-testid="stTextInput"] input::placeholder {{
    color: {t["PLACEHOLDER_COLOR"]} !important;
    opacity: 1 !important;
}}
div[data-testid="stNumberInput"] button {{
    background: {t["SOFT_SURFACE"]} !important;
    border: none !important;
    color: {t["TEXT_MAIN"]} !important;
    min-height: auto !important;
}}
div[data-testid="stNumberInput"] button svg {{
    fill: {t["TEXT_MAIN"]} !important;
}}

/* Dropdown Virtual Menu & Popover Floating Portals (Premium Single-Shell Pill Menu) */
div[data-testid="stSelectboxVirtualDropdown"],
div[data-testid="stPopoverBody"],
div[data-baseweb="popover"],
ul[data-baseweb="menu"] {{
    background: linear-gradient(90deg, #10B981 0%, #3B82F6 50%, #8B5CF6 100%) 0 0 / 100% 3.5px no-repeat {t["MENU_BG"]} !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 16px !important;
    color: {t["MENU_TEXT"]} !important;
    box-shadow: {"0 22px 54px rgba(0, 0, 0, 0.56)" if t["is_dark"] else "0 20px 50px rgba(15, 23, 42, 0.16), 0 4px 14px rgba(37, 99, 235, 0.08)"} !important;
    padding: 8px 4px 6px 4px !important;
}}
div[data-baseweb="popover"]:has(div[data-testid="stPopoverBody"]) {{
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}}
div[data-testid="stPopoverBody"] {{
    min-width: 404px !important;
    width: 428px !important;
    max-width: calc(100vw - 24px) !important;
    max-height: min(86vh, 640px) !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    padding: 18px 18px 16px 18px !important;
    border-radius: 18px !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    background-color: {t["MENU_BG"]} !important;
    background-image: linear-gradient(90deg, #10B981 0%, #3B82F6 50%, #8B5CF6 100%) !important;
    background-size: 100% 4px !important;
    background-position: 0 0 !important;
    background-repeat: no-repeat !important;
    background-clip: border-box !important;
    box-shadow: {"0 22px 54px rgba(0, 0, 0, 0.56)" if t["is_dark"] else "0 20px 50px rgba(15, 23, 42, 0.16), 0 4px 14px rgba(37, 99, 235, 0.08)"} !important;
    box-sizing: border-box !important;
}}
div[data-testid="stPopoverBody"]::-webkit-scrollbar {{
    width: 5px;
}}
div[data-testid="stPopoverBody"]::-webkit-scrollbar-track {{
    background: transparent;
}}
div[data-testid="stPopoverBody"]::-webkit-scrollbar-thumb {{
    background: {t["SOFT_BORDER"]};
    border-radius: 999px;
}}
div[data-testid="stPopoverBody"] [data-testid="stVerticalBlock"] {{
    gap: 10px !important;
}}
div[data-testid="stPopoverBody"] [data-testid="stElementContainer"],
div[data-testid="stPopoverBody"] .stElementContainer,
div[data-testid="stPopoverBody"] [data-testid="stMarkdown"],
div[data-testid="stPopoverBody"] .stMarkdown,
div[data-testid="stPopoverBody"] [data-testid="stMarkdownContainer"] {{
    margin: 0 !important;
    padding: 0 !important;
    height: auto !important;
    min-height: 0 !important;
    overflow: visible !important;
}}
div[data-testid="stPopoverBody"] [data-testid="stHorizontalBlock"] {{
    margin-top: 2px !important;
    margin-bottom: 0 !important;
    overflow: visible !important;
}}
div[data-testid="stPopoverBody"] .pop-sec-head {{
    display: block !important;
    font-size: 0.91rem !important;
    font-weight: 700 !important;
    color: {t["TEXT_MUTED"]} !important;
    letter-spacing: 0.01em !important;
    line-height: 1.5 !important;
    margin: 2px 0 6px 2px !important;
    padding: 0 !important;
}}
div[data-testid="stPopoverBody"] .pop-divider {{
    display: block !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent 0%, {t["CARD_BORDER"]} 14%, {t["CARD_BORDER"]} 86%, transparent 100%) !important;
    margin: 4px 0 2px 0 !important;
    width: 100% !important;
}}
div[data-testid="stPopoverBody"] .stButton button,
div[data-testid="stPopoverBody"] div.st-key-btn_same_5 button,
div[data-testid="stPopoverBody"] div.st-key-btn_multi_load button {{
    min-height: 40px !important;
    height: 40px !important;
    padding: 6px 10px !important;
    border-radius: 12px !important;
    font-size: 0.93rem !important;
    font-weight: 700 !important;
    white-space: nowrap !important;
    transform: none !important;
}}
div[data-testid="stPopoverBody"] .stButton button:hover,
div[data-testid="stPopoverBody"] div.st-key-btn_same_5 button:hover,
div[data-testid="stPopoverBody"] div.st-key-btn_multi_load button:hover {{
    transform: translateY(-1px) !important;
}}
div[data-testid="stPopoverBody"] .stCheckbox {{
    margin: 4px 0 0 2px !important;
}}
div[data-testid="stPopoverBody"] .stCheckbox label {{
    display: flex !important;
    flex-direction: row !important;
    gap: 8px !important;
    align-items: center !important;
}}
div[data-testid="stPopoverBody"] .stCheckbox label p {{
    font-size: 0.93rem !important;
    font-weight: 600 !important;
    color: {t["TEXT_MAIN"]} !important;
    margin: 0 !important;
}}
/* Streamlit 1.67 React Aria Radio DOM: stRadioGroup > div > label[data-testid="stRadioOption"] */
div[data-testid="stPopoverBody"] [data-testid="stRadioGroup"],
div[data-testid="stPopoverBody"] [data-testid="stRadio"] [role="radiogroup"] {{
    display: grid !important;
    grid-template-columns: 1fr 1fr !important;
    gap: 10px !important;
    width: 100% !important;
    margin-top: 2px !important;
}}
div[data-testid="stPopoverBody"] [data-testid="stRadioGroup"] > div {{
    width: 100% !important;
    min-width: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}}
div[data-testid="stPopoverBody"] label[data-testid="stRadioOption"],
div[data-testid="stPopoverBody"] [data-testid="stRadio"] [role="radiogroup"] > label {{
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 6px !important;
    margin: 0 !important;
    padding: 8px 10px !important;
    min-height: 40px !important;
    border-radius: 12px !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    background: {"rgba(255,255,255,0.05)" if t["is_dark"] else "#F8FAFC"} !important;
    cursor: pointer !important;
    transition: border-color 0.18s ease, background 0.18s ease, box-shadow 0.18s ease !important;
    width: 100% !important;
    box-sizing: border-box !important;
    min-width: 0 !important;
}}
div[data-testid="stPopoverBody"] label[data-testid="stRadioOption"]:hover,
div[data-testid="stPopoverBody"] [data-testid="stRadio"] [role="radiogroup"] > label:hover {{
    border-color: {t["INPUT_ACCENT"]} !important;
    background: {"rgba(59,130,246,0.14)" if t["is_dark"] else "#EFF6FF"} !important;
}}
div[data-testid="stPopoverBody"] label[data-testid="stRadioOption"][data-selected],
div[data-testid="stPopoverBody"] label[data-testid="stRadioOption"][data-selected="true"],
div[data-testid="stPopoverBody"] label[data-testid="stRadioOption"]:has(input:checked),
div[data-testid="stPopoverBody"] [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked),
div[data-testid="stPopoverBody"] [data-testid="stRadio"] [role="radiogroup"] > label:has([aria-checked="true"]) {{
    border-color: {"rgba(129,140,248,0.72)" if t["is_dark"] else "#6366F1"} !important;
    background: {"linear-gradient(135deg,rgba(79,70,229,0.28) 0%,rgba(13,148,136,0.22) 100%)" if t["is_dark"] else "linear-gradient(135deg,#EEF2FF 0%,#ECFDF5 100%)"} !important;
    box-shadow: 0 3px 10px rgba(79, 70, 229, 0.16) !important;
}}
div[data-testid="stPopoverBody"] label[data-testid="stRadioOption"] p,
div[data-testid="stPopoverBody"] label[data-testid="stRadioOption"] span,
div[data-testid="stPopoverBody"] [data-testid="stRadio"] [role="radiogroup"] > label p {{
    font-size: 0.85rem !important;
    font-weight: 700 !important;
    color: {t["TEXT_MAIN"]} !important;
    white-space: nowrap !important;
    line-height: 1.25 !important;
    margin: 0 !important;
}}
div[data-testid="stPopoverBody"] [data-testid="stFileUploader"] {{
    width: 100% !important;
    margin-top: 4px !important;
}}
div[data-testid="stPopoverBody"] [data-testid="stFileUploaderDropzone"] {{
    background: {"linear-gradient(135deg,rgba(59,130,246,0.10) 0%,rgba(139,92,246,0.10) 100%)" if t["is_dark"] else "linear-gradient(135deg,#F0F9FF 0%,#F5F3FF 100%)"} !important;
    border: 1.5px dashed {"rgba(129,140,248,0.52)" if t["is_dark"] else "#93C5FD"} !important;
    border-radius: 14px !important;
    padding: 12px 14px !important;
    min-height: auto !important;
    gap: 10px !important;
    transition: border-color 0.18s ease, background 0.18s ease !important;
}}
div[data-testid="stPopoverBody"] [data-testid="stFileUploaderDropzone"]:hover {{
    border-color: {"#A5B4FC" if t["is_dark"] else "#4F46E5"} !important;
}}
div[data-testid="stPopoverBody"] [data-testid="stFileUploaderDropzone"] button {{
    background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 34px !important;
    height: 34px !important;
    padding: 4px 16px !important;
    font-size: 0.9rem !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.28) !important;
}}
div[data-testid="stPopoverBody"] [data-testid="stFileUploaderDropzone"] button * {{
    color: #FFFFFF !important;
    font-weight: 700 !important;
}}
div[data-testid="stPopoverBody"] [data-testid="stFileUploaderDropzoneInstructions"] small,
div[data-testid="stPopoverBody"] [data-testid="stFileUploaderDropzoneInstructions"] span {{
    font-size: 0.8rem !important;
    color: {t["TEXT_MUTED"]} !important;
}}
div[data-testid="stSelectboxVirtualDropdown"] > div,
div[data-testid="stSelectboxVirtualDropdown"] [role="listbox"] {{
    background: transparent !important;
    border: none !important;
    border-radius: 0 !important;
    box-shadow: none !important;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="listbox"]::-webkit-scrollbar {{
    width: 6px;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="listbox"]::-webkit-scrollbar-track {{
    background: transparent;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="listbox"]::-webkit-scrollbar-thumb {{
    background: {t["SOFT_BORDER"]};
    border-radius: 999px;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="option"] {{
    background: transparent !important;
    color: {t["MENU_TEXT"]} !important;
    padding: 2px 6px !important;
    height: auto !important;
    min-height: 38px !important;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="option"] [data-item-hl] {{
    background: transparent !important;
    color: {t["MENU_TEXT"]} !important;
    border: 1px solid transparent !important;
    border-radius: 11px !important;
    padding: 6px 12px !important;
    min-height: 34px !important;
    font-size: 0.98rem !important;
    font-weight: 600 !important;
    transition: background 0.16s ease, border-color 0.16s ease, color 0.16s ease, transform 0.16s ease !important;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover [data-item-hl],
div[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-hovered="true"] [data-item-hl],
div[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused="true"] [data-item-hl] {{
    background: {"rgba(45,212,191,0.16)" if t["is_dark"] else "linear-gradient(135deg, rgba(16,185,129,0.13) 0%, rgba(59,130,246,0.13) 100%)"} !important;
    border-color: {t["META_BORDER"]} !important;
    color: {t["OUTPUT_ACCENT"]} !important;
    transform: translateX(3px) !important;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"] [data-item-hl],
div[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-selected="true"] [data-item-hl] {{
    background: linear-gradient(135deg, #0D9488 0%, #2563EB 100%) !important;
    border-color: transparent !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.28) !important;
    transform: none !important;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"] [data-item-hl] *,
div[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-selected="true"] [data-item-hl] * {{
    color: #FFFFFF !important;
}}
ul[data-baseweb="menu"] li {{
    background: transparent !important;
    color: {t["MENU_TEXT"]} !important;
    border-radius: 10px !important;
    margin: 2px 4px !important;
    padding: 8px 12px !important;
    font-size: 0.98rem !important;
    font-weight: 600 !important;
    transition: background 0.15s ease, color 0.15s ease, transform 0.15s ease !important;
}}
ul[data-baseweb="menu"] li:hover {{
    background: {t["META_BG"]} !important;
    color: {t["OUTPUT_ACCENT"]} !important;
    transform: translateX(3px) !important;
}}
ul[data-baseweb="menu"] li[aria-selected="true"] {{
    background: linear-gradient(135deg, #0D9488 0%, #2563EB 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
}}

/* Checkboxes, Captions, Toasts */
.stCheckbox label,
.stCheckbox label p,
[data-testid="stCaptionContainer"] p {{
    color: {t["TEXT_MAIN"]} !important;
    font-size: 0.94rem !important;
}}
div[data-testid="stToast"] {{
    background-color: {t["CARD_BG"]} !important;
    color: {t["TEXT_MAIN"]} !important;
    border: 1px solid {t["CARD_BORDER"]} !important;
}}

/* TextArea */
div[data-testid="stTextAreaRootElement"] {{
    background-color: {t["TEXTAREA_BG"]} !important;
    border: 1.5px solid {t["TEXTAREA_BORDER"]} !important;
    border-radius: 20px !important;
    box-shadow: {t["CARD_SHADOW"]} !important;
    padding: 6px !important;
    transition: border-color 0.22s ease, box-shadow 0.22s ease !important;
}}
div[data-testid="stTextAreaRootElement"]:hover {{
    border-color: {t["INPUT_ACCENT"]} !important;
    box-shadow: 0 8px 26px rgba(37, 99, 235, 0.12) !important;
}}
div[data-testid="stTextAreaRootElement"] textarea,
.stTextArea textarea {{
    background-color: transparent !important;
    border: none !important;
    color: {t["TEXTAREA_COLOR"]} !important;
    caret-color: {t["TEXTAREA_COLOR"]} !important;
    font-family: 'Hind Siliguri', 'Noto Sans Chakma', sans-serif !important;
    font-size: 1.38rem !important;
    line-height: 1.75 !important;
    min-height: 295px !important;
    padding: 14px 16px !important;
    box-shadow: none !important;
}}
div.st-key-ed_soft_batch_input div[data-testid="stTextAreaRootElement"] textarea,
div.st-key-ed_soft_batch_input .stTextArea textarea {{
    min-height: 158px !important;
    font-size: 1.24rem !important;
    line-height: 1.68 !important;
}}
div[data-testid="stTextAreaRootElement"] textarea::placeholder,
.stTextArea textarea::placeholder {{
    color: {t["PLACEHOLDER_COLOR"]} !important;
    opacity: 1 !important;
}}
div[data-testid="stTextAreaRootElement"]:focus-within {{
    border-color: {t["OUTPUT_ACCENT"]} !important;
    box-shadow: 0 0 0 3px rgba(15, 118, 110, 0.16) !important;
}}
div[data-testid="stTextArea"] [data-testid="InputInstructions"] {{
    color: {t["TEXT_MUTED"]} !important;
    font-size: 0.88rem !important;
}}

/* DataFrame Wrapper: keep outer overflow visible so Show chart & Fullscreen toolbars are never clipped */
div[data-testid="stDataFrame"] {{
    border: none !important;
    box-shadow: none !important;
    overflow: visible !important;
}}
div[data-testid="stDataFrameResizable"] {{
    border: 1px solid {t["CARD_BORDER"]} !important;
    border-radius: 14px !important;
    overflow: hidden !important;
    box-shadow: {t["CARD_SHADOW"]} !important;
}}

/* Chart / DataFrame / Figure Toolbars & Return Actions (Show data <-> Show chart, Fullscreen <-> Close) */
div[data-testid="stElementToolbar"] {{
    z-index: 80 !important;
}}
div[data-testid="stElementToolbar"] [data-testid="stElementToolbarButtonContainer"] {{
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    flex-wrap: nowrap !important;
    width: fit-content !important;
    background: {t["CARD_BG"]} !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 999px !important;
    padding: 3px 5px !important;
    gap: 2px !important;
    box-shadow: {t["CARD_SHADOW"]} !important;
    color: {t["TEXT_MAIN"]} !important;
}}
div[data-testid="stElementToolbar"] [data-testid="stElementToolbarButton"] button {{
    color: {t["TEXT_MAIN"]} !important;
    border-radius: 999px !important;
}}
div[data-testid="stElementToolbar"] [data-testid="stElementToolbarButton"] button:hover {{
    background: {t["SOFT_SURFACE"]} !important;
}}
div[data-testid="stElementToolbar"] [data-testid="stElementToolbarButton"] svg {{
    fill: currentColor !important;
    color: inherit !important;
}}
div[data-testid="stElementToolbar"]:has(button[aria-label^="Show chart"]) {{
    opacity: 1 !important;
    visibility: visible !important;
    pointer-events: auto !important;
    top: auto !important;
    bottom: calc(100% + 6px) !important;
    right: 0 !important;
    z-index: 90 !important;
}}
div[data-testid="stElementToolbar"]:has(button[aria-label^="Close fullscreen"]),
div[data-testid="stFullScreenFrame"] div[data-testid="stElementToolbar"]:has(button[aria-label^="Close fullscreen"]) {{
    position: fixed !important;
    top: 14px !important;
    right: 24px !important;
    left: auto !important;
    bottom: auto !important;
    opacity: 1 !important;
    visibility: visible !important;
    pointer-events: auto !important;
    z-index: 2147483000 !important;
}}
div[data-testid="stElementToolbar"] button[aria-label^="Show chart"] {{
    width: auto !important;
    min-height: 28px !important;
    padding: 3px 11px 3px 8px !important;
    gap: 5px !important;
    display: inline-flex !important;
    align-items: center !important;
    background: {t["META_BG"]} !important;
    border: 1px solid {t["META_BORDER"]} !important;
    color: {t["OUTPUT_ACCENT"]} !important;
    font-weight: 700 !important;
}}
div[data-testid="stElementToolbar"] button[aria-label^="Show chart"]::after {{
    content: "চার্টে ফিরুন";
    font-size: 0.78rem;
    font-weight: 700;
    line-height: 1.2;
    white-space: nowrap;
    color: {t["OUTPUT_ACCENT"]};
}}
div[data-testid="stElementToolbar"] button[aria-label^="Close fullscreen"] {{
    width: auto !important;
    min-height: 28px !important;
    padding: 3px 11px 3px 8px !important;
    gap: 5px !important;
    display: inline-flex !important;
    align-items: center !important;
    background: {"rgba(244,63,94,0.18)" if t["is_dark"] else "#FFF1F2"} !important;
    border: 1px solid {"rgba(251,113,133,0.45)" if t["is_dark"] else "#FDA4AF"} !important;
    color: {"#FDA4AF" if t["is_dark"] else "#BE123C"} !important;
    font-weight: 700 !important;
}}
div[data-testid="stElementToolbar"] button[aria-label^="Close fullscreen"]::after {{
    content: "ফিরে যান (Esc)";
    font-size: 0.78rem;
    font-weight: 700;
    line-height: 1.2;
    white-space: nowrap;
    color: {"#FDA4AF" if t["is_dark"] else "#BE123C"};
}}
div[class*="st-key-ed_card_"] div[data-testid="stDataFrame"]:has(button[aria-label^="Show chart"]) {{
    margin-top: 2.5rem !important;
}}
div[data-testid="stFullScreenFrame"]:has(button[aria-label^="Close fullscreen"]),
body[style*="overflow: hidden"] div[data-testid="stFullScreenFrame"]:has(button[aria-label^="Show chart"]) {{
    background: {t["APP_BG"]} !important;
    color: {t["TEXT_MAIN"]} !important;
    padding: 4.2rem 1.5rem 1.5rem 1.5rem !important;
}}
div[data-testid="stFullScreenFrame"]:has(button[aria-label^="Close fullscreen"]) div[data-testid="stDataFrame"],
body[style*="overflow: hidden"] div[data-testid="stFullScreenFrame"]:has(button[aria-label^="Show chart"]) div[data-testid="stDataFrame"] {{
    padding: 0 !important;
    margin-top: 0 !important;
}}
div[data-testid="stFullScreenFrame"]:has(button[aria-label^="Close fullscreen"]) div[data-testid="stImageContainer"] {{
    align-items: center !important;
}}
div[data-testid="stFullScreenFrame"]:has(button[aria-label^="Close fullscreen"]) div[data-testid="stImageContainer"] img {{
    background: #FFFFFF !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 16px !important;
    padding: 14px !important;
    box-shadow: 0 24px 64px rgba(15, 23, 42, 0.28) !important;
    max-width: calc(100vw - 3rem) !important;
    max-height: calc(100vh - 6.4rem) !important;
    width: auto !important;
    height: auto !important;
    object-fit: contain !important;
    image-rendering: high-quality !important;
    margin: 0 auto !important;
}}
div[data-testid="stVegaLiteChart"] svg {{
    shape-rendering: geometricPrecision !important;
    text-rendering: geometricPrecision !important;
}}
div[role="dialog"]:has(.hd-zoom-host) {{
    width: min(94vw, 1320px) !important;
    max-width: 94vw !important;
}}
.hd-zoom-host {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 8px;
}}
.hd-zoom-meta {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
}}
.hd-zoom-tip {{
    font-size: 0.88rem;
    font-weight: 600;
    color: {t["TEXT_MUTED"]};
    background: {t["SOFT_SURFACE"]};
    border: 1px solid {t["CARD_BORDER"]};
    padding: 4px 12px;
    border-radius: 999px;
}}
div[class*="st-key-btn_fig_zoom_"] button {{
    min-height: 36px !important;
    padding: 5px 14px !important;
    font-size: 0.90rem !important;
}}

/* Pane Header */
.pane-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 10px;
    padding: 0 2px;
}}
.pane-title {{
    font-size: 1.18rem;
    font-weight: 700;
    color: {t["TEXT_MAIN"]};
}}
.pane-meta {{
    font-size: 0.94rem;
    font-weight: 600;
    color: {t["TEXT_MUTED"]};
}}
div[class*="st-key-ed_card_"] .pane-header {{
    justify-content: flex-start;
    gap: 10px;
    padding-right: 136px;
    min-height: 32px;
}}
div[class*="st-key-ed_card_"] .pane-meta {{
    font-size: 0.85rem;
    font-weight: 700;
    color: {t["OUTPUT_ACCENT"]};
    background: {t["META_BG"]};
    border: 1px solid {t["META_BORDER"]};
    padding: 2px 11px;
    border-radius: 999px;
}}

/* KPI Strip Cards (Larger & More Impactful) */
.kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 1.15rem;
}}
@media (max-width: 900px) {{
    .kpi-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
}}
.kpi-card {{
    position: relative;
    overflow: hidden;
    background: {t["CARD_BG"]};
    border: 1.5px solid {t["CARD_BORDER"]};
    border-radius: 17px;
    padding: 18px 19px 16px 19px;
    box-shadow: {t["CARD_SHADOW"]};
    display: flex;
    flex-direction: column;
    gap: 5px;
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}}
.kpi-card::before {{
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
}}
.kpi-card:nth-child(1) {{ background: linear-gradient(180deg, rgba(16, 185, 129, 0.09) 0%, {t["CARD_BG"]} 62%); }}
.kpi-card:nth-child(1)::before {{ background: linear-gradient(90deg, #059669, #14B8A6); }}
.kpi-card:nth-child(1) .kpi-value {{ color: {t["CHART_PRIMARY"]}; }}

.kpi-card:nth-child(2) {{ background: linear-gradient(180deg, rgba(37, 99, 235, 0.08) 0%, {t["CARD_BG"]} 62%); }}
.kpi-card:nth-child(2)::before {{ background: linear-gradient(90deg, #2563EB, #0EA5E9); }}
.kpi-card:nth-child(2) .kpi-value {{ color: {"#60A5FA" if t["is_dark"] else "#1D4ED8"}; }}

.kpi-card:nth-child(3) {{ background: linear-gradient(180deg, rgba(124, 58, 237, 0.08) 0%, {t["CARD_BG"]} 62%); }}
.kpi-card:nth-child(3)::before {{ background: linear-gradient(90deg, #7C3AED, #6366F1); }}
.kpi-card:nth-child(3) .kpi-value {{ color: {"#A78BFA" if t["is_dark"] else "#6D28D9"}; }}

.kpi-card:nth-child(4) {{ background: linear-gradient(180deg, rgba(217, 119, 6, 0.09) 0%, {t["CARD_BG"]} 62%); }}
.kpi-card:nth-child(4)::before {{ background: linear-gradient(90deg, #D97706, #F59E0B); }}
.kpi-card:nth-child(4) .kpi-value {{ color: {"#FBBF24" if t["is_dark"] else "#B45309"}; }}

.kpi-card:hover {{
    transform: translateY(-4px);
    box-shadow: 0 14px 32px rgba(15, 23, 42, 0.11);
}}
.kpi-card:nth-child(1):hover {{ border-color: rgba(16, 185, 129, 0.48); }}
.kpi-card:nth-child(2):hover {{ border-color: rgba(37, 99, 235, 0.48); }}
.kpi-card:nth-child(3):hover {{ border-color: rgba(124, 58, 237, 0.48); }}
.kpi-card:nth-child(4):hover {{ border-color: rgba(217, 119, 6, 0.48); }}
.kpi-label {{
    font-size: 0.94rem;
    font-weight: 600;
    color: {t["TEXT_MUTED"]};
}}
.kpi-value {{
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
    font-size: 2.02rem;
    font-weight: 800;
    color: {t["TEXT_MAIN"]};
    line-height: 1.15;
    letter-spacing: -0.02em;
}}
.kpi-accent {{
    color: {t["OUTPUT_ACCENT"]};
}}
.kpi-sub {{
    font-size: 0.91rem;
    color: {t["TEXT_FAINT"]};
    line-height: 1.35;
}}

/* Compact Insight Strip (Smooth Frosted Card, No Corner Hooks) */
.insight-card {{
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, rgba(13, 148, 136, 0.08) 0%, rgba(37, 99, 235, 0.06) 100%);
    border: 1.5px solid {t["META_BORDER"]};
    border-radius: 17px;
    padding: 16px 19px 14px 19px;
    margin: 0 0 1.0rem 0;
    box-shadow: {t["CARD_SHADOW"]};
}}
.insight-card::before {{
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3.5px;
    background: {t["CTA_BG"]};
}}
.insight-title {{
    font-size: 1.08rem;
    font-weight: 800;
    color: {t["TEXT_MAIN"]};
    margin-bottom: 6px;
}}
.insight-body {{
    font-size: 0.98rem;
    color: {t["TEXT_MUTED"]};
    line-height: 1.58;
}}

/* Exhibition Figure Header & Caption */
.fig-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    padding-right: 46px;
    margin-bottom: 12px;
}}
div[class*="st-key-ed_card_fig_"] div[data-testid="stElementToolbar"] {{
    top: 10px !important;
    right: 10px !important;
}}
.fig-title-wrap {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
}}
.fig-badge {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.82rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    background: {t["CTA_BG"]};
    color: {t["CTA_TEXT"]};
    padding: 4px 10px;
    border-radius: 7px;
}}
.fig-title {{
    font-size: 1.12rem;
    font-weight: 700;
    color: {t["TEXT_MAIN"]};
}}
.fig-tag {{
    font-size: 0.88rem;
    font-weight: 700;
    color: {t["OUTPUT_ACCENT"]};
    background: {t["META_BG"]};
    border: 1px solid {t["META_BORDER"]};
    padding: 3px 12px;
    border-radius: 999px;
}}
.fig-caption {{
    font-size: 0.96rem;
    color: {t["TEXT_MUTED"]};
    margin-top: 8px;
    line-height: 1.5;
}}

/* Editorial HTML Table (Larger Text & Crisp Spacing) */
.ed-table-wrap {{
    background: {t["CARD_BG"]};
    border: 1.5px solid {t["CARD_BORDER"]};
    border-radius: 16px;
    box-shadow: {t["CARD_SHADOW"]};
    overflow-x: auto;
    margin-bottom: 1.05rem;
}}
.ed-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.99rem;
    font-variant-numeric: tabular-nums;
}}
.ed-table th {{
    background: linear-gradient(180deg, rgba(13, 148, 136, 0.08) 0%, {t["SOFT_SURFACE"]} 100%);
    color: {t["TEXT_MAIN"]};
    font-weight: 700;
    text-align: left;
    padding: 13px 16px;
    border-bottom: 1.5px solid {t["CARD_BORDER"]};
    white-space: nowrap;
}}
.ed-table th.num-col,
.ed-table td.num-col {{
    text-align: right;
}}
.ed-table td {{
    color: {t["TEXT_MAIN"]};
    padding: 12px 16px;
    border-bottom: 1px solid {t["CARD_BORDER"]};
    vertical-align: middle;
    line-height: 1.45;
    transition: background 0.16s ease;
}}
.ed-table.ed-table-compact th {{
    padding: 10px 11px;
    font-size: 0.88rem;
}}
.ed-table.ed-table-compact td {{
    padding: 9px 11px;
    font-size: 0.91rem;
    white-space: nowrap;
}}
.ed-table tbody tr:hover td {{
    background: {t["SOFT_SURFACE"]};
}}
.ed-table tr:last-child td {{
    border-bottom: none;
}}
.ed-table tr.row-best td {{
    background: {t["ROW_HIGHLIGHT_BG"]};
    font-weight: 600;
}}
.ed-pill {{
    display: inline-block;
    font-size: 0.82rem;
    font-weight: 700;
    padding: 2px 9px;
    border-radius: 999px;
    background: {t["META_BG"]};
    border: 1px solid {t["META_BORDER"]};
    color: {t["OUTPUT_ACCENT"]};
    white-space: nowrap;
}}
.ed-pill-blue {{
    background: {"rgba(59,130,246,0.16)" if t["is_dark"] else "#EFF6FF"};
    border-color: {"rgba(96,165,250,0.40)" if t["is_dark"] else "#93C5FD"};
    color: {"#93C5FD" if t["is_dark"] else "#1E40AF"};
}}
.ed-pill-rose {{
    background: {"rgba(244,63,94,0.16)" if t["is_dark"] else "#FFF1F2"};
    border-color: {"rgba(251,113,133,0.40)" if t["is_dark"] else "#FDA4AF"};
    color: {"#FDA4AF" if t["is_dark"] else "#BE123C"};
}}
.ed-pill-amber {{
    background: {"rgba(245,158,11,0.16)" if t["is_dark"] else "#FFFBEB"};
    border-color: {"rgba(251,191,36,0.40)" if t["is_dark"] else "#FCD34D"};
    color: {"#FDE68A" if t["is_dark"] else "#92400E"};
}}

/* Colorful Dataset Table Showcase Card (Option 1: Expanded View, No Row Inspector) */
div.st-key-ed_card_dataset_table {{
    background: {t["CARD_BG"]} !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 20px !important;
    padding: 0 0 14px 0 !important;
    box-shadow: {t["CARD_SHADOW"]} !important;
    overflow: visible !important;
    margin-top: 0.75rem !important;
}}
.table-top-strip {{
    height: 4px;
    width: 100%;
    border-radius: 18px 18px 0 0;
    background: linear-gradient(90deg, #0D9488 0%, #2563EB 50%, #7C3AED 100%);
}}
.table-banner-head {{
    background: linear-gradient(135deg, rgba(13, 148, 136, 0.08) 0%, rgba(37, 99, 235, 0.07) 55%, rgba(124, 58, 237, 0.06) 100%);
    display: flex;
    justify-content: flex-start;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    padding: 12px 225px 12px 18px;
    border-bottom: 1px solid {t["CARD_BORDER"]};
}}
.table-banner-left {{
    display: inline-flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
}}
.table-corpus-badge {{
    font-size: 0.96rem;
    font-weight: 700;
    color: #FFFFFF;
    background: linear-gradient(135deg, #2563EB 0%, #4F46E5 100%);
    padding: 4px 13px;
    border-radius: 999px;
    box-shadow: 0 3px 10px rgba(37, 99, 235, 0.25);
}}
.table-tip-pill {{
    font-size: 0.90rem;
    font-weight: 600;
    color: {"#E0E7FF" if t["is_dark"] else "#3730A3"};
    background: {"rgba(99, 102, 241, 0.16)" if t["is_dark"] else "#EEF2FF"};
    border: 1px solid {"rgba(129, 140, 248, 0.35)" if t["is_dark"] else "#C7D2FE"};
    padding: 4px 12px;
    border-radius: 999px;
}}
div.st-key-ed_card_dataset_table div[data-testid="stDataFrame"] {{
    border: none !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    overflow: visible !important;
    padding: 12px 16px 2px 16px !important;
}}
div.st-key-ed_card_dataset_table div[data-testid="stDataFrameResizable"] {{
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 14px !important;
    overflow: hidden !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, {"0.24" if t["is_dark"] else "0.05"}) !important;
}}
div.st-key-ed_card_dataset_table div[data-testid="stElementToolbar"] {{
    opacity: 1 !important;
    visibility: visible !important;
    pointer-events: auto !important;
    top: auto !important;
    bottom: calc(100% + 12px) !important;
    right: 16px !important;
    z-index: 80 !important;
}}
div.st-key-ed_card_dataset_table div[data-testid="stElementToolbar"] button[aria-label^="Show/hide columns"] {{
    width: auto !important;
    min-height: 28px !important;
    padding: 3px 10px 3px 8px !important;
    gap: 5px !important;
    display: inline-flex !important;
    align-items: center !important;
    background: {t["META_BG"]} !important;
    border: 1px solid {t["META_BORDER"]} !important;
    color: {t["OUTPUT_ACCENT"]} !important;
    font-weight: 700 !important;
}}
div.st-key-ed_card_dataset_table div[data-testid="stElementToolbar"] button[aria-label^="Show/hide columns"]::after {{
    content: "কলাম";
    font-size: 0.78rem;
    font-weight: 700;
    line-height: 1.2;
    white-space: nowrap;
    color: {t["OUTPUT_ACCENT"]};
}}
/* Pagination Status Strip & Eye-Catching Match Badges */
.match-status-strip {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    padding: 8px 14px;
    margin: 0.25rem 0 0.75rem 0;
    background: {t["CARD_BG"]};
    border: 1.5px solid {t["CARD_BORDER"]};
    border-radius: 16px;
    box-shadow: {t["CARD_SHADOW"]};
}}
.match-count-pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 1.02rem;
    font-weight: 700;
    color: {t["TEXT_MAIN"]};
    background: {"rgba(16,185,129,0.14)" if t["is_dark"] else "linear-gradient(135deg,#ECFDF5 0%,#F0F9FF 100%)"};
    border: 1px solid {"rgba(52,211,153,0.36)" if t["is_dark"] else "#A7F3D0"};
    padding: 5px 15px;
    border-radius: 999px;
}}
.match-count-pill strong {{
    color: {t["OUTPUT_ACCENT"]};
    font-weight: 800;
}}
.page-limit-pill {{
    display: inline-flex;
    align-items: center;
    font-size: 0.94rem;
    font-weight: 700;
    color: #FFFFFF;
    background: linear-gradient(135deg, #0D9488 0%, #2563EB 55%, #6366F1 100%);
    padding: 5px 15px;
    border-radius: 999px;
    box-shadow: 0 4px 14px rgba(37, 99, 235, 0.28);
}}

.table-footer-hint-wrap {{
    padding: 10px 0 0 18px;
}}
.table-footer-hint {{
    display: inline-flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.89rem;
    font-weight: 600;
    color: {"#CBD5E1" if t["is_dark"] else "#334155"};
    background: {"rgba(99, 102, 241, 0.14)" if t["is_dark"] else "linear-gradient(135deg,#F8FAFC 0%,#EEF2FF 100%)"};
    border: 1px solid {"rgba(129, 140, 248, 0.30)" if t["is_dark"] else "#C7D2FE"};
}}
.hint-chip {{
    display: inline-block;
    padding: 1px 9px;
    border-radius: 999px;
    font-size: 0.80rem;
    font-weight: 800;
    color: {t["OUTPUT_ACCENT"]};
    background: {t["META_BG"]};
    border: 1px solid {t["META_BORDER"]};
}}
div[class*="st-key-btn_table_reset_"] {{
    padding: 10px 16px 0 0 !important;
}}
div[class*="st-key-btn_table_reset_"] button {{
    min-height: 38px !important;
    padding: 6px 16px !important;
    font-size: 0.92rem !important;
}}

/* Prettify & Theme-Align DataFrame Column Menus (Sort / Stats / Autosize / Pin / Hide / Show Columns) */
div[data-testid="stDataFrameColumnMenu"],
div[data-testid="stDataFrameColumnVisibilityMenu"],
div[data-testid="stDataFrameStatisticsMenu"],
div[data-testid="stDataFrameColumnFormattingMenu"] {{
    background: {t["MENU_BG"]} !important;
    border: 1.5px solid {t["CARD_BORDER"]} !important;
    border-radius: 16px !important;
    box-shadow: 0 18px 44px rgba(15, 23, 42, 0.22) !important;
    color: {t["MENU_TEXT"]} !important;
    padding: 6px !important;
    font-family: 'Hind Siliguri', 'Plus Jakarta Sans', sans-serif !important;
}}
div[data-testid="stDataFrameColumnMenu"] [role="menu"] > div:first-child > div {{
    background: {t["SOFT_SURFACE"]} !important;
    border: 1px solid {t["CARD_BORDER"]} !important;
    border-radius: 10px !important;
    color: {t["TEXT_MAIN"]} !important;
}}
div[data-testid="stDataFrameColumnMenu"] [role="menu"] > div:first-child button,
div[data-testid="stDataFrameColumnMenu"] [role="menu"] > div:first-child span {{
    color: {t["TEXT_MAIN"]} !important;
    font-weight: 700 !important;
}}
div[data-testid="stDataFrameColumnMenu"] [role="menu"] > div:first-child button:hover {{
    background: {t["META_BG"]} !important;
    color: {t["OUTPUT_ACCENT"]} !important;
}}
div[data-testid="stDataFrameColumnMenu"] [role="menuitem"],
div[data-testid="stDataFrameColumnFormattingMenu"] [role="menuitem"] {{
    color: {t["MENU_TEXT"]} !important;
    border-radius: 10px !important;
    padding: 7px 11px !important;
    font-weight: 600 !important;
    font-size: 0.93rem !important;
    transition: background 0.15s ease, color 0.15s ease !important;
}}
div[data-testid="stDataFrameColumnMenu"] [role="menuitem"]:hover,
div[data-testid="stDataFrameColumnMenu"] [role="menuitem"][aria-expanded="true"],
div[data-testid="stDataFrameColumnFormattingMenu"] [role="menuitem"]:hover {{
    background: {t["META_BG"]} !important;
    color: {t["OUTPUT_ACCENT"]} !important;
}}
div[data-testid="stDataFrameColumnMenu"] svg,
div[data-testid="stDataFrameColumnVisibilityMenu"] svg,
div[data-testid="stDataFrameColumnFormattingMenu"] svg {{
    fill: currentColor !important;
    color: inherit !important;
}}
div[data-testid="stDataFrameColumnMenu"] hr,
div[data-testid="stDataFrameColumnVisibilityMenu"] hr,
div[data-testid="stDataFrameStatisticsMenu"] hr {{
    border-color: {t["CARD_BORDER"]} !important;
    background-color: {t["CARD_BORDER"]} !important;
}}
div[data-testid="stDataFrameColumnVisibilityMenu"] label {{
    color: {t["MENU_TEXT"]} !important;
    border-radius: 9px !important;
    padding: 7px 11px !important;
    font-weight: 600 !important;
    transition: background 0.15s ease, color 0.15s ease !important;
}}
div[data-testid="stDataFrameColumnVisibilityMenu"] label:hover {{
    background: {t["META_BG"]} !important;
    color: {t["OUTPUT_ACCENT"]} !important;
}}
div[data-testid="stDataFrameColumnVisibilityMenu"] span[data-checked="true"],
div[data-testid="stDataFrameColumnVisibilityMenu"] span[data-indeterminate="true"] {{
    background: {t["OUTPUT_ACCENT"]} !important;
    border-color: {t["OUTPUT_ACCENT"]} !important;
    color: #FFFFFF !important;
}}
div[data-testid="stDataFrameStatisticsMenu"] dt {{
    color: {t["TEXT_MUTED"]} !important;
    font-weight: 600 !important;
}}
div[data-testid="stDataFrameStatisticsMenu"] dd {{
    color: {t["TEXT_MAIN"]} !important;
    font-weight: 700 !important;
}}
div[data-testid="stDataFrameStatisticsChart"] {{
    background: {t["SOFT_SURFACE"]} !important;
    border-radius: 10px !important;
}}

/* CSV Confirmation Dialog Card */
.dlg-summary-card {{
    background: {t["SOFT_SURFACE"]};
    border: 1.5px solid {t["CARD_BORDER"]};
    border-radius: 16px;
    overflow: hidden;
    margin-bottom: 1rem;
}}
.dlg-top-strip {{
    height: 4px;
    width: 100%;
    background: linear-gradient(90deg, #059669 0%, #2563EB 55%, #7C3AED 100%);
}}
.dlg-body {{
    padding: 15px 18px;
}}
.dlg-question {{
    font-size: 1.2rem;
    font-weight: 800;
    color: {t["TEXT_MAIN"]};
    margin-bottom: 10px;
}}
.dlg-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 10px;
}}
.dlg-pill {{
    font-size: 0.92rem;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 999px;
    border: 1px solid transparent;
}}
.dlg-pill-blue {{
    background: {"rgba(59,130,246,0.16)" if t["is_dark"] else "#EFF6FF"};
    border-color: {"rgba(96,165,250,0.40)" if t["is_dark"] else "#93C5FD"};
    color: {"#93C5FD" if t["is_dark"] else "#1E40AF"};
}}
.dlg-pill-green {{
    background: {"rgba(16,185,129,0.16)" if t["is_dark"] else "#ECFDF5"};
    border-color: {"rgba(52,211,153,0.40)" if t["is_dark"] else "#6EE7B7"};
    color: {"#6EE7B7" if t["is_dark"] else "#065F46"};
}}
.dlg-pill-amber {{
    background: {"rgba(245,158,11,0.16)" if t["is_dark"] else "#FFFBEB"};
    border-color: {"rgba(251,191,36,0.40)" if t["is_dark"] else "#FCD34D"};
    color: {"#FDE68A" if t["is_dark"] else "#92400E"};
}}
.dlg-filename {{
    font-size: 0.94rem;
    color: {t["TEXT_MUTED"]};
}}

/* Single Sentence Editorial Output Card — De-boxed & Harmonized */
.master-output-card {{
    background: {t["OUTPUT_CARD_BG"]};
    border: 1px solid {t["CARD_BORDER"]};
    border-radius: 20px;
    padding: 0;
    margin-bottom: 0.90rem;
    box-shadow: {t["CARD_SHADOW"]};
    overflow: hidden;
    display: flex;
    flex-direction: column;
}}
.output-top-strip {{
    height: 3.5px;
    width: 100%;
    background: {"linear-gradient(90deg,#14B8A6 0%,#0D9488 100%)" if t["is_dark"] else "linear-gradient(90deg,#0D9488 0%,#0F766E 100%)"};
}}
.output-meta-bar {{
    background: {"rgba(20, 184, 166, 0.05)" if t["is_dark"] else "rgba(15, 118, 110, 0.03)"};
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    padding: 0.95rem 1.4rem;
    border-bottom: 1px solid {t["CARD_BORDER"]};
}}
.master-card-body {{
    padding: 1.25rem 1.4rem 1.35rem 1.4rem;
    display: flex;
    flex-direction: column;
    gap: 1.15rem;
}}
.dialect-title-large {{
    color: {t["TEXT_MAIN"]};
    font-size: 1.44rem;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
}}
.dialect-dot {{
    width: 11px;
    height: 11px;
    border-radius: 999px;
    background: {"#2DD4BF" if t["is_dark"] else "#0F766E"};
    box-shadow: {"0 0 0 4px rgba(45,212,191,0.18)" if t["is_dark"] else "0 0 0 4px rgba(15,118,110,0.14)"};
    display: inline-block;
    flex-shrink: 0;
}}
.meta-region-pill {{
    font-size: 0.84rem;
    font-weight: 600;
    color: {t["TEXT_MUTED"]};
    background: {"rgba(148,163,184,0.14)" if t["is_dark"] else "#F1F5F9"};
    padding: 3px 11px;
    border-radius: 999px;
    line-height: 1.35;
}}
.meta-src-pill {{
    font-size: 0.80rem;
    font-weight: 700;
    color: {"#5EEAD4" if t["is_dark"] else "#0F766E"};
    background: {"rgba(20,184,166,0.14)" if t["is_dark"] else "#ECFDF5"};
    padding: 3px 11px;
    border-radius: 999px;
    line-height: 1.35;
}}
.dialect-pin {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 30px;
    height: 30px;
    border-radius: 9px;
    background: {t["CTA_BG"]};
    color: #FFFFFF;
    font-size: 0.92rem;
}}
.dialect-region-tag {{
    font-size: 0.92rem;
    color: {t["TEXT_MUTED"]};
    background: {t["CARD_BG"]};
    border: 1px solid {t["CARD_BORDER"]};
    padding: 3px 11px;
    border-radius: 999px;
    font-weight: 600;
}}
.confidence-chip {{
    font-size: 0.95rem;
    font-weight: 700;
    padding: 5px 14px;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    gap: 5px;
}}

.translation-body {{
    background: {"rgba(20, 184, 166, 0.08)" if t["is_dark"] else "rgba(15, 118, 110, 0.045)"};
    border: none;
    border-left: 3.5px solid {"#2DD4BF" if t["is_dark"] else "#0F766E"};
    border-radius: 0 14px 14px 0;
    padding: 1.05rem 1.25rem;
}}
.trans-header-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 6px;
}}
.trans-sub-label {{
    font-size: 0.86rem;
    font-weight: 700;
    letter-spacing: 0.02em;
    color: {"#5EEAD4" if t["is_dark"] else "#0F766E"};
    display: inline-flex;
    align-items: center;
    gap: 5px;
}}
.source-pill {{
    font-size: 0.85rem;
    font-weight: 700;
    color: {t["OUTPUT_ACCENT"]};
    background: {t["CARD_BG"]};
    border: 1px solid {t["META_BORDER"]};
    padding: 3px 12px;
    border-radius: 999px;
}}
.trans-main-text {{
    font-family: 'Hind Siliguri', 'Noto Sans Chakma', sans-serif;
    font-size: 2.0rem;
    font-weight: 800;
    color: {t["SPOTLIGHT_TEXT"]};
    line-height: 1.44;
    margin: 2px 0 0 0;
}}
.trans-en-text {{
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
    font-size: 1.22rem;
    color: {"#CBD5E1" if t["is_dark"] else "#334155"};
    font-weight: 500;
    font-style: normal;
    line-height: 1.48;
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid {"rgba(45,212,191,0.18)" if t["is_dark"] else "rgba(15,118,110,0.14)"};
}}
.translation-note {{
    font-size: 0.90rem;
    color: {t["TEXT_MUTED"]};
    margin-top: 8px;
}}

/* Explainability Cue Word Chips — Monochromatic Teal Importance Ramp (No Box Soup) */
.cue-wrap {{
    background: transparent;
    border: none;
    border-top: 1px solid {t["CARD_BORDER"]};
    border-radius: 0;
    padding: 13px 2px 0 2px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}}
.cue-label {{
    font-size: 0.88rem;
    font-weight: 700;
    color: {t["TEXT_MUTED"]};
    margin-right: 4px;
}}
.cue-chip {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.93rem;
    font-weight: 700;
    padding: 4px 9px 4px 12px;
    border-radius: 999px;
    border: 1px solid transparent;
    transition: transform 0.18s ease;
}}
.cue-chip:hover {{
    transform: translateY(-1px);
}}
.cue-chip-0 {{ background: #0F766E; border-color: #0F766E; color: #FFFFFF; }}
.cue-chip-1 {{ background: #CCFBF1; border-color: #99F6E4; color: #115E59; }}
.cue-chip-2 {{ background: #F0FDFA; border-color: #CCFBF1; color: #0F766E; }}
.cue-chip-3 {{ background: #F1F5F9; border-color: #E2E8F0; color: #334155; }}
.cue-score {{
    font-size: 0.79rem;
    font-weight: 700;
    background: rgba(255, 255, 255, 0.78);
    color: inherit;
    padding: 1px 7px;
    border-radius: 999px;
}}
.cue-chip-0 .cue-score {{
    background: rgba(255, 255, 255, 0.22);
    color: #FFFFFF;
}}
{"" if not t["is_dark"] else '''
.cue-chip-0 { background: #0D9488; border-color: #14B8A6; color: #FFFFFF; }
.cue-chip-1 { background: rgba(20,184,166,0.22); border-color: rgba(45,212,191,0.40); color: #99F6E4; }
.cue-chip-2 { background: rgba(20,184,166,0.12); border-color: rgba(45,212,191,0.24); color: #5EEAD4; }
.cue-chip-3 { background: rgba(148,163,184,0.14); border-color: rgba(148,163,184,0.26); color: #CBD5E1; }
.cue-score { background: rgba(15, 23, 42, 0.45); }
.cue-chip-0 .cue-score { background: rgba(255, 255, 255, 0.22); color: #FFFFFF; }
'''}

/* Top-3 Probability Mini Bars — Clean Divider Layout */
.prob-breakdown {{
    background: transparent;
    border: none;
    border-top: 1px solid {t["CARD_BORDER"]};
    border-radius: 0;
    padding: 13px 2px 2px 2px;
    display: flex;
    flex-direction: column;
    gap: 9px;
}}
.prob-title {{
    font-size: 0.88rem;
    font-weight: 700;
    color: {t["TEXT_MUTED"]};
    margin-bottom: 2px;
}}
.prob-row {{
    display: grid;
    grid-template-columns: 124px 1fr 60px;
    align-items: center;
    gap: 12px;
    font-size: 0.96rem;
    font-weight: 500;
    color: {t["TEXT_MUTED"]};
}}
.prob-row.prob-row-top {{
    font-weight: 700;
    color: {t["TEXT_MAIN"]};
}}
.prob-pct {{
    text-align: right;
    font-variant-numeric: tabular-nums;
    font-weight: 600;
}}
.prob-row-top .prob-pct {{
    color: {"#5EEAD4" if t["is_dark"] else "#0F766E"};
    font-weight: 800;
}}
.prob-track {{
    height: 8px;
    background: {"rgba(148,163,184,0.16)" if t["is_dark"] else "#EDF2F7"};
    border-radius: 999px;
    overflow: hidden;
}}
.prob-fill {{
    height: 100%;
    min-width: 6px;
    background: {"#64748B" if t["is_dark"] else "#94A3B8"};
    opacity: {"0.85" if t["is_dark"] else "0.70"};
    border-radius: 999px;
}}
.prob-row-top .prob-fill {{
    background: {"linear-gradient(90deg,#14B8A6 0%,#2DD4BF 100%)" if t["is_dark"] else "linear-gradient(90deg,#0D9488 0%,#0F766E 100%)"};
    opacity: 1;
}}

/* Unified Batch Output Shell */
.batch-shell {{
    background: {t["OUTPUT_CARD_BG"]};
    border: 1.5px solid {t["OUTPUT_BORDER"]};
    border-radius: 20px;
    box-shadow: {t["CARD_SHADOW"]};
    overflow: hidden;
    margin-bottom: 0.95rem;
}}
.batch-shell-header {{
    background: linear-gradient(135deg, rgba(13, 148, 136, 0.09) 0%, rgba(37, 99, 235, 0.06) 55%, rgba(124, 58, 237, 0.06) 100%);
    border-bottom: 1px solid {t["OUTPUT_BORDER"]};
    padding: 14px 18px;
    display: flex;
    flex-direction: column;
    gap: 9px;
}}
.batch-header-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
}}
.batch-shell-title {{
    font-size: 1.1rem;
    font-weight: 800;
    color: {t["TEXT_MAIN"]};
}}
.batch-shell-sub {{
    display: flex;
    flex-wrap: wrap;
    gap: 7px;
}}
.batch-dialect-tag {{
    font-size: 0.87rem;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 10px;
    border: 1.5px solid transparent;
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease;
}}
.batch-dialect-tag:hover {{
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.10);
}}
.batch-tag-0 {{ background: {"rgba(16,185,129,0.16)" if t["is_dark"] else "#ECFDF5"}; border-color: {"rgba(52,211,153,0.40)" if t["is_dark"] else "#6EE7B7"}; color: {"#6EE7B7" if t["is_dark"] else "#065F46"}; }}
.batch-tag-1 {{ background: {"rgba(59,130,246,0.16)" if t["is_dark"] else "#EFF6FF"}; border-color: {"rgba(96,165,250,0.40)" if t["is_dark"] else "#93C5FD"}; color: {"#93C5FD" if t["is_dark"] else "#1E40AF"}; }}
.batch-tag-2 {{ background: {"rgba(139,92,246,0.17)" if t["is_dark"] else "#F5F3FF"}; border-color: {"rgba(167,139,250,0.40)" if t["is_dark"] else "#C4B5FD"}; color: {"#C4B5FD" if t["is_dark"] else "#5B21B6"}; }}
.batch-tag-3 {{ background: {"rgba(245,158,11,0.16)" if t["is_dark"] else "#FFFBEB"}; border-color: {"rgba(251,191,36,0.40)" if t["is_dark"] else "#FCD34D"}; color: {"#FDE68A" if t["is_dark"] else "#92400E"}; }}
.batch-tag-4 {{ background: {"rgba(244,63,94,0.16)" if t["is_dark"] else "#FFF1F2"}; border-color: {"rgba(251,113,133,0.40)" if t["is_dark"] else "#FDA4AF"}; color: {"#FDA4AF" if t["is_dark"] else "#9F1239"}; }}

.batch-rows-wrap {{
    background: {t["SOFT_SURFACE"]};
    padding: 15px 16px;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 13px;
}}
@media (max-width: 860px) {{
    .batch-rows-wrap {{
        grid-template-columns: 1fr;
        gap: 11px;
    }}
}}
.batch-row {{
    background: {t["CARD_BG"]};
    border: 1.5px solid {t["CARD_BORDER"]};
    border-radius: 16px;
    padding: 14px 15px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    gap: 8px;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease;
}}
.batch-row:last-child:nth-child(odd) {{
    grid-column: 1 / -1;
}}
.batch-row:hover {{
    transform: translateY(-3px);
    box-shadow: 0 10px 24px rgba(15, 23, 42, 0.09);
}}
.batch-row-0 {{ border-color: {"rgba(52,211,153,0.34)" if t["is_dark"] else "#A7F3D0"}; }}
.batch-row-1 {{ border-color: {"rgba(96,165,250,0.34)" if t["is_dark"] else "#BFDBFE"}; }}
.batch-row-2 {{ border-color: {"rgba(167,139,250,0.34)" if t["is_dark"] else "#DDD6FE"}; }}
.batch-row-3 {{ border-color: {"rgba(251,191,36,0.34)" if t["is_dark"] else "#FDE68A"}; }}
.batch-row-4 {{ border-color: {"rgba(251,113,133,0.34)" if t["is_dark"] else "#FECDD3"}; }}
.batch-row-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 4px;
}}
.batch-row-left {{
    display: inline-flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
}}
.batch-num {{
    font-size: 0.84rem;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 8px;
    border: 1.5px solid transparent;
}}
.batch-num-0 {{ background: {"rgba(16,185,129,0.16)" if t["is_dark"] else "#ECFDF5"}; border-color: {"rgba(52,211,153,0.40)" if t["is_dark"] else "#6EE7B7"}; color: {"#6EE7B7" if t["is_dark"] else "#065F46"}; }}
.batch-num-1 {{ background: {"rgba(59,130,246,0.16)" if t["is_dark"] else "#EFF6FF"}; border-color: {"rgba(96,165,250,0.40)" if t["is_dark"] else "#93C5FD"}; color: {"#93C5FD" if t["is_dark"] else "#1E40AF"}; }}
.batch-num-2 {{ background: {"rgba(139,92,246,0.17)" if t["is_dark"] else "#F5F3FF"}; border-color: {"rgba(167,139,250,0.40)" if t["is_dark"] else "#C4B5FD"}; color: {"#C4B5FD" if t["is_dark"] else "#5B21B6"}; }}
.batch-num-3 {{ background: {"rgba(245,158,11,0.16)" if t["is_dark"] else "#FFFBEB"}; border-color: {"rgba(251,191,36,0.40)" if t["is_dark"] else "#FCD34D"}; color: {"#FDE68A" if t["is_dark"] else "#92400E"}; }}
.batch-num-4 {{ background: {"rgba(244,63,94,0.16)" if t["is_dark"] else "#FFF1F2"}; border-color: {"rgba(251,113,133,0.40)" if t["is_dark"] else "#FDA4AF"}; color: {"#FDA4AF" if t["is_dark"] else "#9F1239"}; }}
.batch-dialect {{
    font-size: 1.12rem;
    font-weight: 800;
    color: {t["TEXT_MAIN"]};
}}
.batch-row-0 .batch-dialect {{ color: {"#6EE7B7" if t["is_dark"] else "#047857"}; }}
.batch-row-1 .batch-dialect {{ color: {"#93C5FD" if t["is_dark"] else "#1D4ED8"}; }}
.batch-row-2 .batch-dialect {{ color: {"#DDD6FE" if t["is_dark"] else "#6D28D9"}; }}
.batch-row-3 .batch-dialect {{ color: {"#FDE68A" if t["is_dark"] else "#B45309"}; }}
.batch-row-4 .batch-dialect {{ color: {"#FDA4AF" if t["is_dark"] else "#BE123C"}; }}
.batch-region {{
    font-size: 0.80rem;
    font-weight: 600;
    color: {t["TEXT_MUTED"]};
    background: {t["SOFT_SURFACE"]};
    border: 1px solid {t["CARD_BORDER"]};
    padding: 2px 8px;
    border-radius: 8px;
    white-space: nowrap;
}}
.batch-src {{
    font-family: 'Hind Siliguri', 'Noto Sans Chakma', sans-serif;
    font-size: 1.14rem;
    font-weight: 600;
    color: {t["TEXT_MAIN"]};
    line-height: 1.50;
    margin-bottom: 4px;
}}
.batch-tgt-box {{
    background: {t["SPOTLIGHT_BG"]};
    border: 1px solid {t["SPOTLIGHT_BORDER"]};
    border-radius: 12px;
    padding: 10px 14px;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
.rag-ref-box {{
    background: transparent;
    border: none;
    border-top: 1px solid {t["CARD_BORDER"]};
    border-radius: 0;
    padding: 12px 2px 0 2px;
    display: flex;
    flex-direction: column;
    gap: 7px;
}}
.rag-ref-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
}}
.rag-ref-title {{
    font-size: 0.86rem;
    font-weight: 700;
    color: {"#5EEAD4" if t["is_dark"] else "#0F766E"};
}}
.rag-ref-item {{
    font-size: 0.94rem;
    line-height: 1.48;
    color: {t["TEXT_MAIN"]};
    padding: 7px 11px;
    border-radius: 0 10px 10px 0;
    background: {"rgba(148,163,184,0.08)" if t["is_dark"] else "#F8FAFC"};
    border: none;
    border-left: 2.5px solid {"#5EEAD4" if t["is_dark"] else "#99F6E4"};
}}
.rag-ref-src {{
    color: {t["TEXT_MUTED"]};
    font-weight: 600;
}}
.rag-ref-tgt {{
    color: {t["SPOTLIGHT_TEXT"]};
    font-weight: 700;
}}
.batch-detected-clean {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.94rem;
    font-weight: 700;
    color: {"#6EE7B7" if t["is_dark"] else "#065F46"};
    background: {"rgba(16,185,129,0.14)" if t["is_dark"] else "#ECFDF5"};
    border: 1px solid {"rgba(52,211,153,0.38)" if t["is_dark"] else "#6EE7B7"};
    padding: 7px 12px;
    border-radius: 10px;
}}
.batch-tgt-label {{
    font-size: 0.86rem;
    font-weight: 800;
    color: {t["OUTPUT_ACCENT"]};
    margin-bottom: 3px;
}}
.batch-tgt {{
    font-family: 'Hind Siliguri', 'Noto Sans Chakma', sans-serif;
    font-size: 1.36rem;
    font-weight: 800;
    color: {t["SPOTLIGHT_TEXT"]};
    line-height: 1.46;
}}
.batch-en {{
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
    font-size: 1.14rem;
    color: {"#E2E8F0" if t["is_dark"] else "#1E293B"};
    font-weight: 600;
    font-style: normal;
    margin-top: 6px;
    line-height: 1.48;
}}
.batch-no-trans {{
    display: inline-block;
    font-size: 0.90rem;
    font-weight: 600;
    color: {"#FDE68A" if t["is_dark"] else "#92400E"};
    background: {"rgba(245,158,11,0.14)" if t["is_dark"] else "#FFFBEB"};
    border: 1px solid {"rgba(251,191,36,0.34)" if t["is_dark"] else "#FDE68A"};
    padding: 4px 11px;
    border-radius: 999px;
}}

/* Empty State Card */
.empty-state-card {{
    background: {t["OUTPUT_CARD_BG"]};
    border: 1px dashed {t["OUTPUT_BORDER"]};
    border-radius: 16px;
    padding: 4.5rem 2rem;
    text-align: center;
    color: {t["TEXT_MUTED"]};
    min-height: 308px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: {t["CARD_SHADOW"]};
}}
.empty-state-title {{
    font-size: 1.28rem;
    font-weight: 700;
    color: {t["TEXT_MAIN"]};
}}
.empty-state-desc {{
    font-size: 1.04rem;
    margin-top: 6px;
    color: {t["TEXT_MUTED"]};
}}

/* Footer */
.footer-bar {{
    text-align: center;
    font-size: 0.98rem;
    font-weight: 500;
    color: {t["TEXT_FAINT"]};
    padding: 1.4rem 0 1rem 0;
    margin-top: 1.8rem;
    border-top: 1px solid {t["CARD_BORDER"]};
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
}}

/* ============================================================================
   JEWEL-TONED COLORFUL STUDIO BUTTONS (Dialects, Actions & Theme Toggle)
   ============================================================================ */
{_studio_jewel_css(t)}

#MainMenu, footer, header {{visibility: hidden; height: 0;}}
.stDeployButton {{display: none !important;}}
div[data-testid="stDecoration"] {{display: none !important;}}
div[data-testid="stStatusWidget"] {{display: none !important;}}
</style>
"""


def render_kpi_strip(items: list[dict]) -> None:
    """Render a 4-column editorial KPI card strip."""
    cards_html = []
    for item in items:
        is_acc = bool(item.get("accent"))
        card_cls = "kpi-card kpi-card-accent" if is_acc else "kpi-card"
        val_cls = "kpi-value kpi-accent" if is_acc else "kpi-value"
        cards_html.append(
            f'<div class="{card_cls}">'
            f'<div class="kpi-label">{html.escape(str(item["label"]))}</div>'
            f'<div class="{val_cls}">{html.escape(str(item["value"]))}</div>'
            f'<div class="kpi-sub">{html.escape(str(item.get("sub", "")))}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="kpi-grid">{"".join(cards_html)}</div>', unsafe_allow_html=True)


def split_badge_html(left: str, right: str, tone: str = "emerald", compact: bool = False) -> str:
    """Return HTML for a Two-Tone Split Badge across Light/Dark themes."""
    valid_tone = tone if tone in ("emerald", "blue", "indigo", "violet", "amber", "rose") else "emerald"
    sz = " split-badge-sm" if compact else ""
    return (
        f'<span class="split-badge split-badge-{valid_tone}{sz}">'
        f'<span class="split-badge-left">{html.escape(str(left))}</span>'
        f'<span class="split-badge-right">{html.escape(str(right))}</span>'
        f'</span>'
    )


def render_insight_card(title: str, body: str) -> None:
    """Render a concise editorial insight card."""
    st.markdown(
        f'<div class="insight-card">'
        f'<div class="insight-title">{html.escape(title)}</div>'
        f'<div class="insight-body">{body}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _build_figure_zoom_html(image_path: str, is_dark: bool) -> str:
    """Build a crisp interactive 300-DPI pan-and-zoom HTML viewer for publication figures."""
    with open(image_path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("ascii")
    bg = "#0F172A" if is_dark else "#F1F5F9"
    bar_bg = "#182132" if is_dark else "#FFFFFF"
    bd = "#334155" if is_dark else "#CBD5E1"
    tx = "#F8FAFC" if is_dark else "#0F172A"
    btn_bg = "#233046" if is_dark else "#F8FAFC"
    acc_bg = "#0D9488"
    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; user-select: none; }}
  html, body {{
    margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
    background: {bg}; font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
  }}
  .wrap {{ display: flex; flex-direction: column; width: 100%; height: 100%; }}
  .bar {{
    display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px;
    padding: 8px 12px; background: {bar_bg}; border: 1px solid {bd}; border-radius: 12px; margin-bottom: 8px;
  }}
  .grp {{ display: inline-flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
  button {{
    border: 1px solid {bd}; background: {btn_bg}; color: {tx}; font-weight: 700;
    font-size: 13px; padding: 5px 12px; border-radius: 999px; cursor: pointer; transition: 0.15s;
  }}
  button:hover {{ filter: brightness(1.06); border-color: {acc_bg}; }}
  button.active {{ background: {acc_bg}; color: #FFFFFF; border-color: {acc_bg}; }}
  .pct {{ font-weight: 800; font-size: 13px; color: {tx}; min-width: 52px; text-align: center; }}
  .stage {{
    position: relative; flex: 1; background: #FFFFFF; border: 1.5px solid {bd}; border-radius: 14px;
    overflow: hidden; cursor: grab; display: flex; align-items: center; justify-content: center;
  }}
  .stage.dragging {{ cursor: grabbing; }}
  #pic {{
    transform-origin: center center;
    image-rendering: high-quality;
    will-change: transform;
    max-width: none; max-height: none;
    pointer-events: none;
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="bar">
    <div class="grp">
      <button id="b_fit" class="active" onclick="setFit()">ফিট</button>
      <button id="b_150" onclick="setMult(1.5)">১৫০%</button>
      <button id="b_200" onclick="setMult(2.0)">২০০%</button>
      <button id="b_300" onclick="setMult(3.0)">৩০০%</button>
      <button id="b_native" onclick="setNative()">১:১ আসল (HD)</button>
    </div>
    <div class="grp">
      <button onclick="zoomBy(0.8)">－</button>
      <span id="pct" class="pct">Fit</span>
      <button onclick="zoomBy(1.25)">＋</button>
    </div>
  </div>
  <div id="stage" class="stage">
    <img id="pic" src="data:image/png;base64,{b64}" alt="HD Figure" />
  </div>
</div>
<script>
  const stage = document.getElementById('stage');
  const pic = document.getElementById('pic');
  const pct = document.getElementById('pct');
  const btns = {{
    fit: document.getElementById('b_fit'),
    m15: document.getElementById('b_150'),
    m20: document.getElementById('b_200'),
    m30: document.getElementById('b_300'),
    nat: document.getElementById('b_native'),
  }};
  let scale = 1, fitScale = 1, tx = 0, ty = 0, dragging = false, sx = 0, sy = 0;

  function maxScale() {{
    return Math.max(fitScale * 5.0, 2.2);
  }}
  function markActive(key) {{
    Object.values(btns).forEach(b => b && b.classList.remove('active'));
    if (key && btns[key]) btns[key].classList.add('active');
  }}
  function apply(activeKey = null) {{
    pic.style.transform = `translate(${{tx}}px, ${{ty}}px) scale(${{scale}})`;
    pct.textContent = Math.round((scale / fitScale) * 100) + '%';
    if (activeKey !== null) markActive(activeKey);
  }}
  function setFit() {{
    const sw = Math.max(240, stage.clientWidth - 24), sh = Math.max(200, stage.clientHeight - 24);
    const nw = pic.naturalWidth || 1600, nh = pic.naturalHeight || 900;
    fitScale = Math.min(sw / nw, sh / nh, 1);
    scale = fitScale; tx = 0; ty = 0; apply('fit');
  }}
  function setMult(mult) {{
    scale = Math.max(fitScale * 0.6, Math.min(fitScale * mult, maxScale()));
    tx = 0; ty = 0;
    apply(mult === 1.5 ? 'm15' : mult === 2.0 ? 'm20' : mult === 3.0 ? 'm30' : '');
  }}
  function setNative() {{
    scale = Math.min(1.0, maxScale());
    tx = 0; ty = 0; apply('nat');
  }}
  function zoomBy(factor) {{
    scale = Math.max(fitScale * 0.6, Math.min(scale * factor, maxScale()));
    apply('');
  }}
  stage.addEventListener('wheel', (e) => {{
    e.preventDefault();
    zoomBy(e.deltaY < 0 ? 1.15 : 0.87);
  }}, {{ passive: false }});
  stage.addEventListener('dblclick', () => {{
    if (Math.abs(scale - fitScale) < 0.04) setMult(2.0);
    else setFit();
  }});
  stage.addEventListener('pointerdown', (e) => {{
    dragging = true; sx = e.clientX - tx; sy = e.clientY - ty;
    stage.classList.add('dragging'); stage.setPointerCapture(e.pointerId);
  }});
  stage.addEventListener('pointermove', (e) => {{
    if (!dragging) return; tx = e.clientX - sx; ty = e.clientY - sy; apply();
  }});
  const stopDrag = () => {{ dragging = false; stage.classList.remove('dragging'); }};
  stage.addEventListener('pointerup', stopDrag);
  stage.addEventListener('pointercancel', stopDrag);
  pic.onload = setFit;
  if (pic.complete && pic.naturalWidth) setFit();
  window.addEventListener('resize', () => {{ if (Math.abs(scale - fitScale) < 0.04) setFit(); }});
</script>
</body>
</html>"""


def _fig_badge_html(badge: str) -> str:
    """Format a figure badge like 'FIG 01' as a Two-Tone Split Badge."""
    parts = badge.split(None, 1)
    if len(parts) == 2:
        return split_badge_html(parts[0], parts[1], tone="indigo", compact=True)
    return f'<span class="fig-badge">{html.escape(badge)}</span>'


@st.dialog("🔍 স্পষ্ট HD জুম ভিউ", width="large")
def _open_figure_zoom_dialog(image_path: str, badge: str, title: str, is_dark: bool) -> None:
    """Open an interactive pan-and-zoom 300-DPI modal viewer for a research figure."""
    st.markdown(
        f'<div class="hd-zoom-host">'
        f'<div class="hd-zoom-meta">{_fig_badge_html(badge)}'
        f'<span class="fig-title">{html.escape(title)}</span></div>'
        f'<span class="hd-zoom-tip">🖱️ মাউস হুইল দিয়ে জুম · ড্র্যাগ করে সরান · ডাবল-ক্লিক রিসেট</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    if os.path.exists(image_path):
        st.iframe(_build_figure_zoom_html(image_path, is_dark), width="stretch", height=510)
    else:
        st.info(f"Figure file not found: {image_path}")
    if st.button("✕ জুম বন্ধ করে ফিরে যান", key="dlg_close_fig_zoom", width="stretch"):
        st.rerun()


def render_figure_card(
    image_path: str,
    badge: str,
    title: str,
    tag: str,
    caption: str,
    t: dict,
) -> None:
    """Render a publication-grade figure inside a unified theme-aware card container."""
    safe_suffix = badge.lower().replace(" ", "_")
    safe_key = f"ed_card_fig_{safe_suffix}"
    fig_tag_html = split_badge_html("তথ্য", tag, tone="emerald", compact=True)
    with st.container(key=safe_key):
        st.markdown(
            f'<div class="fig-header">'
            f'<div class="fig-title-wrap">'
            f'{_fig_badge_html(badge)}'
            f'<span class="fig-title">{html.escape(title)}</span>'
            f'</div>'
            f'{fig_tag_html}'
            f'</div>',
            unsafe_allow_html=True,
        )
        fig_exists = os.path.exists(image_path)
        if fig_exists:
            st.image(image_path, width="stretch")
        else:
            st.info(f"Figure file not found: {image_path}")
        if fig_exists or caption:
            c_cap, c_btn = st.columns([3.8, 1.2], gap="small", vertical_alignment="center")
            with c_cap:
                if caption:
                    st.markdown(
                        f'<div class="fig-caption">{html.escape(caption)}</div>',
                        unsafe_allow_html=True,
                    )
            with c_btn:
                if fig_exists and st.button(
                    "🔍 HD জুম",
                    key=f"btn_fig_zoom_{safe_suffix}",
                    width="stretch",
                ):
                    _open_figure_zoom_dialog(image_path, badge, title, bool(t.get("is_dark")))


def apply_altair_theme(chart, t: dict):
    """Apply consistent Light/Dark Editorial typography and crisp SVG rendering without clipping axis labels."""
    return (
        chart.properties(
            autosize={"type": "fit", "contains": "padding"},
            usermeta={"embedOptions": {"renderer": "svg"}},
        )
        .configure(background="transparent")
        .configure_view(strokeWidth=0, fill="transparent")
        .configure_axis(
            labelColor=t["TEXT_MUTED"],
            titleColor=t["TEXT_MAIN"],
            gridColor=t["CHART_GRID"],
            domainColor=t["CARD_BORDER"],
            tickColor=t["CARD_BORDER"],
            labelFont="Plus Jakarta Sans, Hind Siliguri, sans-serif",
            titleFont="Plus Jakarta Sans, Hind Siliguri, sans-serif",
            labelFontSize=12.5,
            titleFontSize=13,
            labelLimit=240,
        )
        .configure_legend(
            labelColor=t["TEXT_MAIN"],
            titleColor=t["TEXT_MAIN"],
            labelFont="Plus Jakarta Sans, Hind Siliguri, sans-serif",
            titleFont="Plus Jakarta Sans, Hind Siliguri, sans-serif",
            labelFontSize=12,
        )
        .configure_title(
            color=t["TEXT_MAIN"],
            font="Plus Jakarta Sans, Hind Siliguri, sans-serif",
            fontSize=15,
            anchor="start",
        )
    )
