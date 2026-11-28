from backend.calculation_engine import calculate_net_realisation


result = calculate_net_realisation(

    quantity=12,
    quantity_unit="tonne",

    price=19,
    price_unit="kg",

    grading_deduction_percent=5,

    commission_inr=None,
    transport_inr=None,
    loading_unloading_inr=None,
    other_costs_inr=None

)

print("\n========== AGRITRADE AI ==========")

print("Status:", result["status"])

print("Gross Realisation:", result["gross_realisation"])

print("Missing Fields:", result["missing_fields"])

print("Net Realisation:", result["net_realisation"])

print("==================================")