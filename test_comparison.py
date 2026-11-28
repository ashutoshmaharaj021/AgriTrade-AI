from backend.comparison_engine import compare_offers

offers = [

    {
        "name": "Mandi A",
        "status": "complete",
        "net_realisation": 210000
    },

    {
        "name": "Private Buyer",
        "status": "complete",
        "net_realisation": 212600
    },

    {
        "name": "Mandi B",
        "status": "complete",
        "net_realisation": 234000
    }

]

result = compare_offers(offers)

print("\n====== AGRITRADE COMPARISON ======")

print("Total Offers:", result["total_offers"])

print("Comparison Status:", result["comparison_status"])

print("\nRankings:")

for index, offer in enumerate(result["ranked_offers"], start=1):

    print(
        index,
        offer["name"],
        "₹",
        offer["net_realisation"]
    )

print("\nBest Option:")

print(result["best_option"]["name"])

print("=================================")