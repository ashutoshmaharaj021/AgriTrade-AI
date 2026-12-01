import os
import tempfile
from decimal import Decimal, InvalidOperation

import pandas as pd
import streamlit as st

from backend.quote_service import process_quotation
from backend.quote_parser import ExtractedQuote
from backend.quotation_offer_service import quotation_to_offer

from backend.data_models import OfferInput, SourceReference
from backend.decision_service import compare_all_offers


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AgriTrade AI",
    page_icon="🌾",
    layout="wide"
)


# ==========================================
# APPLICATION HEADING
# ==========================================

st.title("🌾 AgriTrade AI")

st.subheader("Farmer Cooperative Sale Decision Support")

st.write(
    "Compare selling offers, calculate net realisation, "
    "and identify missing cost information."
)

st.divider()


# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================

if "offers" not in st.session_state:
    st.session_state.offers = []


# ==========================================
# AI QUOTATION IMAGE EXTRACTION
# ==========================================

st.header("📄 AI Quotation Extraction")

uploaded_quote = st.file_uploader(
    "Upload a buyer quotation or receipt",
    type=["jpg", "jpeg", "png"]
)


if uploaded_quote is not None:

    st.image(
        uploaded_quote,
        caption="Uploaded Buyer Quotation",
        use_container_width=True
    )

    st.write("File Name:", uploaded_quote.name)

    if st.button("Extract Quotation Details"):

        temp_path = None

        try:

            # Create temporary image file.
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=os.path.splitext(uploaded_quote.name)[1]
            ) as temp_file:

                temp_file.write(uploaded_quote.getvalue())

                temp_path = temp_file.name

            # Process quotation using AI.
            with st.spinner(
                "AI is extracting quotation details..."
            ):

                quote = process_quotation(temp_path)

                st.session_state.extracted_quote = (
                    quote.model_dump()
                )

            st.success(
                "Quotation extracted successfully!"
            )

        except Exception as error:

            st.error(
                f"Quotation processing failed: {error}"
            )

        finally:

            # Delete temporary image.
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)


# ==========================================
# DISPLAY EXTRACTED QUOTATION
# ==========================================

if "extracted_quote" in st.session_state:

    st.divider()

    st.subheader("Extracted Quotation Details")

    quote_data = st.session_state.extracted_quote

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            "**Buyer:**",
            quote_data.get("buyer_name")
        )

        st.write(
            "**Crop:**",
            quote_data.get("crop")
        )

        st.write(
            "**Price:**",
            quote_data.get("price")
        )

        st.write(
            "**Price Unit:**",
            quote_data.get("price_unit")
        )

        st.write(
            "**Grading Deduction:**",
            quote_data.get("grading_deduction_percent"),
            "%"
        )

    with col2:

        st.write(
            "**Commission:**",
            quote_data.get("commission_amount"),
            quote_data.get("commission_unit")
        )

        st.write(
            "**Transport:**",
            quote_data.get("transport_amount"),
            quote_data.get("transport_unit")
        )

        st.write(
            "**Loading/Unloading:**",
            quote_data.get("loading_unloading_amount"),
            quote_data.get("loading_unloading_unit")
        )

        st.write(
            "**Other Costs:**",
            quote_data.get("other_costs_amount"),
            quote_data.get("other_costs_unit")
        )

    st.info(
        "Please verify all extracted values against "
        "the original quotation."
    )


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def optional_decimal(value):

    value = value.strip()

    if not value:
        return None

    try:
        return Decimal(value)

    except InvalidOperation:
        raise ValueError(
            f"Invalid numeric value: {value}"
        )


def unit_index(value, options):

    if value in options:
        return options.index(value)

    return 0


# ==========================================
# VERIFIED QUOTATION TO SELLING OFFER
# ==========================================

if "extracted_quote" in st.session_state:

    st.divider()

    st.header("1. Verify and Add Extracted Quotation")

    quote_data = st.session_state.extracted_quote

    st.write(
        "Review the AI-extracted information below. "
        "You can correct any value before adding the offer."
    )

    with st.form("verify_quotation_form"):

        # ----------------------------------
        # BUYER INFORMATION
        # ----------------------------------

        st.subheader("Buyer Information")

        buyer_name = st.text_input(
            "Buyer Name",
            value=quote_data.get("buyer_name") or ""
        )

        crop_name = st.text_input(
            "Crop",
            value=quote_data.get("crop") or ""
        )

        # ----------------------------------
        # PRICE INFORMATION
        # ----------------------------------

        st.subheader("Price Information")

        price_value = st.text_input(
            "Price",
            value=str(
                quote_data.get("price")
                if quote_data.get("price") is not None
                else ""
            )
        )

        price_units = [
            "Select unit",
            "kg",
            "quintal",
            "tonne"
        ]

        price_unit = st.selectbox(
            "Price Unit",
            price_units,
            index=unit_index(
                quote_data.get("price_unit"),
                price_units
            )
        )

        grading_value = st.text_input(
            "Grading Deduction (%)",
            value=str(
                quote_data.get(
                    "grading_deduction_percent"
                )
                if quote_data.get(
                    "grading_deduction_percent"
                ) is not None
                else ""
            )
        )

        # ----------------------------------
        # QUANTITY INFORMATION
        # ----------------------------------

        st.subheader("Quantity Information")

        quantity = st.number_input(
            "Available Quantity",
            min_value=0.01,
            value=12.0
        )

        quantity_unit = st.selectbox(
            "Quantity Unit",
            ["tonne", "quintal", "kg"]
        )

        # ----------------------------------
        # EXPENSE INFORMATION
        # ----------------------------------

        st.subheader("Expense Verification")

        expense_fields = [
            ("commission", "Commission"),
            ("transport", "Transport"),
            ("loading_unloading", "Loading / Unloading"),
            ("other_costs", "Other Costs")
        ]

        expense_units = [
            "Select unit",
            "inr",
            "inr_per_kg",
            "inr_per_quintal"
        ]

        expense_values = {}

        for field, label in expense_fields:

            st.write(f"**{label}**")

            extracted_amount = quote_data.get(
                f"{field}_amount"
            )

            amount = st.text_input(
                f"{label} Amount",
                value=str(
                    extracted_amount
                    if extracted_amount is not None
                    else ""
                ),
                key=f"verified_{field}_amount"
            )

            # Percentage supported only for commission.
            current_units = expense_units.copy()

            if field == "commission":
                current_units.append("percent")

            extracted_unit = quote_data.get(
                f"{field}_unit"
            )

            unit = st.selectbox(
                f"{label} Unit",
                current_units,
                index=unit_index(
                    extracted_unit,
                    current_units
                ),
                key=f"verified_{field}_unit"
            )

            expense_values[field] = {
                "amount": amount,
                "unit": unit
            }

        # ----------------------------------
        # FORM SUBMISSION
        # ----------------------------------

        submitted_quote = st.form_submit_button(
            "Verify and Add Quotation"
        )

        if submitted_quote:

            try:

                # Validate buyer.
                if not buyer_name.strip():
                    raise ValueError(
                        "Buyer name is required."
                    )

                # Validate crop.
                if not crop_name.strip():
                    raise ValueError(
                        "Crop name is required."
                    )

                # Validate price.
                if not price_value.strip():
                    raise ValueError(
                        "Price is required."
                    )

                if price_unit == "Select unit":
                    raise ValueError(
                        "Please select a price unit."
                    )

                price_decimal = Decimal(
                    price_value.strip()
                )

                if not price_decimal.is_finite() or price_decimal < 0:
                    raise ValueError(
                        "Price must be a valid non-negative number."
                    )

                # Validate grading.
                grading_decimal = optional_decimal(
                    grading_value
                )

                if grading_decimal is not None:

                    if (
                        not grading_decimal.is_finite()
                        or not Decimal("0")
                        <= grading_decimal
                        <= Decimal("100")
                    ):
                        raise ValueError(
                            "Grading deduction must be between 0 and 100."
                        )

                # Validate expenses.
                verified_expenses = {}

                for field, values in expense_values.items():

                    amount = optional_decimal(
                        values["amount"]
                    )

                    unit = values["unit"]

                    if amount is not None:

                        if not amount.is_finite() or amount < 0:
                            raise ValueError(
                                f"{field} must be a valid "
                                "non-negative amount."
                            )

                        if unit == "Select unit":
                            raise ValueError(
                                f"Please select the unit for {field}."
                            )

                    verified_expenses[field] = {
                        "amount": amount,
                        "unit": (
                            None
                            if unit == "Select unit"
                            else unit
                        )
                    }

                # ----------------------------------
                # CREATE VERIFIED QUOTATION
                # ----------------------------------

                verified_quote = ExtractedQuote(

                    buyer_name=buyer_name,

                    crop=crop_name,

                    price=price_decimal,

                    price_unit=price_unit,

                    grading_deduction_percent=grading_decimal,

                    commission_amount=verified_expenses[
                        "commission"
                    ]["amount"],

                    commission_unit=verified_expenses[
                        "commission"
                    ]["unit"],

                    transport_amount=verified_expenses[
                        "transport"
                    ]["amount"],

                    transport_unit=verified_expenses[
                        "transport"
                    ]["unit"],

                    loading_unloading_amount=verified_expenses[
                        "loading_unloading"
                    ]["amount"],

                    loading_unloading_unit=verified_expenses[
                        "loading_unloading"
                    ]["unit"],

                    other_costs_amount=verified_expenses[
                        "other_costs"
                    ]["amount"],

                    other_costs_unit=verified_expenses[
                        "other_costs"
                    ]["unit"]
                )

                # ----------------------------------
                # CONVERT QUOTATION INTO OFFER
                # ----------------------------------

                new_offer = quotation_to_offer(

                    quote=verified_quote,

                    quantity=Decimal(
                        str(quantity)
                    ),

                    quantity_unit=quantity_unit,

                    offer_id=(
                        f"QUOTE_"
                        f"{len(st.session_state.offers) + 1}"
                    )
                )

                # ----------------------------------
                # ADD OFFER
                # ----------------------------------

                st.session_state.offers.append(
                    new_offer
                )

                st.success(
                    f"{buyer_name}'s quotation "
                    "successfully added!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to add quotation: {error}"
                )


# ==========================================
# MANUAL SELLING OFFER INPUT
# ==========================================

st.divider()

st.header("2. Enter Selling Offer")

with st.form("offer_form"):

    col1, col2 = st.columns(2)

    with col1:

        offer_id = st.text_input(
            "Offer ID",
            value=(
                f"OFFER_"
                f"{len(st.session_state.offers) + 1}"
            )
        )

        offer_name = st.text_input(
            "Buyer / Mandi Name"
        )

        crop = st.text_input(
            "Crop Name",
            value="Onion"
        )

        quantity = st.number_input(
            "Available Quantity",
            min_value=0.01,
            value=12.0
        )

        quantity_unit = st.selectbox(
            "Quantity Unit",
            ["tonne", "quintal", "kg"]
        )

    with col2:

        price = st.number_input(
            "Offered Price (₹)",
            min_value=0.0,
            value=1850.0
        )

        price_unit = st.selectbox(
            "Price Unit",
            ["quintal", "kg", "tonne"]
        )

        distance = st.number_input(
            "Distance (km)",
            min_value=0.0,
            value=0.0
        )

        grading_known = st.checkbox(
            "Grading deduction is known"
        )

        grading = None

        if grading_known:

            grading = st.number_input(
                "Grading Deduction (%)",
                min_value=0.0,
                max_value=100.0,
                value=0.0
            )

    st.divider()

    st.write("### Cost Information")

    cost_columns = st.columns(4)

    cost_values = {}

    cost_fields = [
        ("commission_inr", "Commission"),
        ("transport_inr", "Transport"),
        ("loading_unloading_inr", "Loading / Unloading"),
        ("other_costs_inr", "Other Costs")
    ]

    for index, (field, label) in enumerate(cost_fields):

        with cost_columns[index]:

            known = st.checkbox(
                f"{label} known",
                key=f"{field}_known"
            )

            if known:

                cost_values[field] = st.number_input(
                    f"{label} (₹)",
                    min_value=0.0,
                    value=0.0,
                    key=f"{field}_value"
                )

            else:

                cost_values[field] = None

    submitted = st.form_submit_button(
        "Add Selling Offer"
    )

    if submitted:

        if not offer_name.strip():

            st.error(
                "Please enter the buyer or mandi name."
            )

        else:

            try:

                new_offer = OfferInput(

                    offer_id=offer_id,

                    offer_name=offer_name,

                    crop=crop,

                    quantity=Decimal(
                        str(quantity)
                    ),

                    quantity_unit=quantity_unit,

                    price=Decimal(
                        str(price)
                    ),

                    price_unit=price_unit,

                    grading_deduction_percent=(
                        None
                        if grading is None
                        else Decimal(str(grading))
                    ),

                    commission_inr=(
                        None
                        if cost_values["commission_inr"] is None
                        else Decimal(
                            str(cost_values["commission_inr"])
                        )
                    ),

                    transport_inr=(
                        None
                        if cost_values["transport_inr"] is None
                        else Decimal(
                            str(cost_values["transport_inr"])
                        )
                    ),

                    loading_unloading_inr=(
                        None
                        if cost_values["loading_unloading_inr"] is None
                        else Decimal(
                            str(cost_values["loading_unloading_inr"])
                        )
                    ),

                    other_costs_inr=(
                        None
                        if cost_values["other_costs_inr"] is None
                        else Decimal(
                            str(cost_values["other_costs_inr"])
                        )
                    ),

                    distance_km=Decimal(
                        str(distance)
                    ),

                    sources={

                        "price": SourceReference(
                            source_type="manual",
                            source_name="Manual user entry"
                        )

                    }
                )

                st.session_state.offers.append(
                    new_offer
                )

                st.success(
                    f"{offer_name} added successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to add offer: {error}"
                )


# ==========================================
# DISPLAY ADDED OFFERS
# ==========================================

st.divider()

st.header("3. Added Selling Offers")

if st.session_state.offers:

    offer_table = []

    for offer in st.session_state.offers:

        offer_table.append({

            "Offer": offer.offer_name,

            "Crop": offer.crop,

            "Quantity": (
                f"{offer.quantity} "
                f"{offer.quantity_unit}"
            ),

            "Price": (
                f"₹{offer.price}/{offer.price_unit}"
            ),

            "Distance": (
                f"{offer.distance_km} km"
                if offer.distance_km is not None
                else "Not specified"
            )

        })

    st.dataframe(
        pd.DataFrame(offer_table),
        use_container_width=True
    )

    if st.button("Clear All Offers"):

        st.session_state.offers = []

        st.rerun()

else:

    st.info(
        "No offers added yet. Enter an offer above."
    )


# ==========================================
# COMPARISON ENGINE
# ==========================================

st.divider()

st.header("4. Compare Selling Offers")

if st.button(
    "Calculate and Compare",
    type="primary"
):

    if len(st.session_state.offers) < 2:

        st.warning(
            "Please add at least two selling offers."
        )

    else:

        try:

            result = compare_all_offers(
                st.session_state.offers
            )

            st.subheader(
                "Comparison Results"
            )

            st.write(
                "Comparison Status:",
                result["comparison_status"].upper()
            )

            comparison_rows = []

            for offer in result["ranked_offers"]:

                comparison_rows.append({

                    "Offer": offer["offer_name"],

                    "Gross Realisation": (
                        offer["gross_realisation"]
                    ),

                    "Grading Loss": (
                        offer["grading_loss"]
                    ),

                    "Total Deductions": (
                        offer["total_deductions"]
                    ),

                    "Net Realisation": (
                        offer["net_realisation"]
                    )

                })

            if comparison_rows:

                st.dataframe(
                    pd.DataFrame(comparison_rows),
                    use_container_width=True
                )

            else:

                st.info(
                    "No complete offers are available for ranking."
                )

            # Display incomplete offers.
            if result["incomplete_offers"]:

                st.warning(
                    "Some offers have missing cost information. "
                    "A final winner cannot be declared."
                )

                for offer in result["incomplete_offers"]:

                    st.write(
                        f"**{offer['offer_name']}** — "
                        f"Missing: "
                        f"{', '.join(offer['missing_fields'])}"
                    )

            # Display best option only when comparison is complete.
            elif result["best_option"]:

                st.success(
                    "Best option based on entered costs: "
                    f"{result['best_option']['offer_name']}"
                )

        except Exception as error:

            st.error(
                f"Something went wrong: {error}"
            )