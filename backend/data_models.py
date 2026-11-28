from decimal import Decimal
from typing import Optional, Literal
from pydantic import BaseModel, Field


class SourceReference(BaseModel):
    source_type: Literal["text", "image", "voice", "manual"]

    source_name: str

    extracted_text: Optional[str] = None


class OfferInput(BaseModel):
    offer_id: str

    offer_name: str

    crop: str

    quantity: Decimal = Field(gt=0)

    quantity_unit: Literal["kg", "quintal", "tonne"]

    price: Decimal = Field(ge=0)

    price_unit: Literal["kg", "quintal", "tonne"]

    grading_deduction_percent: Optional[Decimal] = Field(
        default=None,
        ge=0,
        le=100
    )

    commission_inr: Optional[Decimal] = Field(default=None, ge=0)

    transport_inr: Optional[Decimal] = Field(default=None, ge=0)

    loading_unloading_inr: Optional[Decimal] = Field(default=None, ge=0)

    other_costs_inr: Optional[Decimal] = Field(default=None, ge=0)

    distance_km: Optional[Decimal] = Field(default=None, ge=0)

    sources: dict[str, SourceReference] = Field(default_factory=dict)