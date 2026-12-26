"""Lab 3: structured output with validation and a bounded retry."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ExtractionError(Exception):
    """No trustworthy result could be produced."""


class Ticket(BaseModel):
    model_config = ConfigDict(extra="forbid")  # gives additionalProperties: false

    intent: Literal["refund", "order_status", "other"] = Field(
        description="Use 'other' when neither of the first two clearly fits"
    )
    summary: str = Field(description="One sentence")
    # TODO 1: add order_id: a string or null. Give it a description saying to use
    #         null when the email has no order id. Do not set a default, so the
    #         key stays required and the model must decide.


def check_against_source(ticket: Ticket, email: str) -> str | None:
    """Return a problem description, or None. A schema cannot catch invented values."""
    # TODO 2: if ticket.order_id is set but does not appear in the email, say so.
    raise NotImplementedError("Lab 3")


def extract_ticket(client, model: str, email: str, max_attempts: int = 2) -> Ticket:
    # TODO 3: call client.messages.create(..., max_tokens=16000, output_config={
    #           "format": {"type": "json_schema", "schema": Ticket.model_json_schema()}})
    #         and put the email inside <email> tags in the prompt.
    # TODO 4: if stop_reason is not "end_turn", raise ExtractionError. Do not parse
    #         cut-off or refused output.
    # TODO 5: parse the last text block with Ticket.model_validate_json, then call
    #         check_against_source.
    # TODO 6: on a problem, append the assistant reply and a user message that names
    #         the exact problem, then retry. After max_attempts raise ExtractionError.
    raise NotImplementedError("Lab 3")
