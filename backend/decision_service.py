from backend.calculation_engine import calculate_net_realisation
from backend.comparison_engine import compare_offers


def process_offer(offer):
    result = calculate_net_realisation(
        quantity=offer.quantity,
        quantity_unit=offer.quantity_unit,

        price=offer.price,
        price_unit=offer.price_unit,

        grading_deduction_percent=offer.grading_deduction_percent,

        commission_inr=offer.commission_inr,
        transport_inr=offer.transport_inr,

        loading_unloading_inr=offer.loading_unloading_inr,
        other_costs_inr=offer.other_costs_inr
    )

    result["offer_id"] = offer.offer_id
    result["offer_name"] = offer.offer_name
    result["crop"] = offer.crop
    result["distance_km"] = offer.distance_km

    # Preserve the original sources alongside the calculation.
    result["sources"] = {
        field: source.model_dump()
        for field, source in offer.sources.items()
    }

    return result


def compare_all_offers(offers):
    processed_offers = []

    for offer in offers:
        result = process_offer(offer)
        processed_offers.append(result)

    comparison = compare_offers(processed_offers)

    return comparison