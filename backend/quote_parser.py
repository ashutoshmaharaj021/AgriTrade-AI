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


# -----------------------------------------
# PRICE UNIT NORMALIZATION
# -----------------------------------------

def normalize_price_unit(unit):

    if unit is None:
        return None

    if not isinstance(unit, str):
        return unit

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


# -----------------------------------------
# EXPENSE UNIT NORMALIZATION
# -----------------------------------------

def normalize_expense_unit(unit):

    if unit is None:
        return None

    if not isinstance(unit, str):
        return unit

    unit = unit.lower().strip()

    unit_mapping = {
        "inr": "inr",
        "rs": "inr",
        "₹": "inr",
        "rupees": "inr",

        "kg": "inr_per_kg",
        "/kg": "inr_per_kg",
        "per kg": "inr_per_kg",
        "rs/kg": "inr_per_kg",
        "₹/kg": "inr_per_kg",

        "quintal": "inr_per_quintal",
        "qtl": "inr_per_quintal",
        "/quintal": "inr_per_quintal",
        "per quintal": "inr_per_quintal",
        "rs/quintal": "inr_per_quintal",
        "₹/quintal": "inr_per_quintal",

        "percent": "percent",
        "%": "percent",
        "percentage": "percent"
    }

    not_applicable_values = {
        "not applicable",
        "n/a",
        "na",
        "not applicable."
    }

    if unit in not_applicable_values:
        return "inr"

    return unit_mapping.get(unit, unit)


# -----------------------------------------
# NORMALIZE EXPENSE FIELDS
# -----------------------------------------

def normalize_expense_fields(data):

    expense_fields = [
        ("commission_amount", "commission_unit"),
        ("transport_amount", "transport_unit"),
        ("loading_unloading_amount", "loading_unloading_unit"),
        ("other_costs_amount", "other_costs_unit")
    ]

    for amount_field, unit_field in expense_fields:

        unit = data.get(unit_field)

        if isinstance(unit, str):

            normalized_unit = normalize_expense_unit(unit)

            if normalized_unit == "inr" and unit.strip().lower() in {
                "not applicable",
                "n/a",
                "na",
                "not applicable."
            }:
                data[amount_field] = 0

            data[unit_field] = normalized_unit

    return data


# -----------------------------------------
# JSON RESPONSE CLEANING
# -----------------------------------------

def clean_json_response(raw_response):

    if isinstance(raw_response, dict):
        return raw_response.copy()

    if not isinstance(raw_response, str):
        raise ValueError(
            "AI response must be a JSON string or dictionary."
        )

    cleaned_response = raw_response.strip()

    if not cleaned_response:
        raise ValueError("AI returned an empty response.")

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

    try:
        extracted_data = json.loads(cleaned_response)

    except json.JSONDecodeError:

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
            ) from error

    if isinstance(extracted_data, str):

        try:
            extracted_data = json.loads(extracted_data)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"AI returned a JSON string instead of an object: {error}"
            ) from error

    if not isinstance(extracted_data, dict):
        raise ValueError(
            "Expected a JSON object, but received "
            f"{type(extracted_data).__name__}."
        )

    return extracted_data


# -----------------------------------------
# MAIN QUOTATION PARSER
# -----------------------------------------

def parse_quote_response(raw_response):

    extracted_data = clean_json_response(raw_response)

    try:

        # Normalize price unit
        if "price_unit" in extracted_data:
            extracted_data["price_unit"] = normalize_price_unit(
                extracted_data["price_unit"]
            )

        # Normalize all expense units
        extracted_data = normalize_expense_fields(
            extracted_data
        )

        # Validate extracted quotation
        validated_quote = ExtractedQuote.model_validate(
            extracted_data
        )

    except ValidationError as error:

        raise ValueError(
            f"Quotation validation failed: {error}"
        ) from error

    return validated_quote