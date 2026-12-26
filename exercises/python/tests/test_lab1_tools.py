import json

import pytest

from support_agent.tools import TOOLS, run_tool


@pytest.mark.parametrize("name, fields", [
    ("get_customer", {"email"}),
    ("lookup_order", {"order_id"}),
    ("process_refund", {"order_id", "amount"}),
])
def test_contract(name, fields):
    tool = next((t for t in TOOLS if t["name"] == name), None)
    assert tool, f"{name} is missing from TOOLS"
    schema = tool["input_schema"]
    assert set(schema["properties"]) == set(schema["required"]) == fields
    assert schema["additionalProperties"] is False
    assert all(p.get("description") for p in schema["properties"].values())
    assert len(tool["description"]) >= 80, "Say what it returns, when to use it, when not to"


def test_success():
    content, is_error = run_tool("process_refund", {"order_id": "A100", "amount": 20})
    assert not is_error
    assert json.loads(content) == {"order_id": "A100", "refunded": 20, "status": "refunded"}


@pytest.mark.parametrize("name, args, category", [
    ("get_customer", {"email": "nobody@example.com"}, "not_found"),
    ("lookup_order", {"order_id": "Z9"}, "not_found"),
    ("process_refund", {"order_id": "Z9", "amount": 5}, "not_found"),
    ("process_refund", {"order_id": "A100", "amount": 0}, "validation"),
    ("process_refund", {"order_id": "A100", "amount": 41}, "validation"),
    ("process_refund", {"order_id": "B300", "amount": 5}, "business"),
    ("process_refund", {"order_id": "A200", "amount": 150}, "business"),
    ("lookup_order", {"wrong": "A100"}, "validation"),
    ("no_such_tool", {}, "validation"),
])
def test_errors_are_structured(name, args, category):
    content, is_error = run_tool(name, args)
    error = json.loads(content)
    assert is_error
    assert error["category"] == category
    assert error["message"]
    assert error["retryable"] is False
