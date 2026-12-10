from decimal import Decimal

from backend.quote_parser import ExtractedQuote
from backend.quotation_offer_service import quotation_to_offer


# Simulate quotation data already extracted by AI.
quote = ExtractedQuote(
    buyer_name="Sharma Traders",
    crop="Onion",
    price=Decimal("19"),
    price_unit="kg",
    grading_deduction_percent=Decimal("5"),

    commission_amount=Decimal("0"),
    commission_unit="inr",

    transport_amount=Decimal("0.50"),
    transport_unit="inr_per_kg",

    loading_unloading_amount=Decimal("0.25"),
    loading_unloading_unit="inr_per_kg",

    other_costs_amount=Decimal("0.10"),
    other_costs_unit="inr_per_kg"
)


# Convert quotation into an OfferInput object.
offer = quotation_to_offer(
    quote=quote,
    quantity=Decimal("12"),
    quantity_unit="tonne",
    offer_id="BUYER-001"
)


# Display the converted offer.
print("\n========== CONVERTED OFFER ==========")

print("Buyer:", offer.offer_name)
print("Crop:", offer.crop)

print("Quantity:", offer.quantity, offer.quantity_unit)

print("Price:", offer.price, offer.price_unit)

print("Grading Deduction:", offer.grading_deduction_percent)

print("\n========== TOTAL EXPENSES ==========")

print("Commission:", offer.commission_inr)
print("Transport:", offer.transport_inr)
print("Loading:", offer.loading_unloading_inr)
print("Other Costs:", offer.other_costs_inr)

print("\n========== SOURCE INFORMATION ==========")

print(offer.sources)

print("\nQuotation successfully converted into OfferInput!")