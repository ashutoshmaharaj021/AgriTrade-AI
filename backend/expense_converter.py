from decimal import Decimal


def convert_expense_to_total(
    amount,
    expense_unit,
    quantity,
    quantity_unit
):

    if amount is None:
        return None

    amount = Decimal(str(amount))
    quantity = Decimal(str(quantity))

    if amount < 0:
        raise ValueError("Expense cannot be negative")

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    quantity_unit = quantity_unit.lower().strip()
    expense_unit = expense_unit.lower().strip()

    # Convert FPO quantity into kilograms and quintals.
    quantity_factors = {
        "kg": Decimal("1"),
        "quintal": Decimal("100"),
        "tonne": Decimal("1000")
    }

    if quantity_unit not in quantity_factors:
        raise ValueError("Unsupported quantity unit")

    quantity_kg = quantity * quantity_factors[quantity_unit]

    quantity_quintal = quantity_kg / Decimal("100")

    # Convert expense into total INR.
    if expense_unit == "inr":
        return amount

    elif expense_unit == "inr_per_kg":
        return amount * quantity_kg

    elif expense_unit == "inr_per_quintal":
        return amount * quantity_quintal

    else:
        raise ValueError("Unsupported expense unit")