import json
import re

from decimal import Decimal
from typing import Optional, Literal

from pydantic import BaseModel, Field, ValidationError


class ExtractedQuote(BaseModel):

    buyer_name: Optional[str] = None

    crop: Optional[str] = None

    price: Optional[Decimal] = Field(default=None, ge=0)

    price_unit: Optional[
        Literal["kg", "quintal", "tonne"]
    ] = None

    grading_deduction_percent: Optional[Decimal] = Field(
        default=None,
        ge=0,
        le=100
    )

    commission_amount: Optional[Decimal] = Field(
        default=None,
        ge=0
    )

    commission_unit: Optional[
        Literal[
            "inr",
            "inr_per_kg",
            "inr_per_quintal",
            "percent"
        ]
    ] = None

    transport_amount: Optional[Decimal] = Field(
        default=None,
        ge=0
    )

    transport_unit: Optional[
        Literal[
            "inr",
            "inr_per_kg",
            "inr_per_quintal"
        ]
    ] = None

    loading_unloading_amount: Optional[Decimal] = Field(
        default=None,
        ge=0
    )

    loading_unloading_unit: Optional[
        Literal[
            "inr",
            "inr_per_kg",
            "inr_per_quintal"
        ]
    ] = None

    other_costs_amount: Optional[Decimal] = Field(
        default=None,
        ge=0
    )

    other_costs_unit: Optional[
        Literal[
            "inr",
            "inr_per_kg",
            "inr_per_quintal"
        ]
    ] = None


def normalize_price_unit(unit):

    if unit is None:
        return None

    unit = unit.lower().strip()

    unit_mapping = {
        "kg": "kg",
        "/kg": "kg",
        "per kg": "kg",
        "₹/kg": "kg",
        "rs/kg": "kg",

        "quintal": "quintal",
        "qtl": "quintal",
        "/quintal": "quintal",
        "per quintal": "quintal",

        "tonne": "tonne",
        "ton": "tonne",
        "mt": "tonne",
        "/tonne": "tonne",
        "per tonne": "tonne"
    }

    return unit_mapping.get(unit, unit)


def clean_json_response(raw_response):

    # If the response is already a dictionary
    if isinstance(raw_response, dict):
        return raw_response

    if not isinstance(raw_response, str):
        raise ValueError(
            "AI response must be a JSON string or dictionary."
        )

    cleaned_response = raw_response.strip()

    if not cleaned_response:
        raise ValueError("AI returned an empty response.")

    # Remove Markdown code fences
    cleaned_response = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned_response,
        flags=re.IGNORECASE
    )

    cleaned_response = re.sub(
        r"\s*```$",
        "",
        cleaned_response
    )

    # First attempt: normal JSON parsing
    try:
        extracted_data = json.loads(cleaned_response)

    except json.JSONDecodeError:

        # Try extracting the JSON object from surrounding text
        start = cleaned_response.find("{")
        end = cleaned_response.rfind("}")

        if start == -1 or end == -1 or end < start:
            raise ValueError(
                "AI response does not contain a valid JSON object."
            )

        json_content = cleaned_response[start:end + 1]

        try:
            extracted_data = json.loads(json_content)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"AI returned invalid JSON: {error}"
            )

    # Handle double-encoded JSON strings
    if isinstance(extracted_data, str):

        try:
            extracted_data = json.loads(extracted_data)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"AI returned a JSON string instead of an object: {error}"
            )

    if not isinstance(extracted_data, dict):
        raise ValueError(
            "Expected a JSON object, but received "
            f"{type(extracted_data).__name__}."
        )

    return extracted_data


def parse_quote_response(raw_response):

    # Clean and decode AI response
    extracted_data = clean_json_response(raw_response)

    try:

        # Normalize price unit
        if "price_unit" in extracted_data:

            extracted_data["price_unit"] = normalize_price_unit(
                extracted_data["price_unit"]
            )

        # Validate extracted quotation
        validated_quote = ExtractedQuote.model_validate(
            extracted_data
        )

    except ValidationError as error:

        raise ValueError(
            f"Quotation validation failed: {error}"
        )

    return validated_quote