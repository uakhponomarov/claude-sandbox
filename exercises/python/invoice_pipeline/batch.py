"""Step 6: the exam version, with tool_use and Message Batches. Builds requests, sends nothing."""

import json
from pathlib import Path

from invoice_pipeline.prompt import SYSTEM, first_prompt
from invoice_pipeline.schema import Invoice

TOOL = {
    "name": "save_invoice",
    "description": "Save the data extracted from one invoice or receipt.",
    "input_schema": Invoice.model_json_schema(),
}


def build_requests(documents: dict[str, str], model: str) -> list[dict]:
    return [
        {
            "custom_id": name,  # results come back in any order; this links them
            "params": {
                "model": model,
                "max_tokens": 2000,
                "system": SYSTEM,
                "tools": [TOOL],
                "tool_choice": {"type": "tool", "name": "save_invoice"},
                "messages": [{"role": "user", "content": first_prompt(text)}],
            },
        }
        for name, text in documents.items()
    ]


def failed_ids(results: list[dict]) -> list[str]:
    """Resend only these, not the whole batch."""
    return [r["custom_id"] for r in results if r["result"]["type"] != "succeeded"]


if __name__ == "__main__":
    folder = Path(__file__).parent / "docs"
    docs = {p.stem: p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.txt"))}
    # With an API key: client.messages.batches.create(requests=requests)
    requests = build_requests(docs, model="claude-haiku-5-5")
    print(json.dumps(requests[0], indent=2))
    print(f"{len(requests)} requests: {[r['custom_id'] for r in requests]}")
