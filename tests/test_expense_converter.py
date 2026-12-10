from backend.expense_converter import convert_expense_to_total


quantity = 12
quantity_unit = "tonne"

transport = convert_expense_to_total(
    0.50,
    "inr_per_kg",
    quantity,
    quantity_unit
)

loading = convert_expense_to_total(
    0.25,
    "inr_per_kg",
    quantity,
    quantity_unit
)

other_costs = convert_expense_to_total(
    0.10,
    "inr_per_kg",
    quantity,
    quantity_unit
)

print("Transport:", transport)
print("Loading:", loading)
print("Other Costs:", other_costs)

print("Total Expenses:", transport + loading + other_costs)