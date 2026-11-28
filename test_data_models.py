from backend.data_models import OfferInput, SourceReference


buyer_offer = OfferInput(
    offer_id="BUYER_001",
    offer_name="Private Buyer",
    crop="Onion",

    quantity=12,
    quantity_unit="tonne",

    price=19,
    price_unit="kg",

    grading_deduction_percent=5,

    commission_inr=None,
    transport_inr=None,
    loading_unloading_inr=None,
    other_costs_inr=None,

    distance_km=0,

    sources={
        "price": SourceReference(
            source_type="image",
            source_name="buyer_quote.jpg",
            extracted_text="Buyer offered Rs. 19 per kg"
        ),

        "grading_deduction_percent": SourceReference(
            source_type="image",
            source_name="buyer_quote.jpg",
            extracted_text="5 percent grading deduction"
        )
    }
)


print("Offer Name:", buyer_offer.offer_name)
print("Crop:", buyer_offer.crop)
print("Quantity:", buyer_offer.quantity, buyer_offer.quantity_unit)
print("Price:", buyer_offer.price, "per", buyer_offer.price_unit)

print("\nSource of Price:")
print(buyer_offer.sources["price"].source_name)

print("\nMissing Costs:")

for field in [
    "commission_inr",
    "transport_inr",
    "loading_unloading_inr",
    "other_costs_inr"
]:
    if getattr(buyer_offer, field) is None:
        print("-", field)