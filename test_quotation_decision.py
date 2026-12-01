from decimal import Decimal
from backend.quote_parser import ExtractedQuote
from backend.quotation_offer_service import quotation_to_offer
from backend.decision_service import process_offer, compare_all_offers
import json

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
offer = quotation_to_offer(
    quote=quote,
    quantity=Decimal("12"),
    quantity_unit="tonne",
    offer_id="BUYER-001"
)
result = process_offer(offer)
print("\n========== DEBUG OUTPUT ==========")
print("Result type:", type(result))
print("Raw result:")
print(result)
print("\nResult keys:")
if isinstance(result, dict):
    print(list(result.keys()))
else:
    print("Result is not a dictionary")

print("\n========== OFFER CALCULATION ==========")
print(json.dumps(result, indent=4, default=str))
print("\nAvailable result keys:")
print(result.keys())
comparison = compare_all_offers([offer])
print("\n========== OFFER COMPARISON ==========")
print(json.dumps(comparison, indent=4, default=str))