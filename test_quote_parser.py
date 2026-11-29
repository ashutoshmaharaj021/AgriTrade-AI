from backend.quote_parser import parse_quote_response


sample_response = """
{
    "buyer_name": "Sharma Traders",
    "crop": "Onion",
    "price": 19,
    "price_unit": "kg",
    "grading_deduction_percent": 5,
    "commission_inr": null,
    "transport_inr": null,
    "loading_unloading_inr": null,
    "other_costs_inr": null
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

    print("\nMissing Information:")

    for field in [
        "commission_inr",
        "transport_inr",
        "loading_unloading_inr",
        "other_costs_inr"
    ]:

        if getattr(quote, field) is None:
            print("-", field)

except ValueError as error:

    print("Validation Error:", error)