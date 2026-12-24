import html
import importlib
import io
import json
import os
import sys

import joblib
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

# Reload UI & NLP submodules safely when files change on disk in a running Streamlit server
_UI_MTIMES = getattr(sys, "_bangla_ui_mtimes", {})
_reloaded_base = False
for _mod_name in ("core_nlp", "ui.benchmarks", "ui.theme", "ui.dataset_explorer", "ui.model_analytics"):
    if _mod_name in sys.modules:
        _mod = sys.modules[_mod_name]
        _mfile = getattr(_mod, "__file__", None)
        if _mfile and os.path.exists(_mfile):
            _mtime = os.path.getmtime(_mfile)
            _need_reload = (_UI_MTIMES.get(_mod_name) != _mtime) or (
                _reloaded_base and _mod_name in ("ui.dataset_explorer", "ui.model_analytics")
            )
            if _need_reload:
                importlib.reload(_mod)
                _UI_MTIMES[_mod_name] = _mtime
                if _mod_name in ("core_nlp", "ui.benchmarks", "ui.theme"):
                    _reloaded_base = True

from core_nlp import (
    DIALECT_LEXICON,
    build_rag_retriever,
    clean_indic_text,
    extract_model_cues,
    normalize_with_lexicon,
    predict_texts_with_probs,
    retrieve_rag_exemplars,
)
from ui.benchmarks import LIVE_MODEL_INFO
from ui.dataset_explorer import render_dataset_explorer
from ui.model_analytics import render_model_analytics
from ui.theme import get_app_css, get_theme_tokens, split_badge_html, to_bn

for _mod_name in ("core_nlp", "ui.benchmarks", "ui.theme", "ui.dataset_explorer", "ui.model_analytics"):
    if _mod_name not in _UI_MTIMES and _mod_name in sys.modules:
        _mfile = getattr(sys.modules[_mod_name], "__file__", None)
        if _mfile and os.path.exists(_mfile):
            _UI_MTIMES[_mod_name] = os.path.getmtime(_mfile)
sys._bangla_ui_mtimes = _UI_MTIMES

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
t = get_theme_tokens(is_dark)

CONF_HIGH_BG, CONF_HIGH_BD, CONF_HIGH_TX = t["CONF_HIGH_BG"], t["CONF_HIGH_BD"], t["CONF_HIGH_TX"]
CONF_MID_BG, CONF_MID_BD, CONF_MID_TX = t["CONF_MID_BG"], t["CONF_MID_BD"], t["CONF_MID_TX"]
CONF_LOW_BG, CONF_LOW_BD, CONF_LOW_TX = t["CONF_LOW_BG"], t["CONF_LOW_BD"], t["CONF_LOW_TX"]
THEME_LABEL = t["THEME_LABEL"]

# --- Editorial CSS: Light & Dark Modes Across Studio, Explorer, and Analytics ---
st.markdown(get_app_css(t), unsafe_allow_html=True)

# --- Load Model & Datasets ---
@st.cache_resource
def load_model():
    model_path = os.path.join(APP_DIR, "models", "baseline_dialect_model.joblib")
    if os.path.exists(model_path):
        return joblib.load(model_path)
    return None


def _load_table(parquet_name, csv_name):
    parquet_path = os.path.join(APP_DIR, "data", parquet_name)
    if os.path.exists(parquet_path):
        return pd.read_parquet(parquet_path)
    csv_path = os.path.join(APP_DIR, "data", csv_name)
    if os.path.exists(csv_path):
        return pd.read_csv(csv_path)
    return pd.DataFrame()


@st.cache_data
def load_parallel_data():
    return _load_table("master_parallel_corpus.parquet", "master_parallel_corpus.csv")


@st.cache_data
def load_classification_data():
    return _load_table("master_dialect_classification.parquet", "master_dialect_classification.csv")


@st.cache_resource
def load_rag_index(_df_par):
    cache_path = os.path.join(APP_DIR, "models", "rag_index.joblib")
    if os.path.exists(cache_path):
        try:
            return joblib.load(cache_path)
        except Exception:
            pass
    return build_rag_retriever(_df_par, include_splits=("train", "validation"), max_features=40000, min_words=2)


@st.cache_resource
def load_exact_parallel_lookup(_df_par):
    lookup = {}
    if not _df_par.empty and "dialect_text" in _df_par.columns and "standard_bangla" in _df_par.columns:
        en_col = (
            _df_par["english"].fillna("").astype(str)
            if "english" in _df_par.columns
            else [""] * len(_df_par)
        )
        for _dt, _sb, _en in zip(
            _df_par["dialect_text"].astype(str),
            _df_par["standard_bangla"].astype(str),
            en_col,
        ):
            _k = _dt.strip()
            if _k and _sb.strip() and _k not in lookup:
                lookup[_k] = (_sb.strip(), _en.strip())
    return lookup


model = load_model()
df_parallel = load_parallel_data()
df_cls = load_classification_data()
rag_bundle = load_rag_index(df_parallel)
EXACT_PARALLEL_LOOKUP = load_exact_parallel_lookup(df_parallel)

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
        en_col = par_test["english"].fillna("").astype(str) if "english" in par_test.columns else [""] * len(par_test)
        for dt_v, sb_v, en_v in zip(par_test["dialect_text"].astype(str), par_test["standard_bangla"].astype(str), en_col):
            dt, sb = dt_v.strip(), sb_v.strip()
            if dt and sb:
                par_lookup.setdefault(dt, (sb, en_v.strip()))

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

def normalize_custom_text(text):
    normalized, _ = normalize_with_lexicon(text)
    return normalized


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


def explain_dialect_cues(query: str, class_idx: int, top_k: int = 4) -> list[tuple[str, float]]:
    """Return top positive word-level cue weights driving the predicted dialect."""
    return extract_model_cues(model, query, class_idx, top_k=top_k)


def _rag_mode_key() -> str:
    choice = st.session_state.get("rag_mode_choice", "Unrouted (প্রমিত অনুবাদে সেরা)")
    return "routed" if str(choice).startswith("Routed") else "unrouted"


def analyze_sentence(query, probs=None, rag_mode="unrouted"):
    """Predict dialect, top-3 probabilities, cues, translation, and Dual-Mode Vanilla RAG exemplars."""
    query = query.strip()
    if probs is None:
        classes, prob_mat = predict_texts_with_probs(model, [query])
        probs = prob_mat[0]
    else:
        classes = np.asarray(model.classes_)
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
    cues = explain_dialect_cues(query, best_idx, top_k=4)

    standard_translation = None
    english_translation = None
    translation_source = "none"
    rag_similarity = None
    rag_exemplars = []

    if query in CATALOG_TRANSLATION_LOOKUP:
        standard_translation, english_translation = CATALOG_TRANSLATION_LOOKUP[query]
        translation_source = "catalog"
    elif query in EXACT_PARALLEL_LOOKUP:
        standard_translation, english_translation = EXACT_PARALLEL_LOOKUP[query]
        translation_source = "parallel_exact"

    if standard_translation is None:
        rag_exemplars = retrieve_rag_exemplars(
            rag_bundle,
            query,
            predicted_dialect=top_class,
            mode=rag_mode,
            top_k=3,
            min_similarity=0.24,
        )
        if rag_exemplars and rag_exemplars[0]["similarity"] >= 0.72:
            top_ex = rag_exemplars[0]
            standard_translation = top_ex["standard_bangla"]
            english_translation = top_ex["english"] or None
            rag_similarity = top_ex["similarity"] * 100.0
            translation_source = "rag_direct"
        else:
            normalized_candidate, _ = normalize_with_lexicon(query)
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
        "cues": cues,
        "standard_translation": standard_translation,
        "english_translation": english_translation,
        "translation_source": translation_source,
        "rag_similarity": rag_similarity,
        "rag_exemplars": rag_exemplars[:2],
        "rag_mode": rag_mode,
    }


def confidence_badge_html(conf_pct):
    """Return subtle color-coded Two-Tone Split Badge based on score tier."""
    if conf_pct >= 70.0:
        tier = "emerald"
    elif conf_pct >= 45.0:
        tier = "amber"
    else:
        tier = "blue"
    return split_badge_html("নিশ্চয়তা", f"{to_bn(f'{conf_pct:.1f}')}%", tone=tier, compact=True)


def _trigger_clipboard_copy(payload_text, toast_message):
    """Safely copy text to clipboard via JSON-serialized JS string."""
    st.toast(toast_message)
    safe_js_literal = json.dumps(payload_text).replace("</", "<\\/")
    components.html(f"<script>navigator.clipboard.writeText({safe_js_literal});</script>", height=0, width=0)


def _edge_tts_fetch_sync(text: str, voice_name: str, rate: str = "-3%", pitch: str = "-1Hz") -> bytes | None:
    """Fetch studio-quality neural speech MP3 via edge-tts safely across event loops."""
    import asyncio
    from concurrent.futures import ThreadPoolExecutor

    import edge_tts

    async def _run() -> bytes:
        comm = edge_tts.Communicate(text=text, voice=voice_name, rate=rate, pitch=pitch)
        buf = bytearray()
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                buf.extend(chunk["data"])
        return bytes(buf)

    try:
        asyncio.get_running_loop()
        with ThreadPoolExecutor(max_workers=1) as pool:
            data = pool.submit(asyncio.run, _run()).result(timeout=20)
    except RuntimeError:
        data = asyncio.run(_run())
    return data if data and len(data) > 200 else None


@st.cache_data(show_spinner=False, max_entries=128)
def _synthesize_tts_mp3(text: str, lang_short: str) -> tuple[bytes | None, str]:
    """Generate realistic neural male Bangla/English MP3 audio via edge-tts (gTTS fallback)."""
    clean = str(text or "").strip()
    if not clean:
        return None, ""
    voice_name = "bn-BD-PradeepNeural" if lang_short == "bn" else "en-US-AndrewNeural"
    voice_label = "Pradeep · bn-BD (Male)" if lang_short == "bn" else "Andrew · en-US (Male)"
    try:
        data = _edge_tts_fetch_sync(clean, voice_name=voice_name, rate="-3%", pitch="-1Hz")
        if data:
            return data, voice_label
    except Exception:
        pass
    try:
        from gtts import gTTS

        buf = io.BytesIO()
        gTTS(text=clean, lang=lang_short, slow=False).write_to_fp(buf)
        data = buf.getvalue()
        if len(data) > 200:
            return data, f"gTTS · {lang_short.upper()} (ফলব্যাক)"
    except Exception:
        pass
    return None, ""


def _trigger_tts_speech(payload_text: str, lang_code: str, source_key: str, label: str) -> None:
    """Synthesize realistic neural male MP3 speech and trigger native st.audio playback."""
    lang_short = "bn" if str(lang_code).lower().startswith("bn") else "en"
    with st.spinner("ন্যাচারাল পুরুষ কণ্ঠ তৈরি হচ্ছে..."):
        mp3_bytes, engine_label = _synthesize_tts_mp3(payload_text, lang_short)
    if mp3_bytes:
        st.session_state["_tts_audio"] = {
            "bytes": mp3_bytes,
            "source_key": source_key,
            "label": label,
            "engine": engine_label,
            "lang": lang_short,
            "seq": int(st.session_state.get("_tts_play_seq", 0)) + 1,
        }
        st.session_state["_tts_play_seq"] = st.session_state["_tts_audio"]["seq"]
    else:
        st.session_state.pop("_tts_audio", None)
        st.warning("ভয়েস অডিও তৈরি করা যায়নি। ইন্টারনেট সংযোগ ও `edge-tts` প্যাকেজ যাচাই করুন।")


def _extract_lines_from_upload(uploaded_file, max_lines: int = 50) -> list[str]:
    """Read non-empty sentences from an uploaded .txt or .csv file."""
    raw = uploaded_file.getvalue()
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        for enc in ("utf-8-sig", "utf-8", "cp1252"):
            try:
                df_up = pd.read_csv(io.BytesIO(raw), encoding=enc)
                break
            except Exception:
                df_up = pd.DataFrame()
        if df_up.empty:
            return []
        col = next(
            (c for c in ("dialect_text", "text", "input", "sentence") if c in df_up.columns),
            df_up.columns[0],
        )
        lines = [str(v).strip() for v in df_up[col].dropna().tolist() if str(v).strip()]
    else:
        text = None
        for enc in ("utf-8-sig", "utf-8", "cp1252"):
            try:
                text = raw.decode(enc)
                break
            except Exception:
                continue
        if not text:
            return []
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return lines[:max_lines]


# --- State Management & Callbacks ---
TOP_5_KEYS = ["চাটগাঁইয়া", "নোয়াখাইল্লা", "সিলেটি", "বরিশাইল্লা", "চাকমা"]
MORE_DROPDOWN_PLACEHOLDER = "🗺️ আরও ৮টি জেলা..."

NAV_STUDIO = "✨ অনুবাদ স্টুডিও"
NAV_EXPLORER = "📂 ডেটাসেট"
NAV_ANALYTICS = "📊 মডেল ও ফলাফল"

if "_studio_dialect_key" not in st.session_state:
    st.session_state["_studio_dialect_key"] = "চাটগাঁইয়া"
if "_studio_user_text" not in st.session_state:
    st.session_state["_studio_user_text"] = DIALECT_CATALOG["চাটগাঁইয়া"]["samples"][0]["dialect_text"]
if "_studio_only_translated" not in st.session_state:
    st.session_state["_studio_only_translated"] = True


def _sync_studio_backup():
    if "selected_dialect_key" in st.session_state:
        st.session_state["_studio_dialect_key"] = st.session_state["selected_dialect_key"]
    if "user_text" in st.session_state:
        st.session_state["_studio_user_text"] = st.session_state["user_text"]
    if "only_translated_samples" in st.session_state:
        st.session_state["_studio_only_translated"] = st.session_state["only_translated_samples"]


def set_sample_text(text, dialect_key=None):
    st.session_state["user_text"] = text
    st.session_state["_studio_user_text"] = text
    if dialect_key:
        st.session_state["selected_dialect_key"] = dialect_key
        st.session_state["_studio_dialect_key"] = dialect_key


def on_dialect_chip_click(dialect_key):
    current = st.session_state.get("user_text", "")
    picked = pick_sample_for_dialect(
        dialect_key,
        exclude_text=current,
        translated_only=st.session_state.get("only_translated_samples", False),
    )
    st.session_state["selected_dialect_key"] = dialect_key
    st.session_state["more_dropdown_choice"] = MORE_DROPDOWN_PLACEHOLDER
    st.session_state["user_text"] = picked
    _sync_studio_backup()


def on_dropdown_select():
    selected = st.session_state.get("more_dropdown_choice")
    if selected and selected in DIALECT_CATALOG:
        current = st.session_state.get("user_text", "")
        picked = pick_sample_for_dialect(
            selected,
            exclude_text=current,
            translated_only=st.session_state.get("only_translated_samples", False),
        )
        st.session_state["selected_dialect_key"] = selected
        st.session_state["user_text"] = picked
        _sync_studio_backup()


def on_same_dialect_next():
    dialect_key = st.session_state.get("selected_dialect_key", "চাটগাঁইয়া")
    current = st.session_state.get("user_text", "")
    st.session_state["user_text"] = pick_sample_for_dialect(
        dialect_key,
        exclude_text=current,
        translated_only=st.session_state.get("only_translated_samples", False),
    )
    _sync_studio_backup()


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
    _sync_studio_backup()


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
        _sync_studio_backup()


@st.dialog("📥 ব্যাচ CSV ডাউনলোড নিশ্চিতকরণ")
def _open_batch_csv_dialog(batch_df: pd.DataFrame, sentence_count: int, dialect_summary: str) -> None:
    """Confirm before downloading batch translation results CSV."""
    csv_bytes = batch_df.to_csv(index=False).encode("utf-8-sig")
    size_kb = max(1.0, len(csv_bytes) / 1024.0)
    size_str = f"{size_kb / 1024.0:.2f} MB" if size_kb >= 1024.0 else f"{size_kb:.0f} KB"

    st.markdown(
        f'<div class="dlg-summary-card">'
        f'<div class="dlg-top-strip"></div>'
        f'<div class="dlg-body">'
        f'<div class="dlg-question">আপনি কি ব্যাচ অনুবাদের CSV ফাইলটি ডাউনলোড করতে চান?</div>'
        f'<div class="dlg-pills">'
        f'<span class="dlg-pill dlg-pill-blue">⚡ {to_bn(sentence_count)}টি বাক্য</span>'
        f'<span class="dlg-pill dlg-pill-green">🗣️ {html.escape(dialect_summary)}</span>'
        f'<span class="dlg-pill dlg-pill-amber">💾 ~{to_bn(size_str)}</span>'
        f'</div>'
        f'<div class="dlg-filename">📄 ফাইল: <code>bangladialect_batch_results.csv</code></div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    d1, d2 = st.columns([1.45, 1.0], gap="small")
    with d1:
        st.download_button(
            "⬇️ হ্যাঁ, ডাউনলোড করুন",
            data=csv_bytes,
            file_name="bangladialect_batch_results.csv",
            mime="text/csv",
            key="dlg_batch_confirm_dl",
            type="primary",
            width="stretch",
        )
    with d2:
        if st.button("✕ বাতিল করুন", key="dlg_batch_cancel_dl", width="stretch"):
            st.rerun()


def _render_input_pane(line_count: int, word_count: int, compact: bool = False) -> str:
    """Render the dialect input pane cleanly for side-by-side single mode or full-width batch mode."""
    title_label = "আঞ্চলিক ভাষা (ব্যাচ ইনপুট)" if compact else "আঞ্চলিক ভাষা"
    st.markdown(
        f'<div class="pane-header">'
        f'<span class="pane-title">{title_label}</span>'
        f'{split_badge_html(f"{to_bn(line_count)} বাক্য", f"{to_bn(word_count)} শব্দ", tone="blue", compact=True)}'
        f'</div>',
        unsafe_allow_html=True,
    )
    current_input = st.text_area(
        label="Input Area",
        label_visibility="collapsed",
        key="user_text",
        on_change=_sync_studio_backup,
        height=158 if compact else 295,
        placeholder="আঞ্চলিক বাক্য লিখুন (প্রতি লাইনে ১টি)...",
    )
    act1, act2 = st.columns([3.4 if compact else 3.0, 1.0], gap="small")
    go_label = "✨ সব বাক্য শনাক্ত ও রূপান্তর করুন" if compact else "✨ শনাক্ত ও রূপান্তর করুন"
    with act1:
        st.button(go_label, key="btn_translate_go", type="primary", width="stretch")
    with act2:
        st.button("✕ মুছুন", key="btn_clear", on_click=set_sample_text, args=("",), width="stretch")
    return current_input


def _build_rag_ref_html(rag_exemplars: list[dict], rag_mode: str, compact: bool = False) -> str:
    """Render honest Vanilla RAG nearest-exemplar reference block."""
    if not rag_exemplars:
        return ""
    mode_lbl = "Routed" if rag_mode == "routed" else "Unrouted"
    items_to_show = rag_exemplars[:1] if compact else rag_exemplars[:2]
    rows = []
    for ex in items_to_show:
        sim_bn = to_bn(f"{ex['similarity'] * 100:.0f}")
        ex_name = DIALECT_INFO.get(ex["dialect"], {}).get("name", ex["dialect"])
        rows.append(
            f'<div class="rag-ref-item">'
            f'<span class="rag-ref-src">“{html.escape(ex["dialect_text"])}”</span> '
            f'<span class="rag-ref-tgt">→ {html.escape(ex["standard_bangla"])}</span> '
            f'<span class="cue-score">{html.escape(ex_name)} · {sim_bn}%</span>'
            f'</div>'
        )
    return (
        f'<div class="rag-ref-box">'
        f'<div class="rag-ref-head">'
        f'<span class="rag-ref-title">🔍 RAG নিকটতম উদাহরণ</span>'
        f'{split_badge_html("মোড", mode_lbl, tone="indigo", compact=True)}'
        f'</div>'
        f'{"".join(rows)}'
        f'</div>'
    )


def _render_single_output(res: dict) -> None:
    """Render single-sentence identification, translation, RAG exemplars, cues, and TTS."""
    info = res["info"]
    confidence = res["confidence"]
    std_text = res["standard_translation"]
    en_text = res["english_translation"]
    src_kind = res["translation_source"]
    rag_sim = res.get("rag_similarity")

    if std_text:
        trans_escaped = html.escape(std_text)
        if src_kind == "lexicon":
            note_html = '<div class="translation-note">শব্দভিত্তিক নর্মালাইজেশন (অফলাইন Lexicon ফলব্যাক)</div>'
        elif src_kind == "rag_direct" and rag_sim is not None:
            note_html = f'<div class="translation-note">প্যারালাল কর্পাস থেকে উচ্চ-সাদৃশ্য RAG ম্যাচ ({to_bn(f"{rag_sim:.0f}")}%)</div>'
        else:
            note_html = ""
    else:
        trans_escaped = html.escape(res["query"])
        note_html = '<div class="translation-note">উপভাষা সফলভাবে শনাক্ত হয়েছে — নিচে RAG নিকটতম উদাহরণ দেখুন।</div>'

    en_row = f'<div class="trans-en-text">{html.escape(str(en_text))}</div>' if en_text else ""

    src_label_map = {
        "catalog": "যাচাইকৃত নমুনা",
        "parallel_exact": "প্যারালাল কর্পাস",
        "rag_direct": f"RAG মিল ({to_bn(f'{rag_sim:.0f}')}%)" if rag_sim is not None else "RAG মিল",
        "lexicon": "শব্দভিত্তিক রূপান্তর",
        "standard_identity": "প্রমিত বাংলা",
        "none": "শনাক্তকরণ মোড",
    }
    src_badge = split_badge_html("উৎস", src_label_map.get(src_kind, "বিশ্লেষণ"), tone="indigo", compact=True)

    rag_block = ""
    if src_kind not in ("catalog", "parallel_exact", "standard_identity") and res.get("rag_exemplars"):
        rag_block = _build_rag_ref_html(res["rag_exemplars"], res.get("rag_mode", "unrouted"), compact=False)

    cues = res.get("cues", [])
    if cues:
        cue_chips = "".join(
            f'<span class="cue-chip cue-chip-{idx % 4}">{html.escape(w)} '
            f'<span class="cue-score">+{to_bn(f"{s:.1f}")}</span></span>'
            for idx, (w, s) in enumerate(cues)
        )
        cue_block = f'<div class="cue-wrap"><span class="cue-label">🔍 সূচক শব্দ:</span>{cue_chips}</div>'
    else:
        cue_block = ""

    top3_rows = "".join(
        f'<div class="prob-row {"prob-row-top" if idx == 0 else ""}">'
        f'<span>{html.escape(tp["name"])}</span>'
        f'<div class="prob-track"><div class="prob-fill" style="width:{max(2.0, min(100.0, tp["confidence"])):.1f}%;"></div></div>'
        f'<span class="prob-pct">{to_bn(format(tp["confidence"], ".1f"))}%</span>'
        f'</div>'
        for idx, tp in enumerate(res["top_predictions"])
    )

    card_html = (
        f'<div class="master-output-card">'
        f'<div class="output-top-strip"></div>'
        f'<div class="output-meta-bar">'
        f'<div class="dialect-title-large"><span class="dialect-pin">📍</span><span>{html.escape(info["name"])}</span>{split_badge_html("অঞ্চল", info["region"], tone="blue", compact=True)}</div>'
        f'{confidence_badge_html(confidence)}'
        f'</div>'
        f'<div class="master-card-body">'
        f'<div class="translation-body">'
        f'<div class="trans-header-row"><span class="trans-sub-label">✨ প্রমিত বাংলা</span>{src_badge}</div>'
        f'<div class="trans-main-text">{trans_escaped}</div>'
        f'{en_row}'
        f'{note_html}'
        f'</div>'
        f'{rag_block}'
        f'{cue_block}'
        f'<div class="prob-breakdown">'
        f'<div class="prob-title">📊 সম্ভাব্য উপভাষার অনুপাত</div>'
        f'{top3_rows}'
        f'</div>'
        f'</div>'
        f'</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)

    copy_payload = std_text or res["query"]
    tts_source_key = f"{res['query']}||{copy_payload}||{en_text or ''}"
    if en_text:
        a1, a2, a3 = st.columns([1.3, 1.0, 1.0], gap="small")
    else:
        a1, a2 = st.columns([1.5, 1.0], gap="small")
        a3 = None
    just_triggered_tts = False
    with a1:
        if st.button("📋 অনুবাদ কপি", key="copy_btn", width="stretch"):
            _trigger_clipboard_copy(copy_payload, "প্রমিত অনুবাদ ক্লিপবোর্ডে কপি করা হয়েছে")
    with a2:
        if st.button("🔊 বাংলা", key="tts_btn_bn", width="stretch"):
            _trigger_tts_speech(copy_payload, "bn-BD", tts_source_key, "বাংলা ভয়েস")
            just_triggered_tts = True
    if a3 is not None:
        with a3:
            if st.button("🔊 English", key="tts_btn_en", width="stretch"):
                _trigger_tts_speech(str(en_text), "en-US", tts_source_key, "English Voice")
                just_triggered_tts = True

    tts_state = st.session_state.get("_tts_audio")
    if tts_state and tts_state.get("source_key") == tts_source_key and tts_state.get("bytes"):
        st.audio(tts_state["bytes"], format="audio/mp3", autoplay=just_triggered_tts)


def _render_batch_output(results: list[dict], live_acc_bn: str) -> None:
    """Render multi-sentence batch analysis in a full-width 2-column comparison grid."""
    st.markdown(
        f'<div class="pane-header">'
        f'<span class="pane-title">শনাক্তকরণ ও অনুবাদ (ব্যাচ ফলাফল)</span>'
        f'{split_badge_html("⚡ লাইভ", f"{live_acc_bn}%", tone="emerald", compact=True)}'
        f'</div>',
        unsafe_allow_html=True,
    )
    unique_dialects = list(dict.fromkeys(r["info"]["name"] for r in results))
    dialect_tags_html = "".join(
        f'<span class="batch-dialect-tag batch-tag-{i % 5}">{html.escape(d)}</span>'
        for i, d in enumerate(unique_dialects)
    )
    avg_conf = sum(r["confidence"] for r in results) / len(results)

    rows_html = []
    all_outputs = []
    for idx, res in enumerate(results, start=1):
        info = res["info"]
        q_esc = html.escape(res["query"])
        std_text = res["standard_translation"]
        en_text = res["english_translation"]
        en_line = f'<div class="batch-en">{html.escape(str(en_text))}</div>' if en_text else ""

        if std_text:
            src_kind = res["translation_source"]
            if src_kind == "lexicon":
                tgt_lbl = "✨ প্রমিত বাংলা (শব্দভিত্তিক)"
            elif src_kind == "rag_direct" and res.get("rag_similarity") is not None:
                rag_sim_bn = to_bn(f"{res['rag_similarity']:.0f}")
                tgt_lbl = f"🔍 RAG প্রমিত বাংলা ({rag_sim_bn}%)"
            else:
                tgt_lbl = "✨ প্রমিত বাংলা"
            tgt_block = (
                f'<div class="batch-tgt-box">'
                f'<div class="batch-tgt-label">{tgt_lbl}</div>'
                f'<div class="batch-tgt">{html.escape(std_text)}</div>'
                f'{en_line}'
                f'</div>'
            )
            all_outputs.append(std_text)
        elif res.get("rag_exemplars"):
            tgt_block = _build_rag_ref_html(res["rag_exemplars"], res.get("rag_mode", "unrouted"), compact=True)
            all_outputs.append(res["query"])
        else:
            tgt_block = '<div class="batch-detected-clean">✓ উপভাষা শনাক্ত সম্পন্ন</div>'
            all_outputs.append(res["query"])

        cidx = (idx - 1) % 5
        rows_html.append(
            f'<div class="batch-row batch-row-{cidx}">'
            f'<div>'
            f'<div class="batch-row-top">'
            f'<div class="batch-row-left">'
            f'<span class="batch-num batch-num-{cidx}">{to_bn(f"{idx:02d}")}</span>'
            f'<span class="batch-dialect">{html.escape(info["name"])}</span>'
            f'<span class="batch-region">{html.escape(info["region"])}</span>'
            f'</div>'
            f'{confidence_badge_html(res["confidence"])}'
            f'</div>'
            f'<div class="batch-src">“{q_esc}”</div>'
            f'</div>'
            f'{tgt_block}'
            f'</div>'
        )

    avg_conf_bn = to_bn(f"{avg_conf:.1f}")
    shell_html = (
        f'<div class="batch-shell">'
        f'<div class="output-top-strip"></div>'
        f'<div class="batch-shell-header">'
        f'<div class="batch-header-top">'
        f'<span class="batch-shell-title">⚡ {to_bn(len(results))}টি বাক্য বিশ্লেষিত</span>'
        f'{split_badge_html("গড় নিশ্চয়তা", f"{avg_conf_bn}%", tone="indigo")}'
        f'</div>'
        f'<div class="batch-shell-sub">{dialect_tags_html}</div>'
        f'</div>'
        f'<div class="batch-rows-wrap">{"".join(rows_html)}</div>'
        f'</div>'
    )
    st.markdown(shell_html, unsafe_allow_html=True)

    batch_df = pd.DataFrame([
        {
            "source_text": r["query"],
            "detected_dialect": r["info"]["name"],
            "dialect_code": r["top_class"],
            "confidence_pct": round(r["confidence"], 2),
            "standard_bangla": r["standard_translation"] or "",
            "english": r["english_translation"] or "",
            "source": r["translation_source"],
        }
        for r in results
    ])
    b_act1, b_act2 = st.columns([1.2, 1.0], gap="small")
    with b_act1:
        if st.button("📋 সব অনুবাদ কপি", key="copy_batch_btn", width="stretch"):
            _trigger_clipboard_copy("\n".join(all_outputs), "সবগুলো অনুবাদ ক্লিপবোর্ডে কপি করা হয়েছে")
    with b_act2:
        if st.button("⬇️ CSV ডাউনলোড", key="btn_batch_csv_dlg", width="stretch"):
            _open_batch_csv_dialog(batch_df, len(results), " · ".join(unique_dialects))


def _render_analysis_pane(current_input: str, live_acc_bn: str, include_single_header: bool = True) -> None:
    """Run batch inference on input lines and render single, batch-grid, or empty output."""
    lines_to_analyze = [ln.strip() for ln in current_input.splitlines() if ln.strip()]
    if not lines_to_analyze or model is None:
        if include_single_header:
            st.markdown(
                f'<div class="pane-header">'
                f'<span class="pane-title">শনাক্তকরণ ও অনুবাদ</span>'
                f'{split_badge_html("⚡ লাইভ", f"{live_acc_bn}%", tone="emerald", compact=True)}'
                f'</div>',
                unsafe_allow_html=True,
            )
        st.markdown(
            '<div class="empty-state-card">'
            '<div class="empty-state-title">ইনপুট অপেক্ষমাণ</div>'
            '<div class="empty-state-desc">বামে বাক্য লিখুন বা ওপরে উপভাষা বেছে নিন।</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        return

    rag_mode = _rag_mode_key()
    _, probs_batch = predict_texts_with_probs(model, lines_to_analyze)
    results = [analyze_sentence(q, probs=pr, rag_mode=rag_mode) for q, pr in zip(lines_to_analyze, probs_batch)]
    if len(results) == 1:
        if include_single_header:
            st.markdown(
                f'<div class="pane-header">'
                f'<span class="pane-title">শনাক্তকরণ ও অনুবাদ</span>'
                f'{split_badge_html("⚡ লাইভ", f"{live_acc_bn}%", tone="emerald", compact=True)}'
                f'</div>',
                unsafe_allow_html=True,
            )
        _render_single_output(results[0])
    else:
        _render_batch_output(results, live_acc_bn)


def render_studio_view():
    """Render the interactive Dual-Pane Translator (single) & Full-Width Grid (batch) Studio."""
    if "selected_dialect_key" not in st.session_state:
        st.session_state["selected_dialect_key"] = st.session_state["_studio_dialect_key"]
    if "user_text" not in st.session_state:
        st.session_state["user_text"] = st.session_state["_studio_user_text"]
    if "only_translated_samples" not in st.session_state:
        st.session_state["only_translated_samples"] = st.session_state["_studio_only_translated"]

    active_dialect = st.session_state.get("selected_dialect_key", "চাটগাঁইয়া")
    active_pool_count = len(TEST_POOLS.get(active_dialect, []))

    with st.container(key="ed_soft_studio_controls"):
        st.markdown(
            f'<div class="section-meta-bar">'
            f'<span class="section-meta-label">উপভাষা</span>'
            f'{split_badge_html(active_dialect, f"{to_bn(active_pool_count)}+", tone="emerald")}'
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
        if "more_dropdown_choice" not in st.session_state:
            st.session_state["more_dropdown_choice"] = (
                active_dialect if active_dialect not in TOP_5_KEYS else MORE_DROPDOWN_PLACEHOLDER
            )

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
                "✨ নতুন বাক্য",
                key="btn_same_next",
                help=f"নির্বাচিত উপভাষা ({active_dialect})-এর আরেকটি Test বাক্য আনুন",
                on_click=on_same_dialect_next,
                width="stretch",
            )

        with col_rand:
            st.button(
                "🔀 যেকোনো জেলা",
                key="btn_shuffle",
                help="১৩টি জেলার যেকোনো একটি থেকে নতুন Test বাক্য আনুন",
                on_click=on_random_shuffle,
                width="stretch",
            )

        with col_pop:
            with st.popover("⚡ ব্যাচ মোড", width="stretch"):
                st.markdown('<div class="pop-sec-head">⚡ একসাথে ৫টি বাক্য লোড</div>', unsafe_allow_html=True)
                p_c1, p_c2 = st.columns(2, gap="small")
                with p_c1:
                    st.button(
                        f"{active_dialect} (৫টি)",
                        key="btn_same_5",
                        on_click=on_load_multi_batch,
                        kwargs={"same_dialect": True, "count": 5},
                        width="stretch",
                    )
                with p_c2:
                    st.button(
                        "৫ জেলা (৫টি)",
                        key="btn_multi_load",
                        on_click=on_load_multi_batch,
                        kwargs={"same_dialect": False, "count": 5},
                        width="stretch",
                    )
                st.checkbox(
                    "শুধু পূর্ণ অনুবাদসহ বাক্য",
                    key="only_translated_samples",
                    on_change=_sync_studio_backup,
                    help="চালু থাকলে ডেমো/ব্যাচ বাটনে শুধু প্রমিত বাংলা অনুবাদসহ বাক্য লোড হবে",
                )
                st.markdown('<div class="pop-divider"></div>', unsafe_allow_html=True)
                st.markdown('<div class="pop-sec-head">🔍 RAG রিট্রিভার মোড</div>', unsafe_allow_html=True)
                _rag_opts = ["Unrouted (সেরা অনুবাদ)", "Routed (একই উপভাষা)"]
                if st.session_state.get("rag_mode_choice") not in _rag_opts:
                    st.session_state["rag_mode_choice"] = (
                        _rag_opts[1]
                        if str(st.session_state.get("rag_mode_choice", "")).startswith("Routed")
                        else _rag_opts[0]
                    )
                st.radio(
                    "RAG রিট্রিভার মোড",
                    options=_rag_opts,
                    key="rag_mode_choice",
                    horizontal=True,
                    label_visibility="collapsed",
                    help="Unrouted ক্রস-ডায়ালেক্ট প্রমিত অনুবাদ খোঁজে; Routed একই উপভাষা থেকে উদাহরণ খোঁজে",
                )
                st.markdown('<div class="pop-divider"></div>', unsafe_allow_html=True)
                st.markdown('<div class="pop-sec-head">📁 ফাইল আপলোড (.txt / .csv · সর্বোচ্চ ৫০)</div>', unsafe_allow_html=True)
                uploaded_batch = st.file_uploader(
                    "ব্যাচ ফাইল আপলোড",
                    type=["txt", "csv"],
                    key="batch_file_uploader",
                    label_visibility="collapsed",
                )
                if uploaded_batch is not None:
                    up_lines = _extract_lines_from_upload(uploaded_batch, max_lines=50)
                    if up_lines:
                        if st.button(
                            f"📥 {to_bn(len(up_lines))}টি বাক্য লোড করুন",
                            key="btn_load_uploaded_batch",
                            width="stretch",
                        ):
                            st.session_state["user_text"] = "\n".join(up_lines)
                            _sync_studio_backup()
                            st.toast(f"ফাইল থেকে {to_bn(len(up_lines))}টি বাক্য লোড হয়েছে")
                            st.rerun()
                    else:
                        st.warning("ফাইলে কোনো পাঠযোগ্য বাক্য পাওয়া যায়নি।")

    raw_text = st.session_state.get("user_text", "").strip()
    input_lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    line_count = len(input_lines)
    word_count = len(raw_text.split()) if raw_text else 0
    live_acc_bn = to_bn(f"{LIVE_MODEL_INFO['accuracy']:.2f}")
    is_batch_mode = line_count >= 2

    if is_batch_mode:
        # Option 1 Layout (Batch): Full-Width Compact Input + Full-Width 2-Column Comparison Grid
        with st.container(key="ed_soft_batch_input"):
            current_input = _render_input_pane(line_count, word_count, compact=True)
        _render_analysis_pane(current_input, live_acc_bn, include_single_header=True)
    else:
        # Option 1 Layout (Single): Balanced Side-by-Side Translator
        col_input, col_output = st.columns([1, 1], gap="large")
        with col_input:
            current_input = _render_input_pane(line_count, word_count, compact=False)
        with col_output:
            _render_analysis_pane(current_input, live_acc_bn, include_single_header=True)


# --- 1. Brand Masthead ---
h_left, h_right = st.columns([8.2, 1.8], vertical_alignment="center")
with h_left:
    st.markdown(
        '<div class="brand-wrap">'
        '<div class="brand-identity">'
        '<span class="bd-pill">BD</span>'
        f'<span class="brand-headline">BanglaDialect</span>'
        f'{split_badge_html("NLP", "BanglaLRL-Master", tone="indigo", compact=True)}'
        '</div>'
        '<div class="brand-subtext">আঞ্চলিক উপভাষা শনাক্তকরণ ও প্রমিত রূপান্তর · ১৩টি ভাষা</div>'
        '</div>',
        unsafe_allow_html=True,
    )

with h_right:
    if st.button(THEME_LABEL, key="theme_toggle_btn", width="stretch"):
        st.session_state.theme_mode = "light" if is_dark else "dark"
        st.rerun()

st.markdown('<div class="brand-divider"></div>', unsafe_allow_html=True)

# --- 2. Top Navigation ---
_NAV_MIGRATE = {
    "✨ অনুবাদ স্টুডিও": NAV_STUDIO,
    "🗂️ ডেটাসেট (৭৩.৮k+)": NAV_EXPLORER,
    "📊 মডেল ও মেট্রিক্স (৮৫.২৮%)": NAV_ANALYTICS,
}
if st.session_state.get("main_nav_view") in _NAV_MIGRATE:
    st.session_state["main_nav_view"] = _NAV_MIGRATE[st.session_state["main_nav_view"]]
elif st.session_state.get("main_nav_view") not in (NAV_STUDIO, NAV_EXPLORER, NAV_ANALYTICS):
    st.session_state["main_nav_view"] = NAV_STUDIO

active_view = st.segmented_control(
    "নেভিগেশন",
    options=[NAV_STUDIO, NAV_EXPLORER, NAV_ANALYTICS],
    required=True,
    key="main_nav_view",
    label_visibility="collapsed",
    width="stretch",
)
if not active_view:
    active_view = NAV_STUDIO

if active_view == NAV_STUDIO:
    render_studio_view()
elif active_view == NAV_EXPLORER:
    render_dataset_explorer(df_cls, df_parallel, APP_DIR, t)
else:
    render_model_analytics(APP_DIR, t)

# --- 3. Footer ---
st.markdown(
    f'<div class="footer-bar">'
    f'Design and Developed by <span style="font-weight:700; color:{t["TEXT_MAIN"]};">Ohi</span>'
    f'</div>',
    unsafe_allow_html=True,
)
