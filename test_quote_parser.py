from backend.quote_parser import parse_quote_response


sample_response = """
{
    "buyer_name": "Sharma Traders",
    "crop": "Onion",
    "price": 19,
    "price_unit": "kg",
    "grading_deduction_percent": 5,

    "commission_amount": 2,
    "commission_unit": "percent",

    "transport_amount": 0.50,
    "transport_unit": "inr_per_kg",

    "loading_unloading_amount": 0.25,
    "loading_unloading_unit": "inr_per_kg",

    "other_costs_amount": 0.10,
    "other_costs_unit": "inr_per_kg"
}


"""


try:

    quote = parse_quote_response(sample_response)

    print("\n========== VALIDATED QUOTATION ==========")

    print("Buyer:", quote.buyer_name)
    print("Crop:", quote.crop)
    print("Price:", quote.price)
    print("Price Unit:", quote.price_unit)
    print("Grading:", quote.grading_deduction_percent)

    print("\n========== EXPENSE DETAILS ==========")

    print("Commission:", quote.commission_amount)
    print("Commission Unit:", quote.commission_unit)

    print("Transport:", quote.transport_amount)
    print("Transport Unit:", quote.transport_unit)

    print("Loading/Unloading:", quote.loading_unloading_amount)
    print("Loading Unit:", quote.loading_unloading_unit)

    print("Other Costs:", quote.other_costs_amount)
    print("Other Costs Unit:", quote.other_costs_unit)

    print("\n========== MISSING INFORMATION ==========")

    fields = [
        "buyer_name",
        "crop",
        "price",
        "price_unit",
        "grading_deduction_percent",
        "commission_amount",
        "commission_unit",
        "transport_amount",
        "transport_unit",
        "loading_unloading_amount",
        "loading_unloading_unit",
        "other_costs_amount",
        "other_costs_unit"
    ]

    missing_fields = []

    for field in fields:

        if getattr(quote, field) is None:
            missing_fields.append(field)

    if missing_fields:

        for field in missing_fields:
            print("-", field)

    else:
        print("No missing information!")

except Exception as error:

    print("Validation Error:", error)