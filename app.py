import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import html
import json
import streamlit.components.v1 as components

# --- Page Configuration ---
st.set_page_config(
    page_title="BanglaDialect — আঞ্চলিক ভাষা স্টুডিও",
    page_icon="BD",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Theme State ---
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "light"

is_dark = st.session_state.theme_mode == "dark"

# --- Editorial Studio Design Tokens (High-Contrast Day & Dark Modes) ---
if is_dark:
    APP_BG = "#0B0F17"
    CARD_BG = "#141A24"
    CARD_BORDER = "#2B3648"
    CARD_SHADOW = "0 4px 24px rgba(0, 0, 0, 0.45)"

    SOFT_SURFACE = "#1B2332"
    SOFT_BORDER = "#2B3648"

    TEXT_MAIN = "#F8FAFC"
    TEXT_MUTED = "#CBD5E1"
    TEXT_FAINT = "#94A3B8"

    TEXTAREA_BG = "#111620"
    TEXTAREA_BORDER = "#334155"
    TEXTAREA_COLOR = "#F8FAFC"
    PLACEHOLDER_COLOR = "#94A3B8"

    CHIP_BG = "#1A2230"
    CHIP_BORDER = "#3B4960"
    CHIP_TEXT = "#F8FAFC"
    CHIP_HOVER_BG = "#242F42"
    CHIP_HOVER_BORDER = "#64748B"

    CTA_BG = "#0D9488"
    CTA_TEXT = "#FFFFFF"
    CTA_SHADOW = "0 2px 12px rgba(13, 148, 136, 0.35)"

    META_BG = "#1B2332"
    META_BORDER = "#2B3648"

    OUTPUT_CARD_BG = "#141A24"
    OUTPUT_BORDER = "#2B3648"
    OUTPUT_ACCENT = "#2DD4BF"
    OUTPUT_HERO_TEXT = "#FFFFFF"
    OUTPUT_TAG = "#2DD4BF"

    COMP_BG = "#111620"
    COMP_BORDER = "#2B3648"

    MENU_BG = "#1A2230"
    MENU_HOVER_BG = "#242F42"
    MENU_TEXT = "#F8FAFC"

    CONF_HIGH_BG, CONF_HIGH_BD, CONF_HIGH_TX = "rgba(16, 185, 129, 0.16)", "rgba(16, 185, 129, 0.35)", "#34D399"
    CONF_MID_BG, CONF_MID_BD, CONF_MID_TX = "rgba(245, 158, 11, 0.16)", "rgba(245, 158, 11, 0.35)", "#FBBF24"
    CONF_LOW_BG, CONF_LOW_BD, CONF_LOW_TX = "rgba(148, 163, 184, 0.15)", "rgba(148, 163, 184, 0.30)", "#CBD5E1"

    THEME_LABEL = "☀ লাইট মোড"
else:
    APP_BG = "#F4F6F9"
    CARD_BG = "#FFFFFF"
    CARD_BORDER = "#CBD5E1"
    CARD_SHADOW = "0 1px 3px rgba(15, 23, 42, 0.05), 0 6px 18px rgba(15, 23, 42, 0.04)"

    SOFT_SURFACE = "#F8FAFC"
    SOFT_BORDER = "#CBD5E1"

    TEXT_MAIN = "#0F172A"
    TEXT_MUTED = "#334155"
    TEXT_FAINT = "#475569"

    TEXTAREA_BG = "#FFFFFF"
    TEXTAREA_BORDER = "#CBD5E1"
    TEXTAREA_COLOR = "#0F172A"
    PLACEHOLDER_COLOR = "#64748B"

    CHIP_BG = "#FFFFFF"
    CHIP_BORDER = "#CBD5E1"
    CHIP_TEXT = "#0F172A"
    CHIP_HOVER_BG = "#F1F5F9"
    CHIP_HOVER_BORDER = "#64748B"

    CTA_BG = "#0F172A"
    CTA_TEXT = "#FFFFFF"
    CTA_SHADOW = "0 2px 8px rgba(15, 23, 42, 0.16)"

    META_BG = "#FFFFFF"
    META_BORDER = "#CBD5E1"

    OUTPUT_CARD_BG = "#FFFFFF"
    OUTPUT_BORDER = "#CBD5E1"
    OUTPUT_ACCENT = "#0F766E"
    OUTPUT_HERO_TEXT = "#0F172A"
    OUTPUT_TAG = "#0F766E"

    COMP_BG = "#F8FAFC"
    COMP_BORDER = "#CBD5E1"

    MENU_BG = "#FFFFFF"
    MENU_HOVER_BG = "#F1F5F9"
    MENU_TEXT = "#0F172A"

    CONF_HIGH_BG, CONF_HIGH_BD, CONF_HIGH_TX = "#DCFCE7", "#86EFAC", "#166534"
    CONF_MID_BG, CONF_MID_BD, CONF_MID_TX = "#FEF3C7", "#FCD34D", "#92400E"
    CONF_LOW_BG, CONF_LOW_BD, CONF_LOW_TX = "#F1F5F9", "#CBD5E1", "#334155"

    THEME_LABEL = "☾ ডার্ক মোড"

# --- Editorial CSS: Streamlit 1.67 Native Selectors for Crystal Clear Day & Dark Modes ---
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

html, body, [class*="css"], .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], .main {{
    font-family: 'Hind Siliguri', 'Plus Jakarta Sans', sans-serif !important;
    background-color: {APP_BG} !important;
    color: {TEXT_MAIN} !important;
    -webkit-font-smoothing: antialiased;
}}

.block-container {{
    padding-top: 1.6rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1220px !important;
}}

/* Brand Masthead */
.brand-wrap {{
    padding-bottom: 0.9rem;
    border-bottom: 1px solid {CARD_BORDER};
    margin-bottom: 1.25rem;
}}
.brand-identity {{
    display: inline-flex;
    align-items: center;
    gap: 12px;
}}
.bd-pill {{
    background: {CTA_BG};
    color: {CTA_TEXT};
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.85rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    padding: 5px 11px;
    border-radius: 8px;
}}
.brand-headline {{
    font-size: 2.05rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: {TEXT_MAIN};
    line-height: 1.2;
}}
.brand-subtext {{
    font-size: 1.02rem;
    color: {TEXT_MUTED};
    margin-top: 4px;
    line-height: 1.5;
}}

/* Section Bar */
.section-meta-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 0.65rem;
}}
.section-meta-label {{
    font-size: 0.96rem;
    font-weight: 700;
    color: {TEXT_MAIN};
}}
.active-dialect-pill {{
    display: inline-flex;
    align-items: center;
    font-size: 0.88rem;
    font-weight: 600;
    color: {TEXT_MAIN};
    background: {META_BG};
    border: 1px solid {META_BORDER};
    padding: 3px 12px;
    border-radius: 999px;
}}

/* Secondary Buttons & Popover Trigger (Descendant combinator matches buttons WITH help= tooltips!) */
.stButton button,
div[data-testid="stPopover"] button,
button[data-testid="stPopoverButton"] {{
    background: {CHIP_BG} !important;
    border: 1px solid {CHIP_BORDER} !important;
    border-radius: 10px !important;
    padding: 7px 14px !important;
    min-height: 42px !important;
    box-shadow: none !important;
    transition: all 0.16s ease !important;
    overflow: hidden !important;
}}
.stButton button,
.stButton button div,
.stButton button p,
.stButton button span,
div[data-testid="stPopover"] button,
div[data-testid="stPopover"] button div,
div[data-testid="stPopover"] button p,
div[data-testid="stPopover"] button span,
button[data-testid="stPopoverButton"],
button[data-testid="stPopoverButton"] * {{
    color: {CHIP_TEXT} !important;
    font-size: 0.94rem !important;
    font-weight: 600 !important;
    line-height: 1.25 !important;
    white-space: normal !important;
    text-align: center !important;
    overflow: hidden !important;
}}
.stButton button svg,
div[data-testid="stPopover"] button svg,
button[data-testid="stPopoverButton"] svg {{
    color: {CHIP_TEXT} !important;
    fill: currentColor !important;
}}
.stButton button:hover,
div[data-testid="stPopover"] button:hover,
button[data-testid="stPopoverButton"]:hover {{
    background-color: {CHIP_HOVER_BG} !important;
    border-color: {CHIP_HOVER_BORDER} !important;
}}

/* Primary Button */
.stButton button[kind="primary"],
.stButton button[data-testid="stBaseButton-primary"] {{
    background: {CTA_BG} !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    padding: 8px 16px !important;
    min-height: 42px !important;
    box-shadow: {CTA_SHADOW} !important;
}}
.stButton button[kind="primary"],
.stButton button[kind="primary"] div,
.stButton button[kind="primary"] p,
.stButton button[kind="primary"] span,
.stButton button[data-testid="stBaseButton-primary"],
.stButton button[data-testid="stBaseButton-primary"] div,
.stButton button[data-testid="stBaseButton-primary"] p,
.stButton button[data-testid="stBaseButton-primary"] span {{
    color: {CTA_TEXT} !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
}}
.stButton button[kind="primary"]:hover,
.stButton button[data-testid="stBaseButton-primary"]:hover {{
    opacity: 0.92 !important;
}}

/* Selectbox (Streamlit 1.67 React Aria DOM) */
div[data-testid="stSelectbox"] div:has(> input) {{
    background-color: {CHIP_BG} !important;
    border: 1px solid {CHIP_BORDER} !important;
    border-radius: 10px !important;
    min-height: 42px !important;
    padding: 0 12px !important;
    box-shadow: none !important;
}}
div[data-testid="stSelectbox"] input {{
    color: {CHIP_TEXT} !important;
    background: transparent !important;
    font-size: 0.94rem !important;
    font-weight: 600 !important;
    font-family: 'Hind Siliguri', sans-serif !important;
}}
div[data-testid="stSelectbox"] input::placeholder {{
    color: {TEXT_MUTED} !important;
    opacity: 1 !important;
}}
div[data-testid="stSelectbox"] button {{
    background: transparent !important;
    border: none !important;
    min-height: auto !important;
    padding: 2px !important;
    color: {CHIP_TEXT} !important;
}}
div[data-testid="stSelectbox"] svg {{
    color: {CHIP_TEXT} !important;
    fill: currentColor !important;
}}

/* Dropdown Virtual Menu & Popover Floating Portals */
div[data-testid="stSelectboxVirtualDropdown"],
div[data-testid="stSelectboxVirtualDropdown"] > div,
div[data-testid="stPopoverBody"],
div[data-baseweb="popover"],
ul[data-baseweb="menu"] {{
    background-color: {MENU_BG} !important;
    border: 1px solid {CARD_BORDER} !important;
    border-radius: 12px !important;
    color: {MENU_TEXT} !important;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="option"],
div[data-testid="stSelectboxVirtualDropdown"] li,
ul[data-baseweb="menu"] li {{
    background-color: {MENU_BG} !important;
    color: {MENU_TEXT} !important;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="option"] *,
div[data-testid="stSelectboxVirtualDropdown"] li *,
ul[data-baseweb="menu"] li * {{
    color: {MENU_TEXT} !important;
}}
div[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover,
div[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused="true"],
div[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-item-hl="true"],
div[data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"],
ul[data-baseweb="menu"] li:hover,
ul[data-baseweb="menu"] li[aria-selected="true"] {{
    background-color: {MENU_HOVER_BG} !important;
    color: {TEXT_MAIN} !important;
}}

/* Popover Inner Controls, Checkboxes, Captions, Toasts */
div[data-testid="stPopoverBody"] p,
div[data-testid="stPopoverBody"] span,
div[data-testid="stPopoverBody"] label,
.stCheckbox label,
.stCheckbox label p,
[data-testid="stCaptionContainer"] p {{
    color: {TEXT_MAIN} !important;
}}
div[data-testid="stToast"] {{
    background-color: {CARD_BG} !important;
    color: {TEXT_MAIN} !important;
    border: 1px solid {CARD_BORDER} !important;
}}

/* TextArea (Streamlit 1.67 stTextAreaRootElement + Clean Single Border) */
div[data-testid="stTextAreaRootElement"] {{
    background-color: {TEXTAREA_BG} !important;
    border: 1px solid {TEXTAREA_BORDER} !important;
    border-radius: 14px !important;
    box-shadow: {CARD_SHADOW} !important;
    padding: 4px !important;
    transition: border-color 0.16s ease, box-shadow 0.16s ease !important;
}}
div[data-testid="stTextAreaRootElement"] textarea,
.stTextArea textarea {{
    background-color: transparent !important;
    border: none !important;
    color: {TEXTAREA_COLOR} !important;
    caret-color: {TEXTAREA_COLOR} !important;
    font-size: 1.24rem !important;
    line-height: 1.75 !important;
    min-height: 230px !important;
    padding: 12px 14px !important;
    box-shadow: none !important;
}}
div[data-testid="stTextAreaRootElement"] textarea::placeholder,
.stTextArea textarea::placeholder {{
    color: {PLACEHOLDER_COLOR} !important;
    opacity: 1 !important;
}}
div[data-testid="stTextAreaRootElement"]:focus-within {{
    border-color: {OUTPUT_ACCENT} !important;
    box-shadow: 0 0 0 3px rgba(15, 118, 110, 0.14) !important;
}}
div[data-testid="stTextArea"] [data-testid="InputInstructions"] {{
    color: {TEXT_MUTED} !important;
}}

/* Pane Header */
.pane-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    padding: 0 2px;
}}
.pane-title {{
    font-size: 1.04rem;
    font-weight: 700;
    color: {TEXT_MAIN};
}}
.pane-meta {{
    font-size: 0.86rem;
    font-weight: 500;
    color: {TEXT_MUTED};
}}

/* Single Sentence Editorial Output Card */
.master-output-card {{
    background: {OUTPUT_CARD_BG};
    border: 1px solid {OUTPUT_BORDER};
    border-radius: 14px;
    padding: 1.35rem 1.5rem;
    margin-bottom: 0.85rem;
    box-shadow: {CARD_SHADOW};
    display: flex;
    flex-direction: column;
    gap: 1rem;
}}
.output-meta-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    padding-bottom: 0.8rem;
    border-bottom: 1px solid {OUTPUT_BORDER};
}}
.dialect-title-large {{
    color: {TEXT_MAIN};
    font-size: 1.18rem;
    font-weight: 700;
    display: inline-flex;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 8px;
}}
.dialect-region-tag {{
    font-size: 0.92rem;
    color: {TEXT_MUTED};
    font-weight: 500;
}}
.confidence-chip {{
    font-size: 0.86rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
}}

.translation-body {{
    padding: 0.1rem 0;
}}
.trans-sub-label {{
    font-size: 0.82rem;
    font-weight: 600;
    color: {TEXT_MUTED};
    letter-spacing: 0.03em;
    margin-bottom: 4px;
}}
.trans-main-text {{
    font-size: 1.72rem;
    font-weight: 600;
    color: {OUTPUT_HERO_TEXT};
    line-height: 1.52;
    margin: 2px 0 6px 0;
}}
.trans-en-text {{
    font-size: 0.98rem;
    color: {TEXT_MUTED};
    font-weight: 400;
    font-style: italic;
    line-height: 1.45;
}}
.translation-note {{
    font-size: 0.9rem;
    color: {TEXT_MUTED};
    margin-top: 6px;
}}

/* Top-3 Probability Mini Bars */
.prob-breakdown {{
    background: {COMP_BG};
    border: 1px solid {COMP_BORDER};
    border-radius: 10px;
    padding: 10px 14px;
    display: flex;
    flex-direction: column;
    gap: 6px;
}}
.prob-title {{
    font-size: 0.82rem;
    font-weight: 600;
    color: {TEXT_MUTED};
    margin-bottom: 2px;
}}
.prob-row {{
    display: grid;
    grid-template-columns: 112px 1fr 52px;
    align-items: center;
    gap: 10px;
    font-size: 0.88rem;
    font-weight: 600;
    color: {TEXT_MAIN};
}}
.prob-track {{
    height: 5px;
    background: {CARD_BORDER};
    border-radius: 999px;
    overflow: hidden;
}}
.prob-fill {{
    height: 100%;
    background: {OUTPUT_ACCENT};
    border-radius: 999px;
}}

/* Unified Batch Output Shell (Clean Hairline Rows, Zero Heavy Stacked Boxes) */
.batch-shell {{
    background: {OUTPUT_CARD_BG};
    border: 1px solid {OUTPUT_BORDER};
    border-radius: 14px;
    box-shadow: {CARD_SHADOW};
    overflow: hidden;
    margin-bottom: 0.85rem;
}}
.batch-shell-header {{
    background: {SOFT_SURFACE};
    border-bottom: 1px solid {OUTPUT_BORDER};
    padding: 11px 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
}}
.batch-shell-title {{
    font-size: 0.94rem;
    font-weight: 700;
    color: {TEXT_MAIN};
}}
.batch-shell-sub {{
    font-size: 0.86rem;
    font-weight: 500;
    color: {TEXT_MUTED};
}}
.batch-row {{
    padding: 13px 16px;
    border-bottom: 1px solid {OUTPUT_BORDER};
}}
.batch-row:last-child {{
    border-bottom: none;
}}
.batch-row-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
}}
.batch-row-left {{
    display: inline-flex;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 8px;
}}
.batch-num {{
    font-size: 0.8rem;
    font-weight: 700;
    color: {TEXT_MUTED};
    background: {SOFT_SURFACE};
    border: 1px solid {SOFT_BORDER};
    padding: 1px 7px;
    border-radius: 6px;
}}
.batch-dialect {{
    font-size: 1.02rem;
    font-weight: 700;
    color: {TEXT_MAIN};
}}
.batch-region {{
    font-size: 0.86rem;
    color: {TEXT_MUTED};
}}
.batch-src {{
    font-size: 0.92rem;
    color: {TEXT_MUTED};
    line-height: 1.45;
    margin-bottom: 4px;
}}
.batch-tgt {{
    font-size: 1.1rem;
    font-weight: 600;
    color: {OUTPUT_HERO_TEXT};
    line-height: 1.45;
}}
.batch-no-trans {{
    font-size: 0.9rem;
    color: {TEXT_MUTED};
    font-style: italic;
}}

/* Empty State Card */
.empty-state-card {{
    background: {OUTPUT_CARD_BG};
    border: 1px dashed {OUTPUT_BORDER};
    border-radius: 14px;
    padding: 4.5rem 2rem;
    text-align: center;
    color: {TEXT_MUTED};
    min-height: 245px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
.empty-state-title {{
    font-size: 1.15rem;
    font-weight: 600;
    color: {TEXT_MAIN};
}}
.empty-state-desc {{
    font-size: 0.95rem;
    margin-top: 6px;
    color: {TEXT_MUTED};
}}

/* Footer */
.footer-bar {{
    text-align: center;
    font-size: 0.92rem;
    font-weight: 500;
    color: {TEXT_FAINT};
    padding: 1.6rem 0 1rem 0;
    margin-top: 2rem;
    border-top: 1px solid {CARD_BORDER};
    font-family: 'Plus Jakarta Sans', 'Hind Siliguri', sans-serif;
}}

#MainMenu, footer, header {{visibility: hidden; height: 0;}}
.stDeployButton {{display: none !important;}}
div[data-testid="stDecoration"] {{display: none !important;}}
div[data-testid="stStatusWidget"] {{display: none !important;}}
</style>
""", unsafe_allow_html=True)

# --- Load Model & Datasets ---
@st.cache_resource
def load_model():
    model_path = os.path.join("models", "baseline_dialect_model.joblib")
    if os.path.exists(model_path):
        return joblib.load(model_path)
    return None


def _load_table(parquet_name, csv_name):
    parquet_path = os.path.join("data", parquet_name)
    if os.path.exists(parquet_path):
        return pd.read_parquet(parquet_path)
    csv_path = os.path.join("data", csv_name)
    if os.path.exists(csv_path):
        return pd.read_csv(csv_path)
    return pd.DataFrame()


@st.cache_data
def load_parallel_data():
    return _load_table("master_parallel_corpus.parquet", "master_parallel_corpus.csv")


@st.cache_data
def load_classification_data():
    return _load_table("master_dialect_classification.parquet", "master_dialect_classification.csv")


model = load_model()
df_parallel = load_parallel_data()
df_cls = load_classification_data()

# --- Authentic Ground-Truth Multi-Sample Dialect Catalog (All 13 Dialects, 4+ verified test sentences each) ---
DIALECT_CATALOG = {
    "চাটগাঁইয়া": {
        "code": "Chittagonian",
        "region": "চট্টগ্রাম ও পার্বত্য অঞ্চল",
        "samples": [
            {
                "dialect_text": "অ্যাঁই ভাত ন হাইয়্যুম অ্যাঁর মনত জ্বালা",
                "standard_text": "আমি ভাত খাবো না রাগ করছি আমার মনে জ্বালা",
                "english": "I will not eat rice, I am angry and heartbroken.",
            },
            {
                "dialect_text": "এতে আঁরে অফমান গইরগে",
                "standard_text": "সে আমাকে অপমান করে",
                "english": "He insults me.",
            },
            {
                "dialect_text": "তোত্তুন ফরালেহা গরা ফরিবো",
                "standard_text": "তোর পড়ালেখা করতে হবে",
                "english": "You have to study.",
            },
            {
                "dialect_text": "আঁর বিদ্যালয়ে বউত বন্দু আচে",
                "standard_text": "আমার বিদ্যালয়ে অনেক বন্ধু আছে",
                "english": "I have many friends at school.",
            },
        ],
    },
    "নোয়াখাইল্লা": {
        "code": "Noakhailla",
        "region": "নোয়াখালী ও উপকূলীয় অঞ্চল",
        "samples": [
            {
                "dialect_text": "আরে এক গেলাস হানি দে",
                "standard_text": "আমাকে এক গ্লাস পানি দাও",
                "english": "Give me a glass of water.",
            },
            {
                "dialect_text": "আইজ্জা আর মন ভালা নাই",
                "standard_text": "আজকে আমার মন ভালো নেই",
                "english": "I'm not feeling well today.",
            },
            {
                "dialect_text": "হেয় শীলোট তুন আর লগে দেয়া কইত্তে আইছিল",
                "standard_text": "সে সিলেট থেকে আমার সাথে দেখা করতে এসেছিল",
                "english": "He came from Sylhet to meet me.",
            },
            {
                "dialect_text": "আন্নের হরালেয়া করন দরকার",
                "standard_text": "আপনার পড়ালেখা করা উচিত",
                "english": "You should study.",
            },
        ],
    },
    "সিলেটি": {
        "code": "Sylheti",
        "region": "সিলেট বিভাগ",
        "samples": [
            {
                "dialect_text": "আইজ যাইমু না, কালকে আইমু",
                "standard_text": "আজ যাব না, কাল আসব",
                "english": "I will not go today, I will come tomorrow.",
            },
            {
                "dialect_text": "আফনার পড়ালেখা খরা লাগবো",
                "standard_text": "আপনাকে পড়ালেখা করতে হবে",
                "english": "You have to study.",
            },
            {
                "dialect_text": "এখটা হুরু মনা ফুটপাতো আটের",
                "standard_text": "একটি ছোট শিশু ফুটপাতে হাঁটছে",
                "english": "A small child is walking on the sidewalk.",
            },
            {
                "dialect_text": "হে এখন তার বন্ধুবান্ধবর লগে সিগারেট খায়",
                "standard_text": "সে এখন তাঁর বন্ধুদের সাথে সিগারেট খায়",
                "english": "He now smokes cigarettes with his friends.",
            },
        ],
    },
    "বরিশাইল্লা": {
        "code": "Barishali",
        "region": "বরিশাল ও দক্ষিণাঞ্চল",
        "samples": [
            {
                "dialect_text": "তোমার লইজ্ঞা মোর বেমালা কষ্ট হয়",
                "standard_text": "তোমার জন্য আমার খুব কষ্ট হয়",
                "english": "I feel so bad for you.",
            },
            {
                "dialect_text": "আমনের চউখ বেমালা সুন্দর",
                "standard_text": "আপনার চোখ অনেক সুন্দর",
                "english": "Your eyes are very beautiful.",
            },
            {
                "dialect_text": "মাইআউগ্গা হেয়ার শব হপ্পনের মইদ্ধে পলাউগ্গারে ভাব্তে থাহে",
                "standard_text": "মেয়েটি তাঁর সব স্বপ্নের মধ্যে ছেলেটাকে কল্পনা করে",
                "english": "The girl imagines the boy in all her dreams.",
            },
            {
                "dialect_text": "সারা জীবন তোমারে মুই ভালোবাইসা যামু",
                "standard_text": "সারা জীবন তোমায় আমি ভালবেসে যাবো",
                "english": "I will love you all my life.",
            },
        ],
    },
    "চাকমা": {
        "code": "Chakma",
        "region": "পার্বত্য চট্টগ্রাম",
        "samples": [
            {
                "dialect_text": "𑄖𑄢𑄴 𑄚𑄪𑄃𑄧 𑄥𑄪𑄣𑄪𑄟𑄴 𑄣𑄉𑄨𑄝𑄇𑄴।",
                "standard_text": "তার কিছু নতুন জামা দরকার।",
                "english": "He needs some new clothes.",
            },
            {
                "dialect_text": "𑄖𑄪𑄃𑄨 𑄈𑄨 𑄜𑄪𑄣𑄴 𑄉𑄧𑄟𑄴 𑄛𑄌𑄴?",
                "standard_text": "আপনি কি ফুল পছন্দ করেন?",
                "english": "Do you like flowers?",
            },
            {
                "dialect_text": "𑄟𑄧 𑄊𑄪𑄢𑄨𑄝𑄪 𑄌𑄪𑄢𑄴 𑄃𑄧𑄃𑄨𑄠𑄬।",
                "standard_text": "আমার ঘড়ি চুরি হয়ে গেছে।",
                "english": "My watch has been stolen.",
            },
            {
                "dialect_text": "𑄟𑄪𑄃𑄨 𑄝𑄨𑄥𑄴𑄥𑄬𑄎𑄴 𑄉𑄧𑄢𑄧𑄁 𑄝𑄬𑄇𑄴 𑄗𑄨𑄇𑄴 𑄃𑄉𑄬।",
                "standard_text": "আমি বিশ্বাস করি সব ঠিকঠাক আছে।",
                "english": "I believe all is well.",
            },
        ],
    },
    "রংপুরী": {
        "code": "Rangpuri",
        "region": "রংপুর ও উত্তরাঞ্চল",
        "samples": [
            {
                "dialect_text": "মোর ঘর এলা যাবার চায় নাতো বেশি।",
                "standard_text": "আমার বাড়ি এখন বেশি যেতে ইচ্ছা করে না।",
                "english": "I don't feel like going home much right now.",
            },
            {
                "dialect_text": "এলা মনে করো যে গোস্ত আগে কত করি কিনছিনো?",
                "standard_text": "এখন মনে করো মাংস আগে কত করে কিনতাম?",
                "english": "Think about how much we used to buy meat for before?",
            },
            {
                "dialect_text": "ওমার ওটে কাজিয়ার কোনো খোব নাই।",
                "standard_text": "তাদের ওখানে ঝগড়ার কোনো রাগ বা রেশ নেই।",
                "english": "There is no trace of anger or quarrel over there.",
            },
            {
                "dialect_text": "কলা একটা দিয়া মাখিটাকি খাইবে।",
                "standard_text": "একটা কলা দিয়ে মাখিয়ে খাবে।",
                "english": "Will mash it with a banana and eat.",
            },
        ],
    },
    "ময়মনসিংহ": {
        "code": "Mymensingh",
        "region": "ময়মনসিংহ বিভাগ",
        "samples": [
            {
                "dialect_text": "আমার মনডা আইজকা ভালা নাই",
                "standard_text": "আমার মনটা আজকে ভালো নেই",
                "english": "My mood is not good today.",
            },
            {
                "dialect_text": "ছেড়াটা সিলেটতন ঢাকাত আইসে",
                "standard_text": "ছেলেটি সিলেট থেকে ঢাকায় এসেছে",
                "english": "The boy came from Sylhet to Dhaka.",
            },
            {
                "dialect_text": "আম্মা অইদিন ঠিক কথাই কইসিল",
                "standard_text": "আম্মু ঐদিন ঠিক কথাই বলেছিল",
                "english": "Mom said the right thing that day.",
            },
            {
                "dialect_text": "আমার ঘরের কামের ছেড়িটা দুইদিন ধইরা পালাইছে",
                "standard_text": "আমার বাসার কাজের মেয়েটি দুইদিন ধরে পলাতক",
                "english": "My house maid has been missing for two days.",
            },
        ],
    },
    "কিশোরগঞ্জ": {
        "code": "Kishoreganj",
        "region": "হাওর অঞ্চল",
        "samples": [
            {
                "dialect_text": "হেইডা অইছে ফুশকুনির লাইনের মইদ্দে।",
                "standard_text": "সেটা হয়েছে পুকুরপাড়ের সারির মধ্যে।",
                "english": "That happened along the row by the pond.",
            },
            {
                "dialect_text": "আরো কি লয়া বিডিও হরে জানো?",
                "standard_text": "আরও কী নিয়ে ভিডিও করে জানো?",
                "english": "Do you know what else they make videos about?",
            },
            {
                "dialect_text": "গিরস্তির লাইজ্ঞা ফাহুইন্দা তাকবো।",
                "standard_text": "গৃহস্থালির কাজের জন্য সবসময় ব্যস্ত থাকবে।",
                "english": "Will stay busy with household work.",
            },
            {
                "dialect_text": "ও, এইডা কি আন্নে কি?",
                "standard_text": "ওহ, এটা কি আপনার?",
                "english": "Oh, is this yours?",
            },
        ],
    },
    "টাঙ্গাইল": {
        "code": "Tangail",
        "region": "ঢাকা বিভাগ",
        "samples": [
            {
                "dialect_text": "ওইযে এই লোকটা চারকি করতাছে।",
                "standard_text": "ওই যে এই লোকটা চাকরি করছে।",
                "english": "Look, that man is doing a job.",
            },
            {
                "dialect_text": "এইগুলা যে কে কিনে?",
                "standard_text": "এগুলো যে কে কেনে!",
                "english": "Who even buys these things?",
            },
            {
                "dialect_text": "ও মনে করো তোমার কি?",
                "standard_text": "ও মনে করো তোমার কী হয়?",
                "english": "Who is she/he to you, suppose?",
            },
            {
                "dialect_text": "যেমন আমি একটা কসমেটিকসের দোকান থিকা অনেককিছু কিনতাম, সাজগোজ।",
                "standard_text": "যেমন আমি একটা কসমেটিকসের দোকান থেকে অনেক কিছু কিনতাম, সাজগোজ।",
                "english": "For instance, I used to buy many cosmetics from a shop.",
            },
        ],
    },
    "নরসিংদী": {
        "code": "Narsingdi",
        "region": "ঢাকা বিভাগ",
        "samples": [
            {
                "dialect_text": "পিডা খাইতে ভাল্লাগে না বইন।",
                "standard_text": "পিঠা খেতে ভালো লাগে না বোন।",
                "english": "I don't feel like eating pitha, sister.",
            },
            {
                "dialect_text": "তুই, আজকে তুই খারাপ খেলতাছছ, তর জায়গায় আরেক জনরে নিবেই।",
                "standard_text": "তুই আজকে খারাপ খেলছিস, তোর জায়গায় আরেকজনকে নেবেই।",
                "english": "You're playing poorly today, they will replace you with someone else.",
            },
            {
                "dialect_text": "ফাশ টেয়া অনেক কিছু, অনেকগুলি একবারে আনতাম গেলে অনেক।",
                "standard_text": "পাঁচ টাকায় অনেক কিছু, অনেকগুলো একসাথে আনতে গেলে অনেক হয়।",
                "english": "Buying many things together even at five taka adds up to a lot.",
            },
            {
                "dialect_text": "উহু, ফাচদোনার কারেন খারাপ না।",
                "standard_text": "নাহ, পাঁচদোনার বিদ্যুৎ ব্যবস্থা খারাপ না।",
                "english": "No, the electricity in Panchdona isn't bad.",
            },
        ],
    },
    "নড়াইল": {
        "code": "Narail",
        "region": "খুলনা বিভাগ",
        "samples": [
            {
                "dialect_text": "মনে করো ওটুক করিছি।",
                "standard_text": "মনে করো ওইটুকু করেছি।",
                "english": "Just think that I did that much.",
            },
            {
                "dialect_text": "বিয়ের সুমা যাতি অবেনে।",
                "standard_text": "বিয়ের সময় যেতে হবে তো।",
                "english": "We will have to go at the time of the wedding.",
            },
            {
                "dialect_text": "দিপু কাকা আমারে ধরিছে বিটা যাতি অবেনে কাইলকে।",
                "standard_text": "দিপু কাকা আমাকে ধরেছে কালকে বেড়াতে যেতে হবে।",
                "english": "Uncle Dipu insisted that I must go tomorrow.",
            },
            {
                "dialect_text": "তাগের পরবর্তীতি বিয়ে-টিয়ে ঠিক হইয়ে গিলি তাগে আর বলিনি।",
                "standard_text": "তাদের পরবর্তীতে বিয়ে ঠিক হয়ে গেলে তাদের আর বলিনি।",
                "english": "Once their marriage got fixed later, I didn't tell them anymore.",
            },
        ],
    },
    "রাজশাহী": {
        "code": "Rajshahi",
        "region": "রাজশাহী বিভাগ",
        "samples": [
            {
                "dialect_text": "আমি হেব্বি ক্ষমা চায়া লিছি",
                "standard_text": "আমি অনেক ক্ষমা চেয়ে নিয়েছি।",
                "english": "I apologized wholeheartedly.",
            },
            {
                "dialect_text": "এড্যা হেব্বি বড় গল্প তো",
                "standard_text": "এটা তো অনেক বড় গল্প!",
                "english": "This is such a huge story!",
            },
            {
                "dialect_text": "আমার বোনডা হেব্বি ফেমাস",
                "standard_text": "আমার বোনটা ভীষণ বিখ্যাত।",
                "english": "My sister is super famous.",
            },
            {
                "dialect_text": "তুমার ল্যাগ্যা আমি পাগল",
                "standard_text": "তোমার জন্য আমি পাগল।",
                "english": "I am crazy about you.",
            },
        ],
    },
    "প্রমিত বাংলা": {
        "code": "Standard_Bangla",
        "region": "সার্বজনীন প্রমিত রূপ",
        "samples": [
            {
                "dialect_text": "আজকের আবহাওয়া খুব চমৎকার এবং পরিষ্কার।",
                "standard_text": "আজকের আবহাওয়া খুব চমৎকার এবং পরিষ্কার।",
                "english": "Today's weather is very nice and clear.",
            },
            {
                "dialect_text": "আমি তোমাকে আগে কখনো দেখি নাই",
                "standard_text": "আমি তোমাকে আগে কখনো দেখিনি।",
                "english": "I have never seen you before.",
            },
            {
                "dialect_text": "তোমার জন্য আমার খুব কষ্ট হয়",
                "standard_text": "তোমার জন্য আমার খুব কষ্ট হয়।",
                "english": "I feel very sorry for you.",
            },
            {
                "dialect_text": "তুমি কি এখন খেতে বসবা ?",
                "standard_text": "তুমি কি এখন খেতে বসবে?",
                "english": "Will you sit down to eat now?",
            },
        ],
    },
}

DIALECT_INFO = {
    'Chittagonian': {'name': 'চাটগাঁইয়া', 'en': 'Chittagonian', 'region': 'চট্টগ্রাম ও পার্বত্য অঞ্চল'},
    'Noakhailla': {'name': 'নোয়াখাইল্লা', 'en': 'Noakhailla', 'region': 'নোয়াখালী ও উপকূলীয় অঞ্চল'},
    'Sylheti': {'name': 'সিলেটি', 'en': 'Sylheti', 'region': 'সিলেট বিভাগ'},
    'Barishali': {'name': 'বরিশাইল্লা', 'en': 'Barishali', 'region': 'বরিশাল ও দক্ষিণাঞ্চল'},
    'Mymensingh': {'name': 'ময়মনসিংহ', 'en': 'Mymensingh', 'region': 'ময়মনসিংহ বিভাগ'},
    'Rangpuri': {'name': 'রংপুরী', 'en': 'Rangpuri', 'region': 'রংপুর ও উত্তরাঞ্চল'},
    'Chakma': {'name': 'চাঙমা (চাকমা)', 'en': 'Chakma (Indigenous)', 'region': 'পার্বত্য চট্টগ্রাম'},
    'Kishoreganj': {'name': 'কিশোরগঞ্জ', 'en': 'Kishoreganj', 'region': 'হাওর অঞ্চল'},
    'Narail': {'name': 'নড়াইল', 'en': 'Narail', 'region': 'খুলনা বিভাগ'},
    'Narsingdi': {'name': 'নরসিংদী', 'en': 'Narsingdi', 'region': 'ঢাকা বিভাগ'},
    'Tangail': {'name': 'টাঙ্গাইল', 'en': 'Tangail', 'region': 'ঢাকা বিভাগ'},
    'Rajshahi': {'name': 'রাজশাহী', 'en': 'Rajshahi', 'region': 'রাজশাহী বিভাগ'},
    'Standard_Bangla': {'name': 'প্রমিত বাংলা', 'en': 'Standard Bengali', 'region': 'সার্বজনীন প্রমিত'},
}

CODE_TO_CATALOG_KEY = {v["code"]: k for k, v in DIALECT_CATALOG.items()}
CATALOG_TRANSLATION_LOOKUP = {
    s["dialect_text"].strip(): (s["standard_text"], s["english"])
    for entry in DIALECT_CATALOG.values()
    for s in entry["samples"]
}


def _clean_cls_test_rows(df, label_code=None):
    """Filter clean unseen test-split sentences from the classification dataset."""
    if df.empty or "split" not in df.columns:
        return df.iloc[0:0]
    mask = (
        (df["split"] == "test")
        & (df["text"].astype(str).str.len() >= 18)
        & (~df["text"].astype(str).str.contains("<|>", regex=True))
    )
    if label_code is not None:
        mask = mask & (df["label"] == label_code)
    return df[mask]


@st.cache_data
def build_test_pools(_df_par, _df_cls):
    """Build per-dialect unseen test-split sentence pools with curated fallbacks."""
    pools = {}
    par_lookup = {}

    if not _df_par.empty and "split" in _df_par.columns:
        par_test = _df_par[_df_par["split"] == "test"]
        for _, row in par_test.iterrows():
            dt = str(row.get("dialect_text", "")).strip()
            sb = str(row.get("standard_bangla", "")).strip()
            en = str(row.get("english", "") or "").strip()
            if dt and sb:
                par_lookup.setdefault(dt, (sb, en))

    for key, entry in DIALECT_CATALOG.items():
        code = entry["code"]
        seen = set()
        items = []

        for s in entry["samples"]:
            txt = s["dialect_text"].strip()
            if txt not in seen:
                seen.add(txt)
                items.append({"text": txt, "has_translation": True})

        if not _df_par.empty and "split" in _df_par.columns:
            sub_p = _df_par[
                (_df_par["split"] == "test")
                & (_df_par["language_or_dialect"] == code)
                & (_df_par["dialect_text"].astype(str).str.len() >= 14)
            ]
            for txt in sub_p["dialect_text"].astype(str).head(200):
                t = txt.strip()
                if t and t not in seen:
                    seen.add(t)
                    items.append({"text": t, "has_translation": True})

        sub_c = _clean_cls_test_rows(_df_cls, label_code=code)
        for txt in sub_c["text"].astype(str).head(200):
            t = txt.strip()
            if t and t not in seen:
                seen.add(t)
                items.append({"text": t, "has_translation": t in par_lookup or t in CATALOG_TRANSLATION_LOOKUP})

        pools[key] = items

    return pools


TEST_POOLS = build_test_pools(df_parallel, df_cls)

# Regional Normalizer Lexicon (For custom inputs)
DIALECT_LEXICON = {
    'মুই': 'আমি', 'হামি': 'আমি', 'অ্যাঁই': 'আমি', 'আই': 'আমি', 'মই': 'আমি',
    'হামার': 'আমার', 'অ্যাঁর': 'আমার', 'মোর': 'আমার', 'তোঁর': 'তোমার', 'তোর': 'তোমার',
    'আরে': 'আমাকে', 'আমারে': 'আমাকে', 'আঁরারে': 'আমাদের', 'হামাক': 'আমাকে',
    'খামু': 'খাব', 'হাইয়্যুম': 'খাব', 'হাইতাম': 'খেতাম', 'খাইতারুম': 'খেতে পারব',
    'যাইমু': 'যাব', 'যাইতারুম': 'যেতে পারব', 'যাইতাম': 'যেতাম', 'আইমু': 'আসব',
    'করমু': 'করব', 'গরিল': 'করল', 'হইব': 'হবে', 'ওইব': 'হবে', 'অহন': 'এখন',
    'অন': 'এখন', 'এলা': 'এখন', 'আইজ': 'আজ', 'আইজকা': 'আজকে', 'কাইল': 'কাল', 'কাইলকা': 'কালকে',
    'হানি': 'পানি', 'গেলাস': 'গ্লাস', 'টিয়া': 'টাকা', 'ভালা': 'ভালো', 'গম': 'ভালো',
    'মনডা': 'মনটা', 'লাই': 'নেই', 'নাহি': 'নাকি', 'দেহি': 'দেখি', 'চাইন': 'তো'
}


def normalize_custom_text(text):
    words = text.split()
    normalized = []
    has_changes = False
    for w in words:
        clean_w = w.strip('.,?!।')
        punct = w[len(clean_w):] if len(w) > len(clean_w) else ''
        if clean_w in DIALECT_LEXICON:
            normalized.append(DIALECT_LEXICON[clean_w] + punct)
            has_changes = True
        else:
            normalized.append(w)
    return " ".join(normalized) if has_changes else None


def pick_sample_for_dialect(dialect_key, exclude_text="", translated_only=False):
    """Pick an unseen or curated test sentence for a dialect, avoiding immediate repeats."""
    import random

    pool = TEST_POOLS.get(dialect_key, [])
    if translated_only:
        translated_pool = [item for item in pool if item["has_translation"]]
        if translated_pool:
            pool = translated_pool

    candidates = [item["text"] for item in pool if item["text"] != exclude_text.strip()]
    if not candidates:
        candidates = [item["text"] for item in pool]
    if not candidates:
        return DIALECT_CATALOG[dialect_key]["samples"][0]["dialect_text"]
    return random.choice(candidates)


def analyze_sentence(query, probs=None):
    """Predict dialect, top-3 probabilities, and Standard Bangla + English translation."""
    query = query.strip()
    if probs is None:
        probs = model.predict_proba([query])[0]
    classes = model.classes_
    ranked_idx = np.argsort(probs)[::-1]
    best_idx = int(ranked_idx[0])
    top_class = str(classes[best_idx])
    confidence = float(probs[best_idx] * 100)
    info = DIALECT_INFO.get(top_class, {'name': top_class, 'en': top_class, 'region': 'বাংলাদেশ'})
    top_predictions = [
        {
            "code": str(classes[int(i)]),
            "name": DIALECT_INFO.get(str(classes[int(i)]), {}).get("name", str(classes[int(i)])),
            "confidence": float(probs[int(i)] * 100),
        }
        for i in ranked_idx[:3]
    ]

    standard_translation = None
    english_translation = None
    translation_source = "none"

    if query in CATALOG_TRANSLATION_LOOKUP:
        standard_translation, english_translation = CATALOG_TRANSLATION_LOOKUP[query]
        translation_source = "catalog"

    if standard_translation is None and not df_parallel.empty:
        exact = df_parallel[df_parallel['dialect_text'] == query]
        if not exact.empty:
            standard_translation = str(exact.iloc[0]['standard_bangla'])
            english_translation = str(exact.iloc[0].get('english', '') or '')
            translation_source = "parallel_exact"
        elif len(query) >= 10:
            fuzzy = df_parallel[df_parallel['dialect_text'].str.contains(query[:10], regex=False, na=False)]
            if not fuzzy.empty:
                standard_translation = str(fuzzy.iloc[0]['standard_bangla'])
                english_translation = str(fuzzy.iloc[0].get('english', '') or '')
                translation_source = "parallel_fuzzy"

    if standard_translation is None:
        normalized_candidate = normalize_custom_text(query)
        if normalized_candidate:
            standard_translation = normalized_candidate
            translation_source = "lexicon"
        elif top_class == "Standard_Bangla":
            standard_translation = query
            translation_source = "standard_identity"

    return {
        "query": query,
        "top_class": top_class,
        "info": info,
        "confidence": confidence,
        "top_predictions": top_predictions,
        "standard_translation": standard_translation,
        "english_translation": english_translation,
        "translation_source": translation_source,
    }


_BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def to_bn(value):
    """Format ASCII digits as Bengali numerals for consistent UI typography."""
    return str(value).translate(_BN_DIGITS)


def confidence_badge_html(conf_pct):
    """Return subtle color-coded confidence pill based on score tier."""
    if conf_pct >= 70.0:
        bg, bd, tx = CONF_HIGH_BG, CONF_HIGH_BD, CONF_HIGH_TX
    elif conf_pct >= 45.0:
        bg, bd, tx = CONF_MID_BG, CONF_MID_BD, CONF_MID_TX
    else:
        bg, bd, tx = CONF_LOW_BG, CONF_LOW_BD, CONF_LOW_TX
    return (
        f'<span class="confidence-chip" style="background:{bg}; border:1px solid {bd}; color:{tx};">'
        f'{to_bn(f"{conf_pct:.1f}")}% নিশ্চয়তা</span>'
    )


def _trigger_clipboard_copy(payload_text, toast_message):
    """Safely copy text to clipboard via JSON-serialized JS string."""
    st.toast(toast_message)
    safe_js_literal = json.dumps(payload_text).replace("</", "<\\/")
    components.html(f"<script>navigator.clipboard.writeText({safe_js_literal});</script>", height=0, width=0)


# --- State Management & Callbacks ---
TOP_5_KEYS = ["চাটগাঁইয়া", "নোয়াখাইল্লা", "সিলেটি", "বরিশাইল্লা", "চাকমা"]
MORE_DROPDOWN_PLACEHOLDER = "অন্যান্য ৮টি জেলা (রংপুরী, রাজশাহী...)"

if "selected_dialect_key" not in st.session_state:
    st.session_state["selected_dialect_key"] = "চাটগাঁইয়া"
if "user_text" not in st.session_state:
    st.session_state["user_text"] = DIALECT_CATALOG["চাটগাঁইয়া"]["samples"][0]["dialect_text"]
if "only_translated_samples" not in st.session_state:
    st.session_state["only_translated_samples"] = False


def set_sample_text(text, dialect_key=None):
    st.session_state["user_text"] = text
    if dialect_key:
        st.session_state["selected_dialect_key"] = dialect_key


def on_dialect_chip_click(dialect_key):
    current = st.session_state.get("user_text", "")
    st.session_state["selected_dialect_key"] = dialect_key
    st.session_state["more_dropdown_choice"] = MORE_DROPDOWN_PLACEHOLDER
    st.session_state["user_text"] = pick_sample_for_dialect(
        dialect_key,
        exclude_text=current,
        translated_only=st.session_state.get("only_translated_samples", False),
    )


def on_dropdown_select():
    selected = st.session_state.get("more_dropdown_choice")
    if selected and selected in DIALECT_CATALOG:
        current = st.session_state.get("user_text", "")
        st.session_state["selected_dialect_key"] = selected
        st.session_state["user_text"] = pick_sample_for_dialect(
            selected,
            exclude_text=current,
            translated_only=st.session_state.get("only_translated_samples", False),
        )


def on_same_dialect_next():
    dialect_key = st.session_state.get("selected_dialect_key", "চাটগাঁইয়া")
    current = st.session_state.get("user_text", "")
    st.session_state["user_text"] = pick_sample_for_dialect(
        dialect_key,
        exclude_text=current,
        translated_only=st.session_state.get("only_translated_samples", False),
    )


def on_random_shuffle():
    import random

    current = st.session_state.get("user_text", "")
    random_key = random.choice(list(DIALECT_CATALOG.keys()))
    st.session_state["selected_dialect_key"] = random_key
    st.session_state["more_dropdown_choice"] = random_key if random_key not in TOP_5_KEYS else MORE_DROPDOWN_PLACEHOLDER
    st.session_state["user_text"] = pick_sample_for_dialect(
        random_key,
        exclude_text=current,
        translated_only=st.session_state.get("only_translated_samples", False),
    )


def on_load_multi_batch(same_dialect=False, count=5):
    import random

    translated_only = st.session_state.get("only_translated_samples", False)
    picked = []
    used = set()
    if same_dialect:
        dkey = st.session_state.get("selected_dialect_key", "চাটগাঁইয়া")
        for _ in range(count * 3):
            txt = pick_sample_for_dialect(dkey, translated_only=translated_only)
            if txt not in used:
                used.add(txt)
                picked.append(txt)
            if len(picked) >= count:
                break
    else:
        keys = list(DIALECT_CATALOG.keys())
        random.shuffle(keys)
        for dkey in keys[:count]:
            txt = pick_sample_for_dialect(dkey, translated_only=translated_only)
            if txt not in used:
                used.add(txt)
                picked.append(txt)
    if picked:
        st.session_state["user_text"] = "\n".join(picked)


# --- 1. Brand Masthead ---
h_left, h_right = st.columns([8.2, 1.8], vertical_alignment="center")
with h_left:
    st.markdown(
        '<div class="brand-wrap">'
        '<div class="brand-identity"><span class="bd-pill">BD</span><span class="brand-headline">BanglaDialect</span></div>'
        '<div class="brand-subtext">বাংলা আঞ্চলিক উপভাষা শনাক্তকরণ ও প্রমিত রূপান্তর স্টুডিও · ১৩টি উপভাষা</div>'
        '</div>',
        unsafe_allow_html=True,
    )

with h_right:
    if st.button(THEME_LABEL, key="theme_toggle_btn", width="stretch"):
        st.session_state.theme_mode = "light" if is_dark else "dark"
        st.rerun()

# --- 2. Dialect & Sample Controls ---
active_dialect = st.session_state.get("selected_dialect_key", "চাটগাঁইয়া")
active_pool_count = len(TEST_POOLS.get(active_dialect, []))

st.markdown(
    f'<div class="section-meta-bar">'
    f'<span class="section-meta-label">উপভাষা ও নমুনা নির্বাচন</span>'
    f'<span class="active-dialect-pill">নির্বাচিত: {html.escape(active_dialect)} · {to_bn(active_pool_count)}+ নমুনা</span>'
    f'</div>',
    unsafe_allow_html=True,
)

# Row 1: Top 5 Dialect Chips
top_cols = st.columns(len(TOP_5_KEYS))
for idx, key in enumerate(TOP_5_KEYS):
    with top_cols[idx]:
        is_active = active_dialect == key
        btn_type = "primary" if is_active else "secondary"
        st.button(
            key,
            key=f"chip_btn_{idx}",
            on_click=on_dialect_chip_click,
            args=(key,),
            type=btn_type,
            width="stretch",
        )

# Row 2: Unified Clean Toolbar
more_options = [MORE_DROPDOWN_PLACEHOLDER] + [
    k for k in DIALECT_CATALOG.keys() if k not in TOP_5_KEYS
]

col_drop, col_same, col_rand, col_pop = st.columns([2.4, 1.15, 1.15, 1.3], gap="small", vertical_alignment="center")
with col_drop:
    st.selectbox(
        "More Dialects Dropdown",
        options=more_options,
        key="more_dropdown_choice",
        on_change=on_dropdown_select,
        label_visibility="collapsed",
    )

with col_same:
    st.button(
        "নতুন বাক্য",
        key="btn_same_next",
        help=f"নির্বাচিত উপভাষা ({active_dialect})-এর আরেকটি Test বাক্য আনুন",
        on_click=on_same_dialect_next,
        width="stretch",
    )

with col_rand:
    st.button(
        "এলোমেলো",
        key="btn_shuffle",
        help="১৩টি জেলার যেকোনো একটি থেকে নতুন Test বাক্য আনুন",
        on_click=on_random_shuffle,
        width="stretch",
    )

with col_pop:
    with st.popover("ব্যাচ নমুনা", width="stretch"):
        st.caption("একসাথে ৫টি বাক্য ইনপুটে লোড করুন")
        st.button(
            f"{active_dialect}-এর ৫টি বাক্য",
            key="btn_same_5",
            on_click=on_load_multi_batch,
            kwargs={"same_dialect": True, "count": 5},
            width="stretch",
        )
        st.button(
            "৫ জেলার ৫টি বাক্য",
            key="btn_multi_load",
            on_click=on_load_multi_batch,
            kwargs={"same_dialect": False, "count": 5},
            width="stretch",
        )
        st.checkbox(
            "শুধু পূর্ণ অনুবাদসহ উদাহরণ",
            key="only_translated_samples",
            help="চালু করলে শুধু যেসব বাক্যের প্রমিত বাংলা অনুবাদ আছে সেগুলো লোড হবে",
        )

st.write("")

# --- 3. Dual-Pane Editorial Studio ---
col_input, col_output = st.columns([1, 1], gap="large")

raw_text = st.session_state.get("user_text", "").strip()
input_lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
line_count = len(input_lines)
char_count = len(raw_text)
word_count = len(raw_text.split()) if raw_text else 0

# --- Left Pane: Input ---
with col_input:
    st.markdown(
        f'<div class="pane-header">'
        f'<span class="pane-title">আঞ্চলিক ভাষা (ইনপুট)</span>'
        f'<span class="pane-meta">{to_bn(line_count)} বাক্য · {to_bn(word_count)} শব্দ · {to_bn(char_count)} অক্ষর</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    current_input = st.text_area(
        label="Input Area",
        label_visibility="collapsed",
        key="user_text",
        height=240,
        placeholder="যেকোনো আঞ্চলিক ভাষার ১টি বাক্য লিখুন — অথবা প্রতি লাইনে ১টি করে একাধিক বাক্য পেস্ট করুন...",
    )

    act1, act2 = st.columns([3, 1], gap="small")
    with act1:
        st.button("রূপান্তর ও শনাক্ত করুন", type="primary", width="stretch")
    with act2:
        st.button("মুছুন", key="btn_clear", on_click=set_sample_text, args=("",), width="stretch")

# --- Right Pane: Output ---
with col_output:
    st.markdown(
        '<div class="pane-header">'
        '<span class="pane-title">প্রমিত বাংলা ও শনাক্তকরণ</span>'
        '<span class="pane-meta">তাৎক্ষণিক বিশ্লেষণ</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    lines_to_analyze = [ln.strip() for ln in current_input.splitlines() if ln.strip()]

    if lines_to_analyze and model is not None:
        probs_batch = model.predict_proba(lines_to_analyze)
        results = [analyze_sentence(q, probs=pr) for q, pr in zip(lines_to_analyze, probs_batch)]

        if len(results) == 1:
            res = results[0]
            info = res["info"]
            confidence = res["confidence"]
            std_text = res["standard_translation"]
            en_text = res["english_translation"]

            if std_text:
                trans_escaped = html.escape(std_text)
                note_html = (
                    '<div class="translation-note">শব্দভিত্তিক আংশিক রূপান্তর (মূল প্যারালাল ডেটাসেটে অনুবাদ সংরক্ষিত নেই)</div>'
                    if res["translation_source"] == "lexicon"
                    else ""
                )
            else:
                trans_escaped = html.escape(res["query"])
                note_html = '<div class="translation-note">শ্রেণিবিন্যাস টেস্ট বাক্য — প্রমিত অনুবাদ ডেটাসেটে যুক্ত নেই, তবে উপভাষাটি শনাক্ত হয়েছে।</div>'

            en_row = f'<div class="trans-en-text">{html.escape(str(en_text))}</div>' if en_text else ""

            top3_rows = "".join(
                f'<div class="prob-row">'
                f'<span>{html.escape(tp["name"])}</span>'
                f'<div class="prob-track"><div class="prob-fill" style="width:{max(2.0, min(100.0, tp["confidence"])):.1f}%;"></div></div>'
                f'<span style="text-align:right;">{to_bn(format(tp["confidence"], ".1f"))}%</span>'
                f'</div>'
                for tp in res["top_predictions"]
            )

            card_html = (
                f'<div class="master-output-card">'
                f'<div class="output-meta-bar">'
                f'<div class="dialect-title-large"><span>{html.escape(info["name"])}</span><span class="dialect-region-tag">· {html.escape(info["region"])}</span></div>'
                f'{confidence_badge_html(confidence)}'
                f'</div>'
                f'<div class="translation-body">'
                f'<div class="trans-sub-label">প্রমিত বাংলা</div>'
                f'<div class="trans-main-text">{trans_escaped}</div>'
                f'{en_row}'
                f'{note_html}'
                f'</div>'
                f'<div class="prob-breakdown">'
                f'<div class="prob-title">সম্ভাব্য উপভাষার অনুপাত</div>'
                f'{top3_rows}'
                f'</div>'
                f'</div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)

            copy_payload = std_text or res["query"]
            if st.button("অনুবাদ কপি করুন", key="copy_btn", width="stretch"):
                _trigger_clipboard_copy(copy_payload, "প্রমিত অনুবাদ ক্লিপবোর্ডে কপি করা হয়েছে")
        else:
            unique_dialects = " · ".join(dict.fromkeys(r["info"]["name"] for r in results))
            avg_conf = sum(r["confidence"] for r in results) / len(results)

            rows_html = []
            all_outputs = []
            for idx, res in enumerate(results, start=1):
                info = res["info"]
                q_esc = html.escape(res["query"])
                std_text = res["standard_translation"]
                en_text = res["english_translation"]

                if std_text:
                    tgt_block = f'<div class="batch-tgt">{html.escape(std_text)}</div>'
                    all_outputs.append(std_text)
                else:
                    tgt_block = '<div class="batch-no-trans">প্রমিত অনুবাদ ডেটাসেটে যুক্ত নেই (উপভাষা শনাক্ত হয়েছে)</div>'
                    all_outputs.append(res["query"])

                en_line = f'<div class="trans-en-text" style="font-size:0.86rem; margin-top:2px;">{html.escape(str(en_text))}</div>' if en_text else ""

                rows_html.append(
                    f'<div class="batch-row">'
                    f'<div class="batch-row-top">'
                    f'<div class="batch-row-left">'
                    f'<span class="batch-num">{to_bn(f"{idx:02d}")}</span>'
                    f'<span class="batch-dialect">{html.escape(info["name"])}</span>'
                    f'<span class="batch-region">· {html.escape(info["region"])}</span>'
                    f'</div>'
                    f'{confidence_badge_html(res["confidence"])}'
                    f'</div>'
                    f'<div class="batch-src">{q_esc}</div>'
                    f'{tgt_block}'
                    f'{en_line}'
                    f'</div>'
                )

            shell_html = (
                f'<div class="batch-shell">'
                f'<div class="batch-shell-header">'
                f'<span class="batch-shell-title">{to_bn(len(results))}টি বাক্য বিশ্লেষিত · গড় নিশ্চয়তা {to_bn(f"{avg_conf:.1f}")}%</span>'
                f'<span class="batch-shell-sub">{html.escape(unique_dialects)}</span>'
                f'</div>'
                f'{"".join(rows_html)}'
                f'</div>'
            )
            st.markdown(shell_html, unsafe_allow_html=True)

            if st.button("সব অনুবাদ কপি করুন", key="copy_batch_btn", width="stretch"):
                _trigger_clipboard_copy("\n".join(all_outputs), "সবগুলো অনুবাদ ক্লিপবোর্ডে কপি করা হয়েছে")
    else:
        empty_html = (
            '<div class="empty-state-card">'
            '<div class="empty-state-title">ইনপুট অপেক্ষমাণ</div>'
            '<div class="empty-state-desc">বামে যেকোনো আঞ্চলিক বাক্য লিখুন অথবা ওপর থেকে একটি উপভাষা বেছে নিন।</div>'
            '</div>'
        )
        st.markdown(empty_html, unsafe_allow_html=True)

# --- Minimalist Studio Footer ---
st.write("")
footer_html = f'<div class="footer-bar">Designed & Developed by <span style="font-weight:700; color:{TEXT_MAIN};">Ohi</span></div>'
st.markdown(footer_html, unsafe_allow_html=True)
