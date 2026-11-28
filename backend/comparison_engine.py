def compare_offers(offers):
    complete_offers = []
    incomplete_offers = []

    for offer in offers:
        if offer["status"] == "complete":
            complete_offers.append(offer)
        else:
            incomplete_offers.append(offer)

    ranked_offers = sorted(
        complete_offers,
        key=lambda x: x["net_realisation"],
        reverse=True
    )

    provisional_leader = ranked_offers[0] if ranked_offers else None

    # A final winner is declared only when every offer is complete.
    best_option = None

    if not incomplete_offers and ranked_offers:
        best_option = ranked_offers[0]

    return {
        "total_offers": len(offers),
        "complete_offers": complete_offers,
        "incomplete_offers": incomplete_offers,
        "ranked_offers": ranked_offers,
        "provisional_leader": provisional_leader,
        "best_option": best_option,
        "comparison_status": (
            "completed" if not incomplete_offers else "partial"
        )
    }