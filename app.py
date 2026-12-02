import os
import tempfile
from decimal import Decimal, InvalidOperation

import altair as alt

import pandas as pd
import streamlit as st

from backend.quote_service import process_quotation
from backend.quote_parser import ExtractedQuote
from backend.quotation_offer_service import quotation_to_offer
from backend.data_models import OfferInput, SourceReference
from backend.decision_service import compare_all_offers


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AgriTrade AI | Smart Selling Decisions",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CUSTOM STYLING
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');

    :root {
        --forest: #214E34;
        --forest-deep: #173B28;
        --leaf: #4F8A45;
        --leaf-light: #E5F0DF;
        --cream: #F7F6EE;
        --paper: #FFFFFF;
        --soil: #8A6847;
        --ink: #25372A;
        --muted: #718071;
        --line: #E3E9DC;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: var(--cream) !important;
        color: var(--ink) !important;
    }

    [data-testid="stHeader"] {
        background: rgba(247, 246, 238, .94) !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #173B28 0%, #214E34 58%, #2F6340 100%) !important;
        border-right: 1px solid #315B3D;
    }

    [data-testid="stSidebar"] * {
        color: #F5F7EF !important;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #D8E7D5 !important;
    }

    [data-testid="stSidebar"] .stRadio label {
        padding: 9px 10px;
        border-radius: 9px;
        font-weight: 600;
    }

    [data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(255,255,255,.10);
    }

    .brand-box {
        padding: 20px 14px 24px;
        border-bottom: 1px solid rgba(255,255,255,.18);
        margin-bottom: 22px;
        background: radial-gradient(circle at 15% 10%, rgba(179,211,126,.20), transparent 42%);
        border-radius: 0 0 16px 16px;
    }

    .brand-title {
        color: #FFFFFF;
        font-size: 24px;
        font-weight: 800;
        letter-spacing: -.8px;
        margin: 0;
    }

    .brand-subtitle {
        color: #D5E8C9;
        font-size: 10px;
        letter-spacing: 1.6px;
        text-transform: uppercase;
        margin-top: 5px;
    }

    .eyebrow {
        color: var(--leaf);
        text-transform: uppercase;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 2px;
        margin: 4px 0 8px;
    }

    .page-title {
        color: var(--forest-deep);
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 35px;
        font-weight: 800;
        letter-spacing: -.7px;
        margin: 0 0 5px;
    }

    .page-subtitle {
        color: var(--muted);
        font-size: 14px;
        margin-bottom: 23px;
    }

    .hero {
        position: relative;
        overflow: hidden;
        background:
            radial-gradient(circle at 88% 12%, rgba(207,226,157,.27), transparent 25%),
            linear-gradient(112deg, #173B28 0%, #285D3A 58%, #477A43 100%);
        border: 1px solid rgba(255,255,255,.12);
        border-radius: 20px;
        padding: 30px 32px;
        color: white;
        margin: 8px 0 25px;
        box-shadow: 0 12px 30px rgba(34, 73, 43, .13);
    }

    .hero:after {
        content: "🌾";
        position: absolute;
        right: 34px;
        bottom: -22px;
        font-size: 112px;
        opacity: .16;
        transform: rotate(-12deg);
        pointer-events: none;
    }

    .hero h2 {
        color: #FFFFFF !important;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 29px;
        font-weight: 800;
        margin: 0 0 9px;
        max-width: 760px;
    }

    .hero p {
        color: #E4EEDD !important;
        font-size: 14px;
        line-height: 1.7;
        margin: 0;
        max-width: 720px;
    }

    .section-heading {
        color: var(--forest-deep);
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 21px;
        font-weight: 800;
        margin: 22px 0 13px;
    }

    .info-card {
        background: var(--paper);
        border: 1px solid var(--line);
        border-top: 3px solid #6D9B58;
        border-radius: 15px;
        padding: 18px 19px;
        min-height: 116px;
        box-shadow: 0 5px 18px rgba(40, 73, 42, .045);
    }

    .info-label {
        color: var(--muted);
        font-size: 11px;
        font-weight: 800;
        letter-spacing: .7px;
        margin-bottom: 9px;
    }

    .info-value {
        color: var(--forest-deep);
        font-size: 24px;
        font-weight: 800;
        line-height: 1.2;
        overflow-wrap: anywhere;
    }

    .info-caption {
        color: #899486;
        font-size: 11px;
        margin-top: 7px;
    }

    .soft-panel {
        background: var(--paper);
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 19px 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 16px rgba(40, 73, 42, .04);
    }

    .soft-panel h3 {
        color: var(--forest-deep);
        font-size: 17px;
        margin-bottom: 8px;
    }

    .soft-panel p {
        color: var(--muted);
        font-size: 13px;
        line-height: 1.6;
    }

    .status-pill {
        display: inline-block;
        padding: 5px 11px;
        border-radius: 30px;
        background: var(--leaf-light);
        color: var(--forest) !important;
        font-size: 11px;
        font-weight: 800;
    }

    /* Consistent light form controls, even if the browser prefers dark mode. */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stFileUploader"] section {
        background: #FFFFFF !important;
        color: var(--ink) !important;
        border-color: #D8E2D3 !important;
        border-radius: 9px !important;
    }

    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] h4 {
        color: var(--ink);
    }

    div.stButton > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] button {
        background: #2F7044 !important;
        color: #FFFFFF !important;
        border: 1px solid #2F7044 !important;
        border-radius: 9px !important;
        font-weight: 700 !important;
        min-height: 42px;
    }

    div.stButton > button[kind="primary"]:hover,
    div[data-testid="stFormSubmitButton"] button:hover {
        background: #214E34 !important;
        border-color: #214E34 !important;
    }

    div.stButton > button {
        border-radius: 9px;
        font-weight: 600;
        border-color: #C8D7C2;
    }

    div[data-testid="stForm"] {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 20px;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 15px;
        box-shadow: 0 4px 15px rgba(40, 73, 42, .035);
    }

    [data-testid="stDataFrame"] {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stAlert"] {
        border-radius: 11px;
    }

    hr {
        border-color: var(--line) !important;
    }

    .footer-note {
        color: #899486;
        font-size: 11px;
        text-align: center;
        padding: 25px 0 8px;
    }

    @media (max-width: 768px) {
        .page-title { font-size: 28px; }
        .hero { padding: 23px 20px; }
        .hero h2 { font-size: 24px; }
        .hero:after { right: 8px; font-size: 76px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

if "offers" not in st.session_state:
    st.session_state.offers = []

if "extracted_quote" not in st.session_state:
    st.session_state.extracted_quote = None

if "comparison_result" not in st.session_state:
    st.session_state.comparison_result = None


# ============================================================
# HELPERS
# ============================================================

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


def page_heading(eyebrow, title, subtitle):
    st.markdown(
        f"""
        <div class="eyebrow">{eyebrow}</div>
        <div class="page-title">{title}</div>
        <div class="page-subtitle">{subtitle}</div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label, value, caption=""):
    st.markdown(
        f"""
        <div class="info-card">
            <div class="info-label">{label}</div>
            <div class="info-value">{value}</div>
            <div class="info-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def offer_is_complete(result_offer):
    return result_offer.get("status") != "incomplete"


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand-box">
            <div style="font-size:30px;">🌾</div>
            <div class="brand-title">AgriTrade AI</div>
            <div class="brand-subtitle">Smart selling decisions</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption("WORKSPACE")
    if "page_nav" not in st.session_state:
        st.session_state.page_nav = "Dashboard"

    page = st.radio(
        "Navigate",
        [
            "Dashboard",
            "Add Offers",
            "My Offers",
            "Compare & Decide",
            "About",
        ],
        label_visibility="collapsed",
        key="page_nav",
    )

    st.markdown("---")
    st.markdown("**🌱 Decision support for FPOs**")
    st.caption("Compare prices. Understand deductions. Make informed selling decisions.")


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":
    page_heading(
        "FARMER COOPERATIVE WORKSPACE",
        "Dashboard",
        "A clear view of your selling opportunities and offer analysis.",
    )

    st.markdown(
        """
        <div class="hero">
            <h2>Make every selling decision count. 🌾</h2>
            <p>
                Bring buyer quotations and mandi prices together, calculate
                expected net realisation, and compare offers with greater clarity.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    total_offers = len(st.session_state.offers)
    result = st.session_state.comparison_result
    best_name = "Not analysed"
    best_amount = "—"
    incomplete_count = 0

    if result:
        incomplete_count = len(result.get("incomplete_offers", []))
        best = result.get("best_option")
        ranked = result.get("ranked_offers", [])
        if best:
            best_name = best.get("offer_name", "Available")
            best_amount = money(best.get("net_realisation"))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("TOTAL OFFERS", str(total_offers), "Offers added to this workspace")
    with c2:
        metric_card("BEST AVAILABLE OPTION", best_name, "Based on the latest comparison")
    with c3:
        metric_card("NET REALISATION", best_amount, "For the current best option")
    with c4:
        metric_card("INCOMPLETE OFFERS", str(incomplete_count), "Offers with missing cost details")

    st.markdown('<div class="section-heading">Quick actions</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    with a:
        st.markdown('<div class="soft-panel"><h3>📄 Add a quotation</h3><p>Upload a buyer quotation and extract its details using AI.</p></div>', unsafe_allow_html=True)
        if st.button("Go to Add Offers", key="dash_add", use_container_width=True):
            st.session_state.page_nav = "Add Offers"
            st.rerun()
    with b:
        st.markdown('<div class="soft-panel"><h3>📋 Review offers</h3><p>View the buyer and mandi offers entered so far.</p></div>', unsafe_allow_html=True)
        if st.button("View My Offers", key="dash_view", use_container_width=True):
            st.session_state.page_nav = "My Offers"
            st.rerun()
    with c:
        st.markdown('<div class="soft-panel"><h3>⚖️ Compare offers</h3><p>Review net realisation and missing information.</p></div>', unsafe_allow_html=True)
        if st.button("Compare Now", key="dash_compare", use_container_width=True):
            st.session_state.page_nav = "Compare & Decide"
            st.rerun()

    if st.session_state.offers:
        st.markdown('<div class="section-heading">Recently added offers</div>', unsafe_allow_html=True)
        recent = st.session_state.offers[-5:]
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Buyer / Mandi": o.offer_name,
                        "Crop": o.crop,
                        "Quantity": f"{o.quantity} {o.quantity_unit}",
                        "Quoted price": f"₹{o.price}/{o.price_unit}",
                    }
                    for o in reversed(recent)
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Your workspace is empty. Start by adding a buyer quotation or a mandi offer.")


# ============================================================
# ADD OFFERS
# ============================================================

elif page == "Add Offers":
    page_heading(
        "OFFER MANAGEMENT",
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
                            offer_id=f"QUOTE_{len(st.session_state.offers) + 1}",
                        )
                        st.session_state.offers.append(new_offer)
                        st.session_state.extracted_quote = None
                        st.session_state.comparison_result = None
                        st.success(f"{buyer_name}'s quotation was added successfully.")
                        st.rerun()
                    except Exception as error:
                        st.error(f"Unable to add quotation: {error}")

    with tab_manual:
        st.markdown("#### Enter a buyer or mandi offer")
        st.caption("Use this form for mandi bulletin prices or offers received directly from buyers.")

        with st.form("manual_offer_form"):
            st.markdown("**Offer details**")
            m1, m2 = st.columns(2)
            with m1:
                offer_name = st.text_input("Buyer / mandi name")
                crop = st.text_input("Crop name", value="Onion")
                quantity = st.number_input("Available quantity", min_value=0.01, value=12.0)
                quantity_unit = st.selectbox("Quantity unit", ["tonne", "quintal", "kg"])
            with m2:
                offer_id = st.text_input("Offer ID", value=f"OFFER_{len(st.session_state.offers) + 1}")
                price = st.number_input("Offered price (₹)", min_value=0.0, value=1850.0)
                price_unit = st.selectbox("Price unit", ["quintal", "kg", "tonne"])
                distance = st.number_input("Distance (km)", min_value=0.0, value=0.0)

            grading_known = st.checkbox("Grading deduction is known")
            grading = None
            if grading_known:
                grading = st.number_input("Grading deduction (%)", min_value=0.0, max_value=100.0, value=0.0)

            st.markdown("**Cost information**")
            st.caption("Tick a cost only when you know its total amount for this quantity. Unticked costs remain unknown.")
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
                    known = st.checkbox(f"{label} known", key=f"manual_{field}_known")
                    if known:
                        cost_values[field] = st.number_input(
                            f"{label} total (₹)",
                            min_value=0.0,
                            value=0.0,
                            key=f"manual_{field}_amount",
                        )
                    else:
                        cost_values[field] = None

            manual_submitted = st.form_submit_button("＋ Add selling offer", type="primary", use_container_width=True)

            if manual_submitted:
                try:
                    if not offer_name.strip():
                        raise ValueError("Please enter the buyer or mandi name.")
                    if not crop.strip():
                        raise ValueError("Please enter the crop name.")

                    new_offer = OfferInput(
                        offer_id=offer_id.strip() or f"OFFER_{len(st.session_state.offers) + 1}",
                        offer_name=offer_name.strip(),
                        crop=crop.strip(),
                        quantity=Decimal(str(quantity)),
                        quantity_unit=quantity_unit,
                        price=Decimal(str(price)),
                        price_unit=price_unit,
                        grading_deduction_percent=None if grading is None else Decimal(str(grading)),
                        commission_inr=None if cost_values["commission_inr"] is None else Decimal(str(cost_values["commission_inr"])),
                        transport_inr=None if cost_values["transport_inr"] is None else Decimal(str(cost_values["transport_inr"])),
                        loading_unloading_inr=None if cost_values["loading_unloading_inr"] is None else Decimal(str(cost_values["loading_unloading_inr"])),
                        other_costs_inr=None if cost_values["other_costs_inr"] is None else Decimal(str(cost_values["other_costs_inr"])),
                        distance_km=Decimal(str(distance)),
                        sources={
                            "price": SourceReference(
                                source_type="manual",
                                source_name="Manual user entry",
                            )
                        },
                    )
                    st.session_state.offers.append(new_offer)
                    st.session_state.comparison_result = None
                    st.success(f"{offer_name} was added successfully.")
                    st.rerun()
                except Exception as error:
                    st.error(f"Unable to add offer: {error}")


# ============================================================
# MY OFFERS
# ============================================================

elif page == "My Offers":
    page_heading(
        "YOUR SELLING OPPORTUNITIES",
        "My offers",
        "Review the prices and quantities collected from buyers and mandis.",
    )

    offers = st.session_state.offers
    if not offers:
        st.info("No offers have been added yet. Go to Add Offers to get started.")
    else:
        st.markdown(f"**{len(offers)} offer(s) in your workspace**")
        rows = []
        for offer in offers:
            rows.append(
                {
                    "Offer ID": offer.offer_id,
                    "Buyer / Mandi": offer.offer_name,
                    "Crop": offer.crop,
                    "Quantity": f"{offer.quantity} {offer.quantity_unit}",
                    "Price": f"₹{offer.price}/{offer.price_unit}",
                    "Distance": f"{offer.distance_km} km" if offer.distance_km is not None else "Not specified",
                    "Grading": f"{offer.grading_deduction_percent}%" if offer.grading_deduction_percent is not None else "Unknown",
                }
            )
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        st.markdown('<div class="section-heading">Offer actions</div>', unsafe_allow_html=True)
        remove_options = {f"{o.offer_id} — {o.offer_name}": i for i, o in enumerate(offers)}
        selected_remove = st.selectbox("Select an offer to remove", list(remove_options.keys()))
        r1, r2 = st.columns([1, 3])
        with r1:
            if st.button("Remove selected offer", type="primary", use_container_width=True):
                index = remove_options[selected_remove]
                removed = st.session_state.offers.pop(index)
                st.session_state.comparison_result = None
                st.success(f"Removed {removed.offer_name}.")
                st.rerun()
        with r2:
            if st.button("Clear all offers", use_container_width=True):
                st.session_state.offers = []
                st.session_state.comparison_result = None
                st.rerun()


# ============================================================
# COMPARE & DECIDE
# ============================================================

elif page == "Compare & Decide":
    page_heading(
        "DECISION SUPPORT",
        "Compare & decide",
        "Compare net realisation after known deductions. Missing costs are highlighted rather than assumed.",
    )

    if len(st.session_state.offers) < 2:
        st.info("Add at least two offers before running a comparison.")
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
                f"""
                <div class="hero">
                    <div style="font-size:11px;letter-spacing:1.6px;text-transform:uppercase;color:#d4eadb;font-weight:700;">
                        Best option based on entered costs
                    </div>
                    <h2>{best.get('offer_name', 'Best available offer')}</h2>
                    <p>Net realisation: <strong>{money(best.get('net_realisation'))}</strong></p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        ranked = result.get("ranked_offers", [])

        if ranked:
            st.markdown("#### Net realisation comparison")

            comparison_rows = []
            chart_rows = []

            for index, offer in enumerate(ranked):
                buyer_name = offer.get("offer_name") or "Unknown buyer"
                net_value = offer.get("net_realisation")

                comparison_rows.append(
                    {
                        "Buyer / Mandi": buyer_name,
                        "Gross realisation": money(offer.get("gross_realisation")),
                        "Grading loss": money(offer.get("grading_loss")),
                        "Total deductions": money(offer.get("total_deductions")),
                        "Net realisation": money(net_value),
                    }
                )

                if net_value is not None:
                    chart_rows.append(
                        {
                            "Offer": f"{buyer_name} (Offer {index + 1})",
                            "Net Realisation": float(Decimal(str(net_value))),
                        }
                    )

            st.dataframe(
                pd.DataFrame(comparison_rows),
                use_container_width=True,
                hide_index=True,
            )

            if chart_rows:
                st.markdown("#### Net realisation at a glance")

                chart_df = pd.DataFrame(chart_rows)

                chart = (
                    alt.Chart(chart_df)
                    .mark_bar(
                        cornerRadiusEnd=8,
                        height=32,
                        color="#287548",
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
                        labelColor="#52665a",
                        titleColor="#315c42",
                        gridColor="#e8eee8",
                    )
                )

                st.altair_chart(chart, use_container_width=True)
            else:
                st.info("No net realisation values are available to plot.")
        else:
            st.info("No ranked offers are available for visualisation.")

        if incomplete:
            st.markdown("#### Information still required")
            for offer in incomplete:
                missing = ", ".join(offer.get("missing_fields", [])) or "Some required values"
                st.error(
                    f"**{offer.get('offer_name', 'Offer')}** — Missing: {missing}"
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
        "ABOUT THE PLATFORM",
        "AgriTrade AI",
        "A farmer cooperative sale decision-support prototype.",
    )

    st.markdown(
        """
        <div class="hero">
            <h2>Better information. Better selling decisions.</h2>
            <p>
                AgriTrade AI helps farmer producer organisations organise buyer
                quotations and mandi offers, understand deductions, and compare
                expected net realisation before choosing where to sell.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### How it works")
    steps = [
        ("01", "Collect offers", "Upload a buyer quotation or enter a mandi price manually."),
        ("02", "Extract and verify", "AI extracts quotation details. A user reviews and corrects them."),
        ("03", "Calculate", "The calculation engine normalises units and calculates known deductions."),
        ("04", "Compare", "Offers are compared using net realisation, with missing information clearly flagged."),
    ]
    for number, title, description in steps:
        st.markdown(
            f"""
            <div class="soft-panel">
                <span class="status-pill">STEP {number}</span>
                <h4 style="color:#1d4932;margin:10px 0 4px 0;">{title}</h4>
                <p style="color:#657568;margin:0;">{description}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Important note")
    st.info(
        "AgriTrade AI is a decision-support tool, not an automatic trading or price-guarantee system. "
        "Always verify quoted prices, deductions, transport costs, quality terms and payment conditions "
        "with the buyer or mandi before making a sale."
    )

st.markdown(
    '<div class="footer-note">AgriTrade AI · Farmer Cooperative Sale Decision Support · Prototype</div>',
    unsafe_allow_html=True,
)
