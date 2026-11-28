from decimal import Decimal

from backend.unit_converter import (
    convert_price_to_quintal,
    convert_quantity_to_quintal
)


def calculate_net_realisation(
    quantity,
    quantity_unit,
    price,
    price_unit,
    grading_deduction_percent=None,
    commission_inr=None,
    transport_inr=None,
    loading_unloading_inr=None,
    other_costs_inr=None
):

    # STEP 1: Convert quantity into quintals

    quantity_quintal = convert_quantity_to_quintal(
        quantity, quantity_unit
    )

    quantity_quintal = Decimal(str(quantity_quintal))

    if quantity_quintal <= 0:
        raise ValueError("Quantity must be greater than zero")

    # STEP 2: Convert selling price into INR/quintal

    price_per_quintal = convert_price_to_quintal(
        price, price_unit
    )

    price_per_quintal = Decimal(str(price_per_quintal))

    if price_per_quintal < 0:
        raise ValueError("Price cannot be negative")

    # STEP 3: Calculate gross realisation

    gross_realisation = quantity_quintal * price_per_quintal

    # STEP 4: Identify missing information

    missing_fields = []

    required_fields = {
        "grading_deduction_percent": grading_deduction_percent,
        "commission_inr": commission_inr,
        "transport_inr": transport_inr,
        "loading_unloading_inr": loading_unloading_inr,
        "other_costs_inr": other_costs_inr
    }

    for field, value in required_fields.items():

        if value is None:
            missing_fields.append(field)

    # STEP 5: Stop if information is incomplete

    if missing_fields:

        return {
            "status": "incomplete",
            "quantity_quintal": quantity_quintal,
            "price_per_quintal": price_per_quintal,
            "gross_realisation": gross_realisation,
            "missing_fields": missing_fields,
            "net_realisation": None
        }

    # STEP 6: Convert financial inputs into Decimal

    grading = Decimal(str(grading_deduction_percent))

    commission = Decimal(str(commission_inr))
    transport = Decimal(str(transport_inr))
    loading = Decimal(str(loading_unloading_inr))
    other = Decimal(str(other_costs_inr))

    # STEP 7: Validate deductions

    if not Decimal("0") <= grading <= Decimal("100"):
        raise ValueError("Grading deduction must be between 0 and 100")

    costs = [commission, transport, loading, other]

    if any(cost < 0 for cost in costs):
        raise ValueError("Costs cannot be negative")

    # STEP 8: Calculate grading loss

    grading_loss = (
        gross_realisation * grading / Decimal("100")
    )

    # STEP 9: Calculate total deductions

    total_deductions = (
        grading_loss
        + commission
        + transport
        + loading
        + other
    )

    # STEP 10: Calculate net realisation

    net_realisation = gross_realisation - total_deductions

    # STEP 11: Return calculated results

    return {

        "status": "complete",

        "quantity_quintal": quantity_quintal,

        "price_per_quintal": price_per_quintal,

        "gross_realisation": gross_realisation,

        "grading_loss": grading_loss,

        "commission": commission,

        "transport": transport,

        "loading_unloading": loading,

        "other_costs": other,

        "total_deductions": total_deductions,

        "net_realisation": net_realisation,

        "net_realisation_per_quintal": (
            net_realisation / quantity_quintal
        )
    }