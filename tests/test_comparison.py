from backend.comparison_engine import compare_offers

offers = [
    {
        "name": "Mandi A",
        "status": "complete",
        "net_realisation": 210000
    },
    {
        "name": "Buyer",
        "status": "complete",
        "net_realisation": 212600
    },
    {
        "name": "Mandi B",
        "status": "incomplete",
        "net_realisation": None
    }
]

result = compare_offers(offers)

print("Comparison Status:", result["comparison_status"])
print("Provisional Leader:", result["provisional_leader"]["name"])
print("Final Best Option:", result["best_option"])
print("Incomplete Offers:")

for offer in result["incomplete_offers"]:
    print("-", offer["name"])