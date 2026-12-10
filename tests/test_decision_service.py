from backend.data_models import OfferInput
from backend.decision_service import compare_all_offers


offers = [
    OfferInput(
        offer_id="MANDI_A",
        offer_name="Mandi A",
        crop="Onion",
        quantity=12,
        quantity_unit="tonne",
        price=1850,
        price_unit="quintal",
        grading_deduction_percent=0,
        commission_inr=1000,
        transport_inr=3000,
        loading_unloading_inr=500,
        other_costs_inr=500,
        distance_km=40
    ),

    OfferInput(
        offer_id="BUYER_001",
        offer_name="Private Buyer",
        crop="Onion",
        quantity=12,
        quantity_unit="tonne",
        price=19,
        price_unit="kg",
        grading_deduction_percent=5,
        commission_inr=0,
        transport_inr=0,
        loading_unloading_inr=0,
        other_costs_inr=0,
        distance_km=0
    ),

    OfferInput(
        offer_id="MANDI_B",
        offer_name="Mandi B",
        crop="Onion",
        quantity=12,
        quantity_unit="tonne",
        price=2050,
        price_unit="quintal",
        grading_deduction_percent=0,
        commission_inr=None,
        transport_inr=None,
        loading_unloading_inr=None,
        other_costs_inr=None,
        distance_km=140
    )
]


result = compare_all_offers(offers)

print("\n========== AGRITRADE AI ==========")

print("Comparison Status:", result["comparison_status"])

print("\nRanked Offers:")

for offer in result["ranked_offers"]:
    print(
        offer["offer_name"],
        "-> Net Realisation: ₹",
        offer["net_realisation"]
    )

print("\nProvisional Leader:")

if result["provisional_leader"]:
    print(result["provisional_leader"]["offer_name"])

print("\nFinal Best Option:")

if result["best_option"]:
    print(result["best_option"]["offer_name"])
else:
    print("Cannot declare a final winner. Some costs are missing.")

print("\nIncomplete Offers:")

for offer in result["incomplete_offers"]:
    print(offer["offer_name"], "->", offer["missing_fields"])