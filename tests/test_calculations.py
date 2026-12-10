from backend.calculation_engine import calculate_net_realisation


result = calculate_net_realisation(

    quantity=12,
    quantity_unit="tonne",

    price=19,
    price_unit="kg",

    grading_deduction_percent=5,

    commission_inr=1000,
    transport_inr=2000,
    loading_unloading_inr=500,
    other_costs_inr=500

)

print("\n========== AGRITRADE AI ==========")

for key, value in result.items():

    print(f"{key}: {value}")

print("==================================")