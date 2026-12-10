from backend.quote_service import process_quotation


image_path = r"D:\Downloads\12.png"

try:

    quote = process_quotation(image_path)

    print("\n========== AGRITRADE AI ==========")

    print("\nVALIDATED BUYER QUOTATION")

    print("Buyer:", quote.buyer_name)
    print("Crop:", quote.crop)
    print("Price:", quote.price)
    print("Price Unit:", quote.price_unit)

    print(
        "Grading Deduction:",
        quote.grading_deduction_percent
    )

    print("\nMISSING INFORMATION")

    fields = [
        "commission_inr",
        "transport_inr",
        "loading_unloading_inr",
        "other_costs_inr"
    ]

    for field in fields:

        if getattr(quote, field) is None:
            print("-", field)

    print("\nQuotation processed successfully!")

except Exception as error:

    print("\nQuotation processing failed:")
    print(error)