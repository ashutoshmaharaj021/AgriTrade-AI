def compare_offers(offers):

    complete_offers = []

    incomplete_offers = []

    for offer in offers:

        if offer["status"] == "complete":

            complete_offers.append(offer)

        else:

            incomplete_offers.append(offer)

    # Sort complete offers by net realisation

    ranked_offers = sorted(
        complete_offers,
        key=lambda x: x["net_realisation"],
        reverse=True
    )

    # Identify the best available option

    best_option = None

    if ranked_offers:

        best_option = ranked_offers[0]

    return {

        "total_offers": len(offers),

        "complete_offers": len(complete_offers),

        "incomplete_offers": len(incomplete_offers),

        "ranked_offers": ranked_offers,

        "best_option": best_option,

        "comparison_status": (
            "completed" if not incomplete_offers
            else "partial"
        )
    }