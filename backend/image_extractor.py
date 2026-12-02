import base64
import mimetypes

from pathlib import Path
from backend.nexus_client import client


def extract_quote(image_path):

    image_path = Path(image_path)

    # Check whether the image exists
    if not image_path.exists():
        raise FileNotFoundError("Quotation image not found.")

    # Identify image format
    mime_type, _ = mimetypes.guess_type(str(image_path))

    if mime_type not in ["image/jpeg", "image/png"]:
        raise ValueError(
            "Only JPG, JPEG and PNG images are supported."
        )

    # Read and encode image
    with open(image_path, "rb") as image_file:
        image_data = base64.b64encode(
            image_file.read()
        ).decode("utf-8")

    # Extraction instructions
    prompt = """
You are an agricultural quotation data extraction assistant.

Read the uploaded quotation image carefully.

Extract the following information:

1. buyer_name
2. crop
3. price
4. price_unit
5. grading_deduction_percent

6. commission_amount
7. commission_unit

8. transport_amount
9. transport_unit

10. loading_unloading_amount
11. loading_unloading_unit

12. other_costs_amount
13. other_costs_unit


OUTPUT FORMAT:

Return ONLY one valid JSON object.

Do not return Markdown.
Do not use ```json code fences.
Do not add explanations before or after the JSON.


Use this exact structure:

{
    "buyer_name": null,
    "crop": null,
    "price": null,
    "price_unit": null,
    "grading_deduction_percent": null,

    "commission_amount": null,
    "commission_unit": null,

    "transport_amount": null,
    "transport_unit": null,

    "loading_unloading_amount": null,
    "loading_unloading_unit": null,

    "other_costs_amount": null,
    "other_costs_unit": null
}


EXTRACTION RULES:

PRICE UNIT:
Allowed values:
- kg
- quintal
- tonne

Examples:
"Rs. 19 per Kg" means price = 19 and price_unit = "kg".

GRADING:
Extract the numeric percentage only.

Example:
"5%" means grading_deduction_percent = 5.

EXPENSE UNITS:

Allowed values:
- inr
- inr_per_kg
- inr_per_quintal

COMMISSION:
If commission is expressed as a percentage:
- Extract its numeric value.
- Set commission_unit = "percent".

Example:
"Commission: 2%" means:
commission_amount = 2
commission_unit = "percent".

If commission is a fixed amount:
- Use commission_unit = "inr".

If charged per kilogram:
- Use commission_unit = "inr_per_kg".

If charged per quintal:
- Use commission_unit = "inr_per_quintal".

TRANSPORT, LOADING AND OTHER COSTS:

Preserve the original units.

Examples:
"Transport: Rs. 0.50/kg"
means:
transport_amount = 0.50
transport_unit = "inr_per_kg".

"Loading: Rs. 500"
means:
loading_unloading_amount = 500
loading_unloading_unit = "inr".

MISSING INFORMATION:

- Never invent missing values.
- Return null when information is unavailable.
- If explicitly marked Not Applicable, return amount = 0 and unit = "inr".
- Never perform calculations.
- Never convert percentages into rupee amounts.
- Return numeric values as JSON numbers, not strings.
"""

    # Send image to Nexus
    response = client.chat.completions.create(
        model="gemma-4-e2b",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": (
                                f"data:{mime_type};base64,{image_data}"
                            )
                        }
                    }
                ]
            }
        ]
    )

    # Get AI response
    raw_response = response.choices[0].message.content

    if not raw_response:
        raise ValueError(
            "AI returned an empty quotation extraction response."
        )

    return raw_response