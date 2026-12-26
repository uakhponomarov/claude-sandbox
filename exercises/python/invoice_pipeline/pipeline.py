"""Steps 3 and 4: validate, retry, and route to a human."""

from collections.abc import Callable
from dataclasses import dataclass

from pydantic import ValidationError

from invoice_pipeline.prompt import first_prompt, retry_prompt
from invoice_pipeline.schema import Invoice

REQUIRED = ("vendor", "date", "stated_total")


@dataclass
class Result:
    invoice: Invoice | None
    attempts: int
    review: list[str]  # reasons for a human check; empty means automatic


def find_problem(invoice: Invoice, document: str) -> str | None:
    """Semantic errors that a schema cannot catch."""
    number = invoice.invoice_number
    if number and number not in document:
        return f"invoice_number {number} is not in the document"
    if invoice.stated_total is not None and invoice.line_items:
        calculated = round(sum(i.amount for i in invoice.line_items) + (invoice.tax or 0), 2)
        if abs(calculated - invoice.stated_total) > 0.01:
            return f"items plus tax are {calculated}, but stated_total is {invoice.stated_total}"
    return None


def review_reasons(invoice: Invoice) -> list[str]:
    """Missing information. A retry cannot fix it, because it is not in the document."""
    reasons = [f"{name} is missing" for name in REQUIRED if getattr(invoice, name) is None]
    if invoice.currency == "unclear":
        reasons.append("currency is unclear")
    if invoice.document_type == "other":
        reasons.append(f"unusual document: {invoice.other_type}")
    return reasons


def extract(ask: Callable[[str], dict], document: str, max_attempts: int = 2) -> Result:
    """`ask` sends a prompt to Claude and returns a dict. Tests pass a fake one."""
    prompt = first_prompt(document)
    for attempt in range(1, max_attempts + 1):
        data = ask(prompt)
        invoice = None
        try:
            invoice = Invoice.model_validate(data)
            problem = find_problem(invoice, document)
        except ValidationError as error:
            problem = str(error)
        if problem is None:
            return Result(invoice, attempt, review_reasons(invoice))
        prompt = retry_prompt(document, data, problem)
    missing = review_reasons(invoice) if invoice else []
    return Result(invoice, max_attempts, [problem, *missing])
