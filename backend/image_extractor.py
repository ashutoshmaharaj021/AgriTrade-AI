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
        raise ValueError("Only JPG, JPEG and PNG images are supported.")

    # Read and encode image
    with open(image_path, "rb") as image_file:
        image_data = base64.b64encode(image_file.read()).decode("utf-8")

    # Prepare extraction instructions
    prompt = """
    You are an agricultural quotation data extraction assistant.

    Extract all expenses with their original units.

For each expense, return two fields:
1. The numeric amount.
2. The unit.

Allowed expense units:
- inr: Total expense in rupees.
- inr_per_kg: Expense per kilogram.
- inr_per_quintal: Expense per quintal.

Required expense fields:

commission_amount
commission_unit
transport_amount
transport_unit
loading_unloading_amount
loading_unloading_unit
other_costs_amount
other_costs_unit

Commission extraction rules:

1. If commission is expressed as a percentage,
   extract the numeric percentage as commission_amount
   and set commission_unit to "percent".

2. If commission is a fixed rupee amount,
   use commission_unit = "inr".

3. If commission is charged per kilogram,
   use commission_unit = "inr_per_kg".

4. If commission is charged per quintal,
   use commission_unit = "inr_per_quintal".

5. Never convert percentages into rupee amounts.
   Never invent missing commission information.

Rules:
- Never invent missing values.
- Return null for missing information.
- If an expense is explicitly marked Not Applicable, return amount 0 and unit inr.
- Preserve the original expense unit.
- Do not perform calculations.
    """

    # Send image to Nexus
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[{
            "role":
            "user",
            "content": [{
                "type": "text",
                "text": prompt
            }, {
                "type": "image_url",
                "image_url": {
                    "url": f"data:{mime_type};base64,{image_data}"
                }
            }]
        }])

    return response.choices[0].message.content
