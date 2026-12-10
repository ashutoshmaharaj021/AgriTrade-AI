import os
import html
import tempfile
from decimal import Decimal, InvalidOperation

import altair as alt

import pandas as pd
import streamlit as st

from backend.quote_service import process_quotation, process_text_quotation
from backend.quote_parser import ExtractedQuote
from backend.quotation_offer_service import quotation_to_offer
from backend.data_models import OfferInput, SourceReference
from backend.decision_service import compare_all_offers
from backend.offer_repository import initialize_database, load_offers, save_offer, delete_offer, clear_all_offers


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AgriTrade AI | Smart Selling Decisions",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# CUSTOM STYLING  (KisanDeals-inspired design system)
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root {
        --g: #1F7A35;
        --g-dark: #17621F;
        --g-deep: #145A1E;
        --g-soft: #E8F4E5;
        --g-tint: #F1F8EE;
        --bg: #F6F8F5;
        --paper: #FFFFFF;
        --ink: #1F2A21;
        --muted: #6B776D;
        --line: #E4E9E1;
        --orange: #C2410C;
        --orange-bg: #FFF6DD;
        --orange-line: #F6C770;
        --orange-icon: #EF6C12;
    }

    html, body, [class*="css"], .stApp, button, input, textarea, select {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background: var(--bg) !important;
        color: var(--ink) !important;
        overflow-x: clip;
    }

    /* Full-width coloured bands. The colour lives on a ::before layer that
       stretches to the viewport edges behind the content, so the content
       itself keeps its normal width inside the centered page container. */
    .st-key-topnav, .st-key-hero, .kd-crumb, .kd-footer {
        position: relative;
        isolation: isolate;
    }
    .st-key-topnav::before, .st-key-hero::before, .kd-crumb::before, .kd-footer::before {
        content: "";
        position: absolute;
        top: 0; bottom: 0;
        left: 50%; width: 100vw;
        margin-left: -50vw;
        z-index: -1;
    }

    /* Remove Streamlit chrome and sidebar (navigation is the top bar) */
    [data-testid="stHeader"], [data-testid="stToolbar"], footer,
    [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] { display: none !important; }

    .block-container {
        max-width: 1180px !important;
        padding: 0 20px 60px !important;
    }

    /* ---------------- TOP NAVBAR ---------------- */
    .st-key-topnav {
        position: sticky; top: 0; z-index: 999;
        padding: 10px 0;
    }
    .st-key-topnav::before {
        background: rgba(255,255,255,.97);
        border-bottom: 1px solid var(--line);
        box-shadow: 0 2px 10px rgba(30,60,35,.05);
    }
    .st-key-topnav [data-testid="stHorizontalBlock"] { align-items: center; gap: .5rem; }
    .kd-logo { color: var(--g); font-size: 21px; font-weight: 800; letter-spacing: -.4px; white-space: nowrap; }
    .kd-logo span { color: var(--ink); font-weight: 700; }

    /* Nav links: plain text buttons; the active page gets the "_on" key suffix */
    .st-key-topnav [class*="st-key-navlink_"] button {
        background: transparent !important; border: none !important; box-shadow: none !important;
        border-radius: 8px !important; min-height: 38px; padding: 6px 12px;
        color: #2B352D !important; font-size: 14px !important; font-weight: 600 !important;
        white-space: nowrap;
    }
    .st-key-topnav [class*="st-key-navlink_"] button:hover { background: var(--g-tint) !important; color: var(--g) !important; }
    .st-key-topnav [class*="st-key-navlink_"][class*="_on"] button {
        background: var(--g-soft) !important; color: var(--g) !important; font-weight: 700 !important;
        box-shadow: inset 0 -2.5px 0 var(--g) !important; border-radius: 8px 8px 0 0 !important;
    }

    /* ---------------- BUTTONS (pill style) ---------------- */
    div.stButton > button, div[data-testid="stFormSubmitButton"] button {
        border-radius: 999px !important; font-weight: 700 !important; font-size: 13.5px !important;
        min-height: 40px; padding: 6px 20px; transition: all .15s;
    }
    div.stButton > button[kind="secondary"], [data-testid="stBaseButton-secondary"] {
        background: #FFFFFF !important; color: var(--g) !important;
        border: 1.5px solid var(--g) !important;
    }
    div.stButton > button[kind="secondary"]:hover, [data-testid="stBaseButton-secondary"]:hover {
        background: var(--g-tint) !important; color: var(--g-dark) !important;
    }
    div.stButton > button[kind="primary"], [data-testid="stBaseButton-primary"],
    div[data-testid="stFormSubmitButton"] button, [data-testid="stBaseButton-primaryFormSubmit"] {
        background: linear-gradient(180deg, #2A8A40 0%, #1A6B2C 100%) !important;
        color: #FFFFFF !important; border: 1px solid #17621F !important;
        box-shadow: 0 4px 12px rgba(31,122,53,.28);
    }
    div.stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover,
    div[data-testid="stFormSubmitButton"] button:hover {
        background: linear-gradient(180deg, #23793A 0%, #145A1E 100%) !important;
        box-shadow: 0 6px 16px rgba(31,122,53,.35);
    }
    div.stButton > button p, div[data-testid="stFormSubmitButton"] button p { color: inherit !important; }

    /* ---------------- BREADCRUMB + TITLES ---------------- */
    .kd-crumb {
        margin: 0 0 18px; padding: 12px 0; font-size: 13px; color: var(--muted);
    }
    .kd-crumb::before {
        background: linear-gradient(90deg, #EAF5E7, #F6FAF4);
        border-bottom: 1px solid var(--line);
    }
    .kd-crumb b { color: var(--g); font-weight: 700; }
    .kd-crumb .sep { margin: 0 8px; color: #A5B3A6; }
    .kd-page-title { color: var(--g-deep); font-size: 30px; font-weight: 800; letter-spacing: -.5px; margin: 4px 0 4px; }
    .kd-page-sub { color: var(--muted); font-size: 14px; margin-bottom: 20px; }

    .kd-section { margin: 34px 0 14px; }
    .kd-section-title { display: inline-flex; align-items: center; gap: 8px; color: var(--ink);
        font-size: 17px; font-weight: 800; padding-bottom: 8px; position: relative; }
    .kd-section-title .ic { color: var(--g); }
    .kd-section-title:after { content: ''; position: absolute; left: 0; bottom: 0; width: 34px; height: 3px;
        background: var(--g); border-radius: 3px; }
    .kd-center-title { text-align: center; margin: 40px 0 6px; }
    .kd-center-title .kd-section-title:after { left: 50%; transform: translateX(-50%); }
    .kd-center-sub { text-align: center; color: var(--muted); font-size: 13.5px; margin-bottom: 20px; }

    /* ---------------- HERO ---------------- */
    .st-key-hero {
        margin: 0 0 8px; padding: 46px 0 34px;
        text-align: center;
    }
    .st-key-hero::before {
        background: linear-gradient(180deg, #E4F2E0 0%, #F3FAF0 100%);
        border-radius: 0 0 22px 22px;
        box-shadow: inset 0 -1px 0 var(--line);
    }
    .kd-hero-title { color: var(--g-dark); font-size: 40px; font-weight: 800; letter-spacing: -1px; margin: 0 0 12px; line-height: 1.15; }
    .kd-hero-sub { color: #4A564C; font-size: 16px; line-height: 1.6; max-width: 640px; margin: 0 auto 22px; }
    .st-key-hero div.stButton > button { min-height: 44px; font-size: 14px !important; }

    /* ---------------- QUICK SERVICE TILES ---------------- */
    .st-key-qs div.stButton > button {
        width: 100%; height: 76px; background: #FFFFFF !important; color: var(--ink) !important;
        border: 1px solid var(--line) !important; border-radius: 14px !important;
        box-shadow: 0 3px 10px rgba(30,60,35,.06) !important; font-size: 13px !important;
    }
    .st-key-qs div.stButton > button:hover { transform: translateY(-2px); border-color: var(--g) !important; }

    /* ---------------- CARDS ---------------- */
    .kd-card {
        background: #FFFFFF; border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px;
        box-shadow: 0 2px 8px rgba(30,60,35,.05); margin-bottom: 14px;
    }
    .kd-card-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .kd-card-name { font-size: 14px; font-weight: 700; color: var(--ink); overflow-wrap: anywhere; }
    .kd-price { color: var(--g); font-size: 24px; font-weight: 800; margin-top: 6px; }
    .kd-price small { color: var(--muted); font-size: 12px; font-weight: 500; }
    .kd-meta { color: #4F5B51; font-size: 12px; margin-top: 4px; }
    .kd-loc { color: var(--muted); font-size: 11.5px; margin-top: 6px; }
    .kd-loc:before { content: '📍'; font-size: 10px; margin-right: 4px; }
    .kd-chip { display: inline-block; padding: 2px 9px; border-radius: 20px; font-size: 11px; font-weight: 700;
        background: var(--g-soft); color: var(--g); white-space: nowrap; }
    .kd-chip.red { background: #FDE8E8; color: #C62828; }

    .kd-stat { border-radius: 12px; padding: 16px 12px; text-align: center; border: 1px solid var(--line);
        box-shadow: 0 2px 8px rgba(30,60,35,.05); min-height: 86px; }
    .kd-stat b { display: block; font-size: 22px; font-weight: 800; overflow-wrap: anywhere; }
    .kd-stat span { font-size: 11px; color: #5C685E; }
    .kd-stat.gray { background: #F4F6F8; } .kd-stat.gray b { color: #1F2A21; }
    .kd-stat.purple { background: #F5E8FA; } .kd-stat.purple b { color: #7B1FA2; }
    .kd-stat.blue { background: #E4F1FD; } .kd-stat.blue b { color: #1565C0; }
    .kd-stat.yellow { background: #FFF5D6; } .kd-stat.yellow b { color: #B45309; }

    /* Premium banners */
    .kd-premium {
        background: linear-gradient(90deg, #EAF6E6, #F4FBF1); border: 1px solid #CFE6C9;
        border-left: 4px solid var(--g); border-radius: 12px; padding: 18px 20px; margin: 10px 0 14px;
        display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
    }
    .kd-premium.orange { background: var(--orange-bg); border-color: var(--orange-line); border-left-color: var(--orange-icon); }
    .kd-premium .icon { width: 44px; height: 44px; border-radius: 50%; background: var(--g); color: #fff;
        display: grid; place-items: center; font-size: 20px; flex-shrink: 0; }
    .kd-premium.orange .icon { background: var(--orange-icon); }
    .kd-badge { display: inline-block; background: #FDE68A; color: #92400E; font-size: 9.5px; font-weight: 800;
        letter-spacing: .5px; padding: 2px 8px; border-radius: 6px; margin-bottom: 4px; }
    .kd-premium h4 { margin: 2px 0 3px; font-size: 17px; font-weight: 800; color: var(--ink); }
    .kd-premium p { margin: 0; color: #4F5B51; font-size: 13px; }
    .kd-pills { margin-top: 10px; display: flex; gap: 8px; flex-wrap: wrap; }
    .kd-pill { background: #fff; border: 1px solid #CFE0CB; border-radius: 20px; padding: 4px 12px;
        font-size: 11.5px; font-weight: 600; color: var(--g-dark); }
    .kd-premium.orange .kd-pill { border-color: var(--orange-line); color: var(--orange); }

    .kd-feature { background: var(--g-tint); border: 1px solid #CFE6C9; border-left: 4px solid var(--g);
        border-radius: 12px; padding: 20px 22px; height: 100%; margin-bottom: 14px; }
    .kd-feature.orange { background: var(--orange-bg); border-color: var(--orange-line); border-left-color: var(--orange-icon); }
    .kd-feature h4 { margin: 0 0 2px; font-size: 16px; font-weight: 800; color: var(--ink); }
    .kd-feature .sub { color: var(--g); font-size: 12px; margin-bottom: 12px; }
    .kd-feature.orange .sub { color: var(--orange-icon); }
    .kd-feature ul { list-style: none; padding: 0; margin: 0; }
    .kd-feature li { font-size: 13px; color: #34413A; padding: 4px 0 4px 24px; position: relative; }
    .kd-feature li:before { content: '✔'; position: absolute; left: 0; top: 4px; width: 16px; height: 16px;
        border-radius: 50%; background: var(--g); color: #fff; font-size: 9px; display: grid; place-items: center; }
    .kd-feature.orange li:before { background: var(--orange-icon); }

    .kd-empty { border: 1.5px dashed #BFD6B9; background: var(--g-tint); border-radius: 12px;
        padding: 22px; text-align: center; color: var(--muted); font-size: 13px; }
    .kd-empty b { display: block; color: var(--g-dark); font-size: 15px; margin-bottom: 4px; }

    .kd-panel { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 18px 20px;
        box-shadow: 0 2px 8px rgba(30,60,35,.05); margin-bottom: 14px; }
    .kd-step { background: #fff; border: 1px solid var(--line); border-top: 3px solid var(--g);
        border-radius: 10px; padding: 16px; height: 100%; box-shadow: 0 2px 8px rgba(30,60,35,.05); }
    .kd-step h4 { margin: 10px 0 4px; font-size: 15px; font-weight: 800; color: var(--ink); }
    .kd-step p { margin: 0; font-size: 12.5px; color: var(--muted); line-height: 1.55; }

    /* ---------------- TABLE (dark-green header) ---------------- */
    .kd-table-wrap { border-radius: 12px; overflow-x: auto; border: 1px solid var(--line);
        box-shadow: 0 3px 12px rgba(30,60,35,.07); background: #fff; margin: 8px 0 16px; }
    table.kd-table { width: 100%; border-collapse: collapse; font-size: 13px; }
    table.kd-table th { background: linear-gradient(180deg, #2A8A40, #1B6A2D); color: #fff; text-align: left;
        padding: 14px 14px; font-size: 12px; font-weight: 700; white-space: nowrap; }
    table.kd-table td { padding: 12px 14px; border-top: 1px solid #EEF2EC; color: #34413A; }
    table.kd-table tr:hover td { background: #FAFCF9; }
    table.kd-table td.first { color: var(--g); font-weight: 700; }
    table.kd-table td.strong { color: var(--ink); font-weight: 800; }
    table.kd-table td.num { text-align: right; }
    table.kd-table th.num { text-align: right; }

    /* ---------------- FORMS ---------------- */
    [data-testid="stWidgetLabel"] p {
        font-size: 11px !important; font-weight: 800 !important; letter-spacing: .6px;
        text-transform: uppercase; color: #4A564C !important;
    }
    [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea, [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stFileUploader"] section {
        background: #FFFFFF !important; color: var(--ink) !important;
        border: 1px solid #D5DDD1 !important; border-radius: 8px !important;
    }
    [data-testid="stTextInput"] input:focus, [data-testid="stNumberInput"] input:focus {
        border-color: var(--g) !important; box-shadow: 0 0 0 2px rgba(31,122,53,.15) !important;
    }
    div[data-testid="stForm"] {
        background: #FFFFFF; border: 1px solid var(--line); border-radius: 14px; padding: 22px;
        box-shadow: 0 3px 12px rgba(30,60,35,.06);
    }
    [data-testid="stMarkdownContainer"] h4, [data-testid="stMarkdownContainer"] h3 { color: var(--g-deep); font-weight: 800; }
    [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { color: var(--ink); }

    /* Tabs as segmented toggle (Market | Commodity look) */
    [data-baseweb="tab-list"] { background: #EEF2EC; border-radius: 12px; padding: 5px; gap: 4px; width: fit-content; }
    [data-baseweb="tab"] { border-radius: 9px !important; padding: 8px 20px !important; height: auto !important;
        background: transparent !important; }
    [data-baseweb="tab"] p { font-weight: 700; font-size: 13.5px; color: #4A564C !important; }
    [data-baseweb="tab"][aria-selected="true"] { background: linear-gradient(180deg, #2A8A40, #1B6A2D) !important;
        box-shadow: 0 3px 8px rgba(31,122,53,.3); }
    [data-baseweb="tab"][aria-selected="true"] p { color: #fff !important; }
    [data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none !important; }

    [data-testid="stAlert"] { border-radius: 10px; }
    hr { border-color: var(--line) !important; }

    .kd-footer { margin: 50px 0 -60px; padding: 26px 0;
        text-align: center; color: var(--muted); font-size: 12px; }
    .kd-footer::before { background: #fff; border-top: 1px solid var(--line); }
    .kd-footer b { color: var(--g); }

    @media (max-width: 768px) {
        .kd-hero-title { font-size: 28px; }
        .st-key-topnav [class*="st-key-navlink_"] button { padding: 6px 8px; font-size: 12.5px !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# DATABASE + SESSION STATE
# ============================================================

# Create database and offers table if they don't exist.
initialize_database()

# Load saved offers when a new Streamlit session starts.
if "offers" not in st.session_state:
    st.session_state.offers = load_offers()

if "extracted_quote" not in st.session_state:
    st.session_state.extracted_quote = None

if "comparison_result" not in st.session_state:
    st.session_state.comparison_result = None

if "page_nav" not in st.session_state:
    st.session_state.page_nav = "Dashboard"


# ============================================================
# HELPERS
# ============================================================

esc = html.escape


def go_to(destination):
    st.session_state.page_nav = destination

def next_offer_id(prefix):
    existing_ids = {
        str(offer.offer_id)
        for offer in st.session_state.offers
    }

    counter = 1

    while f"{prefix}_{counter}" in existing_ids:
        counter += 1

    return f"{prefix}_{counter}"

def optional_decimal(value):
    value = str(value).strip()
    if not value:
        return None
    try:
        result = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"Invalid numeric value: {value}")
    if not result.is_finite():
        raise ValueError("Please enter a finite numeric value.")
    return result


def unit_index(value, options):
    return options.index(value) if value in options else 0


def money(value):
    if value is None:
        return "—"
    try:
        return f"₹{Decimal(str(value)):,.2f}"
    except Exception:
        return f"₹{value}"


def rupee0(value):
    try:
        return f"₹{Decimal(str(value)):,.0f}"
    except Exception:
        return f"₹{value}"


def page_heading(page_name, title, subtitle):
    st.markdown(
        f'<div class="kd-crumb">🏠 <span class="sep">›</span> <b>{esc(page_name)}</b></div>'
        f'<div class="kd-page-title">{esc(title)}</div>'
        f'<div class="kd-page-sub">{esc(subtitle)}</div>',
        unsafe_allow_html=True,
    )


def section_title(icon, title, center=False, subtitle=""):
    wrapper = "kd-center-title" if center else "kd-section"
    out = (
        f'<div class="{wrapper}"><span class="kd-section-title">'
        f'<span class="ic">{icon}</span>{esc(title)}</span></div>'
    )
    if center and subtitle:
        out += f'<div class="kd-center-sub">{esc(subtitle)}</div>'
    st.markdown(out, unsafe_allow_html=True)


def html_table(headers, rows, num_cols=(), first_col=True, strong_cols=()):
    head = "".join(
        f'<th class="{"num" if i in num_cols else ""}">{esc(h)}</th>' for i, h in enumerate(headers)
    )
    body = ""
    for row in rows:
        cells = ""
        for i, cell in enumerate(row):
            classes = []
            if i == 0 and first_col:
                classes.append("first")
            if i in strong_cols:
                classes.append("strong")
            if i in num_cols:
                classes.append("num")
            cells += f'<td class="{" ".join(classes)}">{esc(str(cell))}</td>'
        body += f"<tr>{cells}</tr>"
    st.markdown(
        f'<div class="kd-table-wrap"><table class="kd-table"><thead><tr>{head}</tr></thead>'
        f"<tbody>{body}</tbody></table></div>",
        unsafe_allow_html=True,
    )


def offer_card(offer):
    distance = (
        f"{offer.distance_km} km away"
        if getattr(offer, "distance_km", None) not in (None, Decimal("0"), 0)
        else "Distance not specified"
    )
    grading = (
        f"Grading {offer.grading_deduction_percent}%"
        if offer.grading_deduction_percent is not None
        else "Grading unknown"
    )
    return (
        '<div class="kd-card">'
        f'<div class="kd-card-head"><span class="kd-card-name">{esc(str(offer.offer_name))}</span>'
        f'<span class="kd-chip">{esc(str(offer.crop))}</span></div>'
        f'<div class="kd-price">{rupee0(offer.price)} <small>/ {esc(str(offer.price_unit))}</small></div>'
        f'<div class="kd-meta">Qty {esc(str(offer.quantity))} {esc(str(offer.quantity_unit))} · {esc(grading)}</div>'
        f'<div class="kd-loc">{esc(distance)}</div>'
        "</div>"
    )


def stat_tile(value, label, tone):
    return f'<div class="kd-stat {tone}"><b>{esc(str(value))}</b><span>{esc(label)}</span></div>'


def offer_is_complete(result_offer):
    return result_offer.get("status") != "incomplete"


# ============================================================
# TOP NAVIGATION BAR
# ============================================================

PAGES = ["Dashboard", "Add Offers", "My Offers", "Compare & Decide", "About"]

page = st.session_state.page_nav

with st.container(key="topnav"):
    nav_cols = st.columns([1.8, 1.1, 1.25, 1.1, 1.9, 0.9, 0.3, 1.45, 1.2], gap="small")

    with nav_cols[0]:
        st.markdown('<div class="kd-logo">🌾 AgriTrade<span> AI</span></div>', unsafe_allow_html=True)

    for col, name in zip(nav_cols[1:6], PAGES):
        with col:
            suffix = "on" if name == page else "off"
            st.button(name, key=f"navlink_{PAGES.index(name)}_{suffix}",
                      use_container_width=True, on_click=go_to, args=(name,))

    with nav_cols[7]:
        st.button("＋ Add Offer", type="primary", key="nav_add", use_container_width=True,
                  on_click=go_to, args=("Add Offers",))
    with nav_cols[8]:
        st.button("Compare", key="nav_compare", use_container_width=True,
                  on_click=go_to, args=("Compare & Decide",))


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":
    total_offers = len(st.session_state.offers)
    result = st.session_state.comparison_result
    best_name = "Not analysed"
    best_amount = "—"
    incomplete_count = 0

    if result:
        incomplete_count = len(result.get("incomplete_offers", []))
        best = result.get("best_option")
        if best:
            best_name = best.get("offer_name", "Best available offer")
            best_amount = money(best.get("net_realisation"))

    # ---- Hero ----
    with st.container(key="hero"):
        st.markdown(
            '<div class="kd-hero-title">Compare Offers, Understand Deductions &amp; Sell Smarter</div>'
            '<div class="kd-hero-sub">Bring buyer quotations and mandi prices into one workspace — '
            "see the real value of every offer after known deductions.</div>",
            unsafe_allow_html=True,
        )
        _, h1, h2, _ = st.columns([3, 2, 2, 3], gap="small")
        with h1:
            st.button("📈  Compare Offers", type="primary", key="hero_compare", use_container_width=True,
                      on_click=go_to, args=("Compare & Decide",))
        with h2:
            st.button("＋  Add Offer", key="hero_add", use_container_width=True,
                      on_click=go_to, args=("Add Offers",))

    # ---- Quick services ----
    section_title("▦", "Quick Services")
    services = [
        ("📄", "Upload Quote", "Add Offers"),
        ("✍️", "Manual Entry", "Add Offers"),
        ("🧾", "My Offers", "My Offers"),
        ("⚖️", "Compare", "Compare & Decide"),
        ("🌱", "Dashboard", "Dashboard"),
        ("ℹ️", "About", "About"),
    ]
    with st.container(key="qs"):
        for col, (icon, label, dest) in zip(st.columns(6, gap="small"), services):
            with col:
                st.button(f"{icon}  {label}", key=f"qs_{label}", use_container_width=True,
                          on_click=go_to, args=(dest,))

    # ---- Overview tiles ----
    section_title("📊", "Workspace Overview")
    tiles = [
        (total_offers, "Offers Added", "gray"),
        (best_amount, best_name if best_amount != "—" else "Best Net Realisation", "purple"),
        (incomplete_count, "Incomplete Offers", "blue"),
        ("Active" if total_offers else "Ready", "Workspace Status", "yellow"),
    ]
    for col, (value, label, tone) in zip(st.columns(4, gap="medium"), tiles):
        with col:
            st.markdown(stat_tile(value, label, tone), unsafe_allow_html=True)

    # ---- Recent offers ----
    title_col, link_col = st.columns([6, 1])
    with title_col:
        section_title("📈", "Recent Selling Offers")
    with link_col:
        st.markdown('<div style="height:30px"></div>', unsafe_allow_html=True)
        st.button("View All", key="dash_all_offers", use_container_width=True,
                  on_click=go_to, args=("My Offers",))

    if st.session_state.offers:
        recent = list(reversed(st.session_state.offers[-8:]))
        for start in range(0, len(recent), 4):
            row = recent[start:start + 4]
            cols = st.columns(4, gap="medium")
            for col, offer in zip(cols, row):
                with col:
                    st.markdown(offer_card(offer), unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="kd-empty"><b>Your selling workspace is ready</b>'
            "No offers have been added yet. Upload a buyer quotation or enter a mandi offer manually.</div>",
            unsafe_allow_html=True,
        )
        st.write("")
        _, c, _ = st.columns([2, 2, 2])
        with c:
            st.button("＋ Add your first offer", type="primary", key="dash_first_offer",
                      use_container_width=True, on_click=go_to, args=("Add Offers",))

    # ---- Premium-style banner ----
    st.markdown(
        '<div class="kd-premium"><div class="icon">📈</div><div style="flex:1;min-width:240px">'
        '<span class="kd-badge">★ DECISION SUPPORT</span>'
        "<h4>Know where to sell for the best price</h4>"
        "<p>Net realisation after commission, transport, loading and grading — missing costs are flagged, never assumed.</p>"
        '<div class="kd-pills"><span class="kd-pill">Unit normalisation</span>'
        '<span class="kd-pill">Grading loss</span><span class="kd-pill">Missing-cost alerts</span>'
        '<span class="kd-pill">Ranked comparison</span></div></div></div>',
        unsafe_allow_html=True,
    )

    # ---- Feature panels ----
    section_title("⭐", "What AgriTrade AI Does", center=True,
                  subtitle="Decision-support tools built for farmers and FPOs")
    f1, f2 = st.columns(2, gap="medium")
    with f1:
        st.markdown(
            '<div class="kd-feature"><h4>📄 Quotation Intelligence</h4>'
            '<div class="sub">AI extraction · Human verification</div><ul>'
            "<li>Upload a buyer quotation image</li><li>AI reads buyer, crop, price and costs</li>"
            "<li>You verify every value before saving</li><li>Offers stay in your workspace</li></ul></div>",
            unsafe_allow_html=True,
        )
    with f2:
        st.markdown(
            '<div class="kd-feature orange"><h4>⚖️ Offer Comparison</h4>'
            '<div class="sub">Net realisation · Missing-info alerts</div><ul>'
            "<li>Compare any number of buyers and mandis</li><li>See gross, grading loss and deductions</li>"
            "<li>Incomplete offers are clearly flagged</li><li>Best option ranked on known costs</li></ul></div>",
            unsafe_allow_html=True,
        )


# ============================================================
# ADD OFFERS
# ============================================================

elif page == "Add Offers":
    page_heading(
        "Add Offers",
        "Add selling offers",
        "Upload a quotation for AI extraction or enter a mandi / buyer offer manually.",
    )

    tab_quote, tab_manual = st.tabs(["📄 Upload quotation", "✍️ Manual entry"])

    with tab_quote:
        st.markdown("#### AI quotation extraction")
        st.caption("Upload a clear image of a buyer quotation or receipt. Verify extracted values before adding the offer.")

        uploaded_quote = st.file_uploader(
            "Choose quotation image",
            type=["jpg", "jpeg", "png"],
            key="quotation_uploader",
        )

        if uploaded_quote is not None:
            preview_col, action_col = st.columns([1.15, 1])
            with preview_col:
                st.image(uploaded_quote, caption=uploaded_quote.name, use_container_width=True)
            with action_col:
                st.markdown("##### Document received")
                st.write(f"**File:** {uploaded_quote.name}")
                st.write(f"**Size:** {uploaded_quote.size / 1024:.1f} KB")
                if st.button("✨ Extract quotation details", type="primary", use_container_width=True):
                    temp_path = None
                    try:
                        with tempfile.NamedTemporaryFile(
                            delete=False,
                            suffix=os.path.splitext(uploaded_quote.name)[1],
                        ) as temp_file:
                            temp_file.write(uploaded_quote.getvalue())
                            temp_path = temp_file.name

                        with st.spinner("AI is reading the quotation..."):
                            quote = process_quotation(temp_path)
                            st.session_state.extracted_quote = quote.model_dump()
                        st.success("Extraction completed. Please verify every value below.")
                        st.rerun()
                    except Exception as error:
                        st.error(f"Quotation processing failed: {error}")
                    finally:
                        if temp_path and os.path.exists(temp_path):
                            os.remove(temp_path)

        st.markdown("---")
        st.markdown("#### Or paste quotation text")
        st.caption(
            "Paste the buyer's quotation, price bulletin, or offer details below. "
            "AI will extract the same fields as it does from an uploaded image."
        )

        quotation_text = st.text_area(
            "Quotation text",
            height=180,
            placeholder=(
                "Buyer: Sharma Traders\n"
                "Crop: Onion\n"
                "Price: Rs. 19 per kg\n"
                "Grading Deduction: 5%\n"
                "Commission: 2%\n"
                "Transport: Rs. 500\n"
                "Loading and Unloading: Rs. 200"
            ),
            key="quotation_text_input",
        )

        if st.button(
            "✨ Extract from text",
            type="primary",
            use_container_width=True,
            key="extract_text_quotation_button",
        ):
            if not quotation_text.strip():
                st.warning("Please paste the quotation text first.")
            else:
                try:
                    with st.spinner("AI is extracting quotation details..."):
                        quote = process_text_quotation(quotation_text)
                        st.session_state.extracted_quote = quote.model_dump()
                    st.success("Text extraction completed. Please verify every value below.")
                    st.rerun()
                except Exception as error:
                    st.error(f"Text quotation processing failed: {error}")

        if st.session_state.extracted_quote:
            quote_data = st.session_state.extracted_quote
            st.markdown("---")
            st.markdown("#### Review extracted information")
            st.warning("AI extraction can make mistakes. Check these values against the original quotation before submitting.")

            with st.form("verify_quotation_form"):
                st.markdown("**Buyer and crop details**")
                q1, q2 = st.columns(2)
                with q1:
                    buyer_name = st.text_input("Buyer name", value=quote_data.get("buyer_name") or "")
                with q2:
                    crop_name = st.text_input("Crop", value=quote_data.get("crop") or "")

                st.markdown("**Price and quantity**")
                p1, p2, p3 = st.columns(3)
                with p1:
                    price_value = st.text_input(
                        "Offered price",
                        value=str(quote_data.get("price") if quote_data.get("price") is not None else ""),
                    )
                price_units = ["Select unit", "kg", "quintal", "tonne"]
                with p2:
                    price_unit = st.selectbox(
                        "Price unit",
                        price_units,
                        index=unit_index(quote_data.get("price_unit"), price_units),
                    )
                with p3:
                    grading_value = st.text_input(
                        "Grading deduction (%)",
                        value=str(quote_data.get("grading_deduction_percent") if quote_data.get("grading_deduction_percent") is not None else ""),
                    )

                q3, q4 = st.columns(2)
                with q3:
                    quote_quantity = st.number_input("Available quantity", min_value=0.01, value=12.0, key="quote_quantity")
                with q4:
                    quote_quantity_unit = st.selectbox("Quantity unit", ["tonne", "quintal", "kg"], key="quote_quantity_unit")

                st.markdown("**Expense details**")
                st.caption("Leave an amount blank if the quotation does not specify it. Missing information will be flagged during comparison.")
                expense_fields = [
                    ("commission", "Commission"),
                    ("transport", "Transport"),
                    ("loading_unloading", "Loading / unloading"),
                    ("other_costs", "Other costs"),
                ]
                expense_values = {}
                expense_units = ["Select unit", "inr", "inr_per_kg", "inr_per_quintal"]

                for field, label in expense_fields:
                    e1, e2 = st.columns([1, 1])
                    extracted_amount = quote_data.get(f"{field}_amount")
                    with e1:
                        amount = st.text_input(
                            f"{label} amount",
                            value=str(extracted_amount if extracted_amount is not None else ""),
                            key=f"verify_{field}_amount",
                        )
                    current_units = expense_units.copy()
                    if field == "commission":
                        current_units.append("percent")
                    with e2:
                        unit = st.selectbox(
                            f"{label} unit",
                            current_units,
                            index=unit_index(quote_data.get(f"{field}_unit"), current_units),
                            key=f"verify_{field}_unit",
                        )
                    expense_values[field] = {"amount": amount, "unit": unit}

                quote_submitted = st.form_submit_button("✓ Verify and add quotation", type="primary", use_container_width=True)

                if quote_submitted:
                    try:
                        if not buyer_name.strip():
                            raise ValueError("Buyer name is required.")
                        if not crop_name.strip():
                            raise ValueError("Crop name is required.")
                        if not price_value.strip():
                            raise ValueError("Price is required.")
                        if price_unit == "Select unit":
                            raise ValueError("Please select a price unit.")

                        price_decimal = Decimal(price_value.strip())
                        if not price_decimal.is_finite() or price_decimal < 0:
                            raise ValueError("Price must be a valid non-negative number.")

                        grading_decimal = optional_decimal(grading_value)
                        if grading_decimal is not None and not Decimal("0") <= grading_decimal <= Decimal("100"):
                            raise ValueError("Grading deduction must be between 0 and 100.")

                        verified_expenses = {}
                        for field, values in expense_values.items():
                            amount = optional_decimal(values["amount"])
                            unit = values["unit"]
                            if amount is not None:
                                if amount < 0:
                                    raise ValueError(f"{field} cannot be negative.")
                                if unit == "Select unit":
                                    raise ValueError(f"Please select a unit for {field}.")
                            verified_expenses[field] = {
                                "amount": amount,
                                "unit": None if unit == "Select unit" else unit,
                            }

                        verified_quote = ExtractedQuote(
                            buyer_name=buyer_name.strip(),
                            crop=crop_name.strip(),
                            price=price_decimal,
                            price_unit=price_unit,
                            grading_deduction_percent=grading_decimal,
                            commission_amount=verified_expenses["commission"]["amount"],
                            commission_unit=verified_expenses["commission"]["unit"],
                            transport_amount=verified_expenses["transport"]["amount"],
                            transport_unit=verified_expenses["transport"]["unit"],
                            loading_unloading_amount=verified_expenses["loading_unloading"]["amount"],
                            loading_unloading_unit=verified_expenses["loading_unloading"]["unit"],
                            other_costs_amount=verified_expenses["other_costs"]["amount"],
                            other_costs_unit=verified_expenses["other_costs"]["unit"],
                        )

                        new_offer = quotation_to_offer(
                            quote=verified_quote,
                            quantity=Decimal(str(quote_quantity)),
                            quantity_unit=quote_quantity_unit,
                            offer_id=next_offer_id("QUOTE")
                        )
                        save_offer(new_offer)
                        st.session_state.offers.append(new_offer)
                        st.session_state.extracted_quote = None
                        st.session_state.comparison_result = None
                        st.session_state.page_nav = "My Offers"
                        st.success(f"{buyer_name}'s quotation was added successfully.")
                        st.rerun()

                    except Exception as error:
                        st.error(f"Unable to add quotation: {error}")

    with tab_manual:
        st.markdown("#### Enter a buyer or mandi offer")
        st.caption(
            "Use this form for mandi bulletin prices or offers received directly from buyers."
        )

        st.markdown("**Offer details**")

        m1, m2 = st.columns(2)
        with m1:
            offer_id = st.text_input(
                "Offer ID",
                value=next_offer_id("OFFER"),
                key="manual_offer_id_input_1"
            )
            offer_name = st.text_input("Buyer / mandi name")
            crop = st.text_input("Crop name", value="Onion")
            quantity = st.number_input(
                "Available quantity",
                min_value=0.01,
                value=12.0
            )
            quantity_unit = st.selectbox(
                "Quantity unit",
                ["tonne", "quintal", "kg"]
            )

        with m2:
            offer_id = st.text_input(
                "Offer ID",
                value=next_offer_id("OFFER"),
                key="manual_offer_id_input_2"
            )
            price = st.number_input(
                "Offered price (₹)",
                min_value=0.0,
                value=1850.0
            )
            price_unit = st.selectbox(
                "Price unit",
                ["quintal", "kg", "tonne"]
            )
            distance = st.number_input(
                "Distance (km)",
                min_value=0.0,
                value=0.0
            )

        st.markdown("**Grading information**")

        grading_known = st.checkbox(
            "Grading deduction is known",
            key="manual_grading_known"
        )

        grading = None

        if grading_known:
            grading = st.number_input(
                "Grading deduction (%)",
                min_value=0.0,
                max_value=100.0,
                value=0.0,
                key="manual_grading_amount"
            )

        st.markdown("**Cost information**")

        st.caption(
            "Tick a cost only when you know its total amount for this quantity. "
            "Unticked costs remain unknown."
        )

        cost_fields = [
            ("commission_inr", "Commission"),
            ("transport_inr", "Transport"),
            ("loading_unloading_inr", "Loading / unloading"),
            ("other_costs_inr", "Other costs"),
        ]

        cost_columns = st.columns(4)
        cost_values = {}

        for index, (field, label) in enumerate(cost_fields):

            with cost_columns[index]:

                known = st.checkbox(
                    f"{label} known",
                    key=f"manual_{field}_known"
                )

                if known:
                    cost_values[field] = st.number_input(
                        f"{label} total (₹)",
                        min_value=0.0,
                        value=0.0,
                        key=f"manual_{field}_amount"
                    )
                else:
                    cost_values[field] = None

        manual_submitted = st.button(
            "＋ Add selling offer",
            type="primary",
            use_container_width=True,
            key="manual_add_offer_button"
        )

        if manual_submitted:

            try:
                if not offer_name.strip():
                    raise ValueError(
                        "Please enter the buyer or mandi name."
                    )

                if not crop.strip():
                    raise ValueError(
                        "Please enter the crop name."
                    )

                new_offer = OfferInput(
                    offer_id=offer_id.strip() or
                    f"OFFER_{len(st.session_state.offers) + 1}",

                    offer_name=offer_name.strip(),
                    crop=crop.strip(),

                    quantity=Decimal(str(quantity)),
                    quantity_unit=quantity_unit,

                    price=Decimal(str(price)),
                    price_unit=price_unit,

                    grading_deduction_percent=(
                        None if grading is None
                        else Decimal(str(grading))
                    ),

                    commission_inr=(
                        None if cost_values["commission_inr"] is None
                        else Decimal(str(cost_values["commission_inr"]))
                    ),

                    transport_inr=(
                        None if cost_values["transport_inr"] is None
                        else Decimal(str(cost_values["transport_inr"]))
                    ),

                    loading_unloading_inr=(
                        None if cost_values["loading_unloading_inr"] is None
                        else Decimal(str(cost_values["loading_unloading_inr"]))
                    ),

                    other_costs_inr=(
                        None if cost_values["other_costs_inr"] is None
                        else Decimal(str(cost_values["other_costs_inr"]))
                    ),

                    distance_km=Decimal(str(distance)),

                    sources={
                        "price": SourceReference(
                            source_type="manual",
                            source_name="Manual user entry",
                        )
                    },
                )
                save_offer(new_offer)
                st.session_state.offers.append(new_offer)
                st.session_state.comparison_result = None

                st.session_state.page_nav = "My Offers"

                st.success(
                    f"{offer_name} was added successfully."
                )

                st.rerun()

            except Exception as error:
                st.error(f"Unable to add offer: {error}")


# ============================================================
# MY OFFERS
# ============================================================

elif page == "My Offers":
    page_heading(
        "My Offers",
        "My offers",
        "Review the prices and quantities collected from buyers and mandis.",
    )

    offers = st.session_state.offers
    if not offers:
        st.markdown(
            '<div class="kd-empty"><b>No offers yet</b>Go to Add Offers to get started.</div>',
            unsafe_allow_html=True,
        )
        st.write("")
        _, c, _ = st.columns([2, 2, 2])
        with c:
            st.button("＋ Add an offer", type="primary", key="myoffers_add",
                      use_container_width=True, on_click=go_to, args=("Add Offers",))
    else:
        section_title("🧾", f"{len(offers)} offer(s) in your workspace")

        # Reuse the existing decision/calculation service so the values shown
        # here stay consistent with the Compare & Decide page.
        offer_results_by_id = {}
        try:
            offers_evaluation = compare_all_offers(offers)

            evaluated_offers = (
                offers_evaluation.get("ranked_offers", [])
                + offers_evaluation.get("incomplete_offers", [])
            )

            offer_results_by_id = {
                str(result.get("offer_id")): result
                for result in evaluated_offers
                if result.get("offer_id") is not None
            }
        except Exception as error:
            st.warning(
                "Financial figures could not be calculated for this table. "
                f"Please open Compare & Decide to review the calculation. Details: {error}"
            )

        rows = []
        for offer in offers:
            calculation = offer_results_by_id.get(str(offer.offer_id), {})

            gross_realisation = calculation.get("gross_realisation")
            total_deductions = calculation.get("total_deductions")
            net_realisation = calculation.get("net_realisation")

            rows.append(
                [
                    offer.offer_name,
                    offer.offer_id,
                    offer.crop,
                    f"{offer.quantity} {offer.quantity_unit}",
                    f"₹{offer.price} / {offer.price_unit}",
                    f"{offer.distance_km} km" if offer.distance_km is not None else "Not specified",
                    f"{offer.grading_deduction_percent}%" if offer.grading_deduction_percent is not None else "Unknown",
                    money(gross_realisation),
                    money(total_deductions),
                    money(net_realisation),
                ]
            )

        html_table(
            [
                "Buyer / Mandi",
                "Offer ID",
                "Crop",
                "Quantity",
                "Price",
                "Distance",
                "Grading",
                "Gross realisation",
                "Total deductions",
                "Net realisation",
            ],
            rows,
            num_cols=(7, 8, 9),
            strong_cols=(4, 7, 9),
        )

        section_title("⚙️", "Offer actions")
        remove_options = {f"{o.offer_id} — {o.offer_name}": i for i, o in enumerate(offers)}
        selected_remove = st.selectbox("Select an offer to remove", list(remove_options.keys()))
        selected_offer_index = remove_options.get(selected_remove)
        r1, r2 = st.columns([1, 3])
        with r1:
                if st.button("Remove Selected Offer"):
                    selected_offer_index = remove_options[selected_remove]
                    removed = st.session_state.offers[selected_offer_index]
                    delete_offer(removed.offer_id)
                    st.session_state.offers.pop(selected_offer_index)
                    st.session_state.comparison_result = None
                    st.success("Offer removed successfully!")
                    st.rerun()
        with r2:
            if st.button("Clear all offers", use_container_width=True):
                clear_all_offers()
                st.session_state.offers = []
                st.session_state.comparison_result = None
                st.success("All offers cleared successfully!")
                st.rerun()


# ============================================================
# COMPARE & DECIDE
# ============================================================

elif page == "Compare & Decide":
    page_heading(
        "Compare & Decide",
        "Compare & decide",
        "Compare net realisation after known deductions. Missing costs are highlighted rather than assumed.",
    )

    if len(st.session_state.offers) < 2:
        st.markdown(
            '<div class="kd-empty"><b>Add at least two offers</b>You need two or more offers before running a comparison.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f"**Ready to compare {len(st.session_state.offers)} offers.**")
        if st.button(
            "⚖️ Calculate and compare offers",
            type="primary",
            use_container_width=True,
        ):
            try:
                with st.spinner("Calculating net realisation for each offer..."):
                    st.session_state.comparison_result = compare_all_offers(
                        st.session_state.offers
                    )
            except Exception as error:
                st.session_state.comparison_result = None
                st.error(f"Comparison failed: {error}")

    result = st.session_state.comparison_result

    if result:
        st.markdown("---")
        status = result.get("comparison_status", "unknown").upper()
        incomplete = result.get("incomplete_offers", [])

        if incomplete:
            st.warning(
                f"Comparison status: {status}. Some offers have missing information, "
                "so a final winner cannot be declared."
            )
        else:
            st.success(
                f"Comparison status: {status}. All offers contain the information "
                "required by the decision engine."
            )

        best = result.get("best_option")

        if best:
            st.markdown(
                '<div class="kd-premium"><div class="icon">🏆</div><div style="flex:1;min-width:240px">'
                '<span class="kd-badge">★ BEST OPTION BASED ON ENTERED COSTS</span>'
                f"<h4>{esc(str(best.get('offer_name', 'Best available offer')))}</h4>"
                f"<p>Net realisation: <strong style='color:#1F7A35;font-size:18px'>{esc(money(best.get('net_realisation')))}</strong></p>"
                "</div></div>",
                unsafe_allow_html=True,
            )

        ranked = result.get("ranked_offers", [])

        if ranked:
            section_title("📈", "Net realisation comparison")

            comparison_rows = []
            chart_rows = []

            for index, offer in enumerate(ranked):
                buyer_name = offer.get("offer_name") or "Unknown buyer"
                net_value = offer.get("net_realisation")

                comparison_rows.append(
                    [
                        buyer_name,
                        money(offer.get("gross_realisation")),
                        money(offer.get("grading_loss")),
                        money(offer.get("total_deductions")),
                        money(net_value),
                    ]
                )

                if net_value is not None:
                    chart_rows.append(
                        {
                            "Offer": f"{buyer_name} (Offer {index + 1})",
                            "Net Realisation": float(Decimal(str(net_value))),
                        }
                    )

            html_table(
                ["Buyer / Mandi", "Gross realisation", "Grading loss", "Total deductions", "Net realisation"],
                comparison_rows,
                num_cols=(1, 2, 3, 4),
                strong_cols=(4,),
            )

            if chart_rows:
                section_title("📊", "Net realisation at a glance")

                chart_df = pd.DataFrame(chart_rows)

                chart = (
                    alt.Chart(chart_df)
                    .mark_bar(
                        cornerRadiusEnd=8,
                        height=32,
                        color="#1F7A35",
                    )
                    .encode(
                        x=alt.X(
                            "Net Realisation:Q",
                            title="Net realisation (₹)",
                            axis=alt.Axis(format=",.0f"),
                        ),
                        y=alt.Y(
                            "Offer:N",
                            sort="-x",
                            title=None,
                        ),
                        tooltip=[
                            alt.Tooltip("Offer:N", title="Buyer / Mandi"),
                            alt.Tooltip(
                                "Net Realisation:Q",
                                title="Net realisation",
                                format=",.2f",
                            ),
                        ],
                    )
                    .properties(height=max(180, len(chart_rows) * 65))
                    .configure_view(strokeOpacity=0)
                    .configure_axis(
                        labelColor="#4A564C",
                        titleColor="#17621F",
                        gridColor="#E4E9E1",
                    )
                )

                st.altair_chart(chart, use_container_width=True)
            else:
                st.info("No net realisation values are available to plot.")
        else:
            st.info("No ranked offers are available for visualisation.")

        if incomplete:
            section_title("⚠️", "Information still required")
            for offer in incomplete:
                missing = ", ".join(offer.get("missing_fields", [])) or "Some required values"
                st.markdown(
                    '<div class="kd-premium orange"><div class="icon">!</div><div style="flex:1">'
                    f"<h4>{esc(str(offer.get('offer_name', 'Offer')))}</h4>"
                    f"<p>Missing: {esc(missing)}</p></div></div>",
                    unsafe_allow_html=True,
                )
            st.caption(
                "Enter the missing costs or grading information before treating "
                "any option as the final recommendation."
            )
        elif not best:
            st.info(
                "The comparison did not return a final best option. "
                "Review the offer data and try again."
            )


# ============================================================
# ABOUT
# ============================================================

elif page == "About":
    page_heading(
        "About",
        "AgriTrade AI",
        "A farmer cooperative sale decision-support prototype.",
    )

    st.markdown(
        '<div class="kd-premium"><div class="icon">🌾</div><div style="flex:1;min-width:240px">'
        '<span class="kd-badge">★ ABOUT AGRITRADE AI</span>'
        "<h4>Better information. Better selling decisions.</h4>"
        "<p>AgriTrade AI helps farmer producer organisations organise buyer quotations and mandi offers, "
        "understand deductions, and compare expected net realisation before choosing where to sell.</p>"
        "</div></div>",
        unsafe_allow_html=True,
    )

    section_title("⚙️", "How it works")
    steps = [
        ("01", "Collect offers", "Upload a buyer quotation or enter a mandi price manually."),
        ("02", "Extract and verify", "AI extracts quotation details. A user reviews and corrects them."),
        ("03", "Calculate", "The calculation engine normalises units and calculates known deductions."),
        ("04", "Compare", "Offers are compared using net realisation, with missing information clearly flagged."),
    ]
    for col, (number, title, description) in zip(st.columns(4, gap="medium"), steps):
        with col:
            st.markdown(
                f'<div class="kd-step"><span class="kd-chip">STEP {number}</span>'
                f"<h4>{esc(title)}</h4><p>{esc(description)}</p></div>",
                unsafe_allow_html=True,
            )

    section_title("ℹ️", "Important note")
    st.markdown(
        '<div class="kd-feature orange"><h4>Decision support, not a trading system</h4>'
        '<div class="sub">Please read before selling</div>'
        "<p style='font-size:13px;color:#4F5B51;margin:0'>AgriTrade AI is a decision-support tool, not an automatic "
        "trading or price-guarantee system. Always verify quoted prices, deductions, transport costs, quality terms "
        "and payment conditions with the buyer or mandi before making a sale.</p></div>",
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="kd-footer"><b>AgriTrade AI</b> · Farmer Cooperative Sale Decision Support · Prototype</div>',
    unsafe_allow_html=True,
)