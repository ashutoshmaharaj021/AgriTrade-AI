from backend.quote_service import process_text_quotation


quotation = """
Buyer: Sharma Traders
Crop: Onion
Price: Rs. 19 per kg
Grading Deduction: 5%
Commission: 2%
Transport: Rs. 500
Loading and Unloading: Rs. 200
Other Costs: Not Applicable
"""

try:

    result = process_text_quotation(quotation)

    print("\nEXTRACTED QUOTATION")
    print("-------------------")

    print("Buyer:", result.buyer_name)
    print("Crop:", result.crop)
    print("Price:", result.price)
    print("Price Unit:", result.price_unit)
    print("Grading:", result.grading_deduction_percent)

    print("Commission:", result.commission_amount)
    print("Commission Unit:", result.commission_unit)

    print("Transport:", result.transport_amount)
    print("Transport Unit:", result.transport_unit)

    print("Loading:", result.loading_unloading_amount)
    print("Loading Unit:", result.loading_unloading_unit)

    print("Other Costs:", result.other_costs_amount)
    print("Other Costs Unit:", result.other_costs_unit)

except Exception as error:

    print("ERROR:", error)