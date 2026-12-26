"""Step 5: run on all documents and measure accuracy. Uses your Claude subscription."""

import asyncio
import json
from pathlib import Path

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

from invoice_pipeline.pipeline import Result, extract
from invoice_pipeline.prompt import SYSTEM
from invoice_pipeline.schema import Invoice

HERE = Path(__file__).parent


async def _ask(prompt: str) -> dict:
    options = ClaudeAgentOptions(
        system_prompt=SYSTEM,
        tools=[],  # no file or shell access: this agent only reads text
        setting_sources=[],
        max_turns=4,
        max_budget_usd=0.25,
        output_format={"type": "json_schema", "schema": Invoice.model_json_schema()},
    )
    result = None
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, ResultMessage):
            result = message
    if result is None or result.is_error or not isinstance(result.structured_output, dict):
        raise RuntimeError(f"No structured output: {result and (result.errors or result.subtype)}")
    return result.structured_output


def ask_claude(prompt: str) -> dict:
    return asyncio.run(_ask(prompt))


def wrong_fields(result: Result, expected: dict) -> list[str]:
    actual = result.invoice.model_dump() if result.invoice else {}
    return [name for name, value in expected.items() if name not in actual or actual[name] != value]


def main() -> None:
    expected = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
    output, errors = {}, dict.fromkeys(next(iter(expected.values())), 0)
    for name, labels in expected.items():
        document = (HERE / "docs" / f"{name}.txt").read_text(encoding="utf-8")
        try:
            result = extract(ask_claude, document)
        except Exception as error:  # one bad document must not stop the others
            result = Result(None, 0, [f"call failed: {error}"])
        wrong = wrong_fields(result, labels)
        for field in wrong:
            errors[field] += 1
        print(f"{name:16} {'HUMAN' if result.review else 'AUTO':6} attempts={result.attempts}"
              f"  wrong={wrong or '-'}")
        for reason in result.review:
            print(f"{'':16} - {reason}")
        output[name] = {
            "invoice": result.invoice.model_dump() if result.invoice else None,
            "attempts": result.attempts,
            "review": result.review,
        }
    print("\nAccuracy by field")
    for field, count in errors.items():
        print(f"  {field:16} {len(expected) - count}/{len(expected)}")
    (HERE / "results.json").write_text(json.dumps(output, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
