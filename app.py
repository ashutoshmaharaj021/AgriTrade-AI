import os
import tempfile

from backend.quote_service import process_quotation


import streamlit as st
import pandas as pd

from backend.data_models import OfferInput, SourceReference
from backend.decision_service import compare_all_offers

from PIL import Image


# Page configuration
st.set_page_config(
    page_title="AgriTrade AI",
    page_icon="🌾",
    layout="wide"
)


# Application heading
st.title("🌾 AgriTrade AI")

st.subheader("Farmer Cooperative Sale Decision Support")

st.write(
    "Compare selling offers, calculate net realisation, "
    "and identify missing cost information."
)

st.divider()

# Buyer quotation image upload

st.header("📷 Upload Buyer Quotation")

st.header("📄 AI Quotation Extraction")

uploaded_quote = st.file_uploader(
    "Upload a buyer quotation or receipt",
    type=["jpg", "jpeg", "png"]
)

if uploaded_quote is not None:

    st.image(
        uploaded_quote,
        caption="Uploaded Quotation",
        use_container_width=True
    )

    if st.button("Extract Quotation Details"):

        temp_path = None

        try:
            # Create a temporary image file.
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=os.path.splitext(uploaded_quote.name)[1]
            ) as temp_file:

                temp_file.write(uploaded_quote.getvalue())
                temp_path = temp_file.name

            # Process quotation using our AI pipeline.
            with st.spinner("AI is extracting quotation details..."):

                quote = process_quotation(temp_path)

                st.session_state.extracted_quote = quote.model_dump()

            st.success("Quotation extracted successfully!")

        except Exception as error:

            st.error(f"Quotation processing failed: {error}")

        finally:

            # Delete temporary file.
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)


# Display extracted quotation details.
if "extracted_quote" in st.session_state:

    st.subheader("Extracted Quotation Details")

    quote_data = st.session_state.extracted_quote

    st.write("**Buyer:**", quote_data.get("buyer_name"))
    st.write("**Crop:**", quote_data.get("crop"))
    st.write("**Price:**", quote_data.get("price"))
    st.write("**Price Unit:**", quote_data.get("price_unit"))
    st.write(
        "**Grading Deduction:**",
        quote_data.get("grading_deduction_percent"),
        "%"
    )

    st.write("**Commission:**", quote_data.get("commission_inr"))
    st.write("**Transport:**", quote_data.get("transport_inr"))
    st.write(
        "**Loading/Unloading:**",
        quote_data.get("loading_unloading_inr")
    )
    st.write("**Other Costs:**", quote_data.get("other_costs_inr"))

    st.info(
        "Please verify all extracted values against the original quotation."
    )

if uploaded_quote is not None:

    image = Image.open(uploaded_quote)

    st.image(
        image,
        caption="Uploaded Buyer Quotation",
        use_container_width=True
    )

    st.success("Quotation uploaded successfully!")

    st.write("File Name:", uploaded_quote.name)
    st.write("Image Format:", image.format)
    st.write("Image Dimensions:", image.size)

# Store offers during the current session
if "offers" not in st.session_state:
    st.session_state.offers = []


# Offer input form
st.header("1. Enter Selling Offer")

with st.form("offer_form"):

    col1, col2 = st.columns(2)

    with col1:
        offer_id = st.text_input("Offer ID", value=f"OFFER_{len(st.session_state.offers) + 1}")
        offer_name = st.text_input("Buyer / Mandi Name")
        crop = st.text_input("Crop Name", value="Onion")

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

    submitted = st.form_submit_button("Add Selling Offer")


    if submitted:

        if not offer_name.strip():
            st.error("Please enter the buyer or mandi name.")

        else:

            new_offer = OfferInput(
                offer_id=offer_id,
                offer_name=offer_name,
                crop=crop,

                quantity=quantity,
                quantity_unit=quantity_unit,

                price=price,
                price_unit=price_unit,

                grading_deduction_percent=grading,

                commission_inr=cost_values["commission_inr"],
                transport_inr=cost_values["transport_inr"],
                loading_unloading_inr=cost_values["loading_unloading_inr"],
                other_costs_inr=cost_values["other_costs_inr"],

                distance_km=distance,

                sources={
                    "price": SourceReference(
                        source_type="manual",
                        source_name="Manual user entry"
                    )
                }
            )

            st.session_state.offers.append(new_offer)

            st.success(f"{offer_name} added successfully!")


# Display added offers
st.divider()

st.header("2. Added Selling Offers")

if st.session_state.offers:

    offer_table = []

    for offer in st.session_state.offers:

        offer_table.append({
            "Offer": offer.offer_name,
            "Crop": offer.crop,
            "Quantity": f"{offer.quantity} {offer.quantity_unit}",
            "Price": f"₹{offer.price}/{offer.price_unit}",
            "Distance": f"{offer.distance_km} km"
        })

    st.dataframe(
        pd.DataFrame(offer_table),
        use_container_width=True
    )

    if st.button("Clear All Offers"):
        st.session_state.offers = []
        st.rerun()

else:
    st.info("No offers added yet. Enter an offer above.")


# Comparison section
st.divider()

st.header("3. Compare Selling Offers")

if st.button("Calculate and Compare", type="primary"):

    if len(st.session_state.offers) < 2:

        st.warning("Please add at least two selling offers.")

    else:

        try:

            result = compare_all_offers(
                st.session_state.offers
            )

            st.subheader("Comparison Results")

            st.write(
                "Comparison Status:",
                result["comparison_status"].upper()
            )

            comparison_rows = []

            for offer in result["ranked_offers"]:

                comparison_rows.append({
                    "Offer": offer["offer_name"],
                    "Gross Realisation": offer["gross_realisation"],
                    "Grading Loss": offer["grading_loss"],
                    "Total Deductions": offer["total_deductions"],
                    "Net Realisation": offer["net_realisation"]
                })

            if comparison_rows:

                st.dataframe(
                    pd.DataFrame(comparison_rows),
                    use_container_width=True
                )

            else:
                st.info("No complete offers are available for ranking.")

            if result["incomplete_offers"]:

                st.warning(
                    "Some offers have missing cost information. "
                    "A final winner cannot be declared."
                )

                for offer in result["incomplete_offers"]:

                    st.write(
                        f"**{offer['offer_name']}** — "
                        f"Missing: {', '.join(offer['missing_fields'])}"
                    )

            elif result["best_option"]:

                st.success(
                    f"Best option based on entered costs: "
                    f"{result['best_option']['offer_name']}"
                )

        except Exception as error:

            st.error(f"Something went wrong: {error}")