from backend.nexus_client import generate_text


prompt = """
You are an agricultural assistant.

Explain why an FPO should compare net realisation
instead of only comparing the selling price.
Answer in three simple sentences.
"""


try:

    result = generate_text(prompt)

    print("\nNEXUS API RESPONSE")
    print("------------------")
    print(result)

except Exception as error:

    print("API connection failed:")
    print(error)