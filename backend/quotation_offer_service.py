from backend.data_models import OfferInput, SourceReference
from backend.expense_converter import convert_expense_to_total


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

    def get_expense(amount, unit, manual_value):

        if manual_value is not None:
            return manual_value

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

    commission = get_expense(
        quote.commission_amount,
        quote.commission_unit,
        commission_manual
    )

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

    other = get_expense(
        quote.other_costs_amount,
        quote.other_costs_unit,
        other_costs_manual
    )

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
        other_costs_inr=other,
        sources={
            "quotation": SourceReference(
                source_type="image",
                source_name="Uploaded Buyer Quotation"
            )
        }
    )

    return offer