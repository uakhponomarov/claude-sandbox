"""Step 1: the shape of the data."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LineItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str
    amount: float


class Invoice(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_type: Literal["invoice", "receipt", "other"]
    other_type: str | None = Field(description="What it is if document_type is other, else null")
    vendor: str | None = Field(description="Company that is paid, or null")
    invoice_number: str | None = Field(description="Copied exactly, or null if there is none")
    date: str | None = Field(
        description="YYYY-MM-DD, or null if missing or ambiguous",
        pattern=r"^\d{4}-\d{2}-\d{2}$",
    )
    currency: Literal["EUR", "USD", "GBP", "unclear"]
    line_items: list[LineItem] = Field(description="Without tax and total lines")
    tax: float | None = Field(description="0 if the text says no tax, null if not mentioned")
    stated_total: float | None = Field(
        description="Total as written, even if it looks wrong. Do not calculate it"
    )
