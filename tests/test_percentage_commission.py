from decimal import Decimal

from backend.quote_parser import ExtractedQuote
from backend.quotation_offer_service import quotation_to_offer
from backend.decision_service import process_offer


quote = ExtractedQuote(
    buyer_name="Sharma Traders",
    crop="Onion",
    price=Decimal("19"),
    price_unit="kg",
    grading_deduction_percent=Decimal("5"),

    commission_amount=Decimal("2"),
    commission_unit="percent",

    transport_amount=Decimal("0.50"),
    transport_unit="inr_per_kg",

    loading_unloading_amount=Decimal("0.25"),
    loading_unloading_unit="inr_per_kg",

    other_costs_amount=Decimal("0.10"),
    other_costs_unit="inr_per_kg"
)


offer = quotation_to_offer(
    quote=quote,
    quantity=Decimal("12"),
    quantity_unit="tonne",
    offer_id="TEST_001"
)


print("\n========== VERIFIED OFFER ==========")

print("Buyer:", offer.offer_name)
print("Commission:", offer.commission_inr)
print("Transport:", offer.transport_inr)
print("Loading:", offer.loading_unloading_inr)
print("Other Costs:", offer.other_costs_inr)


result = process_offer(offer)

print("\n========== FINAL CALCULATION ==========")

for key, value in result.items():
    print(f"{key}: {value}")