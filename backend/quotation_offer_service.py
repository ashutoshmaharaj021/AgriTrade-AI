from decimal import Decimal

from backend.data_models import OfferInput, SourceReference
from backend.expense_converter import convert_expense_to_total
from backend.unit_converter import (
    convert_price_to_quintal,
    convert_quantity_to_quintal
)


def quotation_to_offer(
    quote,
    quantity,
    quantity_unit,
    offer_id,
    transport_manual=None,
    commission_manual=None,
    loading_manual=None,
    other_costs_manual=None
):

    quantity = Decimal(str(quantity))

    # Calculate gross realisation using Python.
    quantity_quintal = convert_quantity_to_quintal(
        quantity,
        quantity_unit
    )

    price_per_quintal = convert_price_to_quintal(
        quote.price,
        quote.price_unit
    )

    gross_realisation = quantity_quintal * price_per_quintal

    # Convert normal fixed expenses into total rupee amounts.
    def get_expense(amount, unit, manual_value):

        if manual_value is not None:
            return Decimal(str(manual_value))

        if amount is None:
            return None

        if unit is None:
            raise ValueError(
                "Expense unit is missing. Please verify the quotation."
            )

        return convert_expense_to_total(
            amount,
            unit,
            quantity,
            quantity_unit
        )

    # Handle percentage-based commission separately.
    def get_commission():

        if commission_manual is not None:
            return Decimal(str(commission_manual))

        if quote.commission_amount is None:
            return None

        if quote.commission_unit == "percent":

            percentage = Decimal(str(quote.commission_amount))

            return (
                gross_realisation
                * percentage
                / Decimal("100")
            )

        return get_expense(
            quote.commission_amount,
            quote.commission_unit,
            None
        )

    commission = get_commission()

    transport = get_expense(
        quote.transport_amount,
        quote.transport_unit,
        transport_manual
    )

    loading = get_expense(
        quote.loading_unloading_amount,
        quote.loading_unloading_unit,
        loading_manual
    )

    other_costs = get_expense(
        quote.other_costs_amount,
        quote.other_costs_unit,
        other_costs_manual
    )

    # Create the final selling offer.
    offer = OfferInput(
        offer_id=offer_id,
        offer_name=quote.buyer_name or "Unknown Buyer",
        crop=quote.crop or "Unknown Crop",

        quantity=quantity,
        quantity_unit=quantity_unit,

        price=quote.price,
        price_unit=quote.price_unit,

        grading_deduction_percent=quote.grading_deduction_percent,

        commission_inr=commission,
        transport_inr=transport,
        loading_unloading_inr=loading,
        other_costs_inr=other_costs,

        sources={
            "quotation": SourceReference(
                source_type="image",
                source_name="Uploaded Buyer Quotation"
            )
        }
    )

    return offer