import pytest

from support_agent.context import (
    CaseFacts, escalation_reason, merge_findings, restart_conversation, trim_order,
)
from support_agent.data import ORDERS


def test_trim_keeps_only_what_matters():
    assert trim_order(ORDERS["A100"]) == {
        "order_id": "A100", "customer_id": "C1", "status": "delivered", "total": 40.0}
    assert "audit" in ORDERS["A100"], "Do not modify the original"


def test_restart_keeps_exact_facts_and_puts_question_last():
    facts = CaseFacts("C1", ["A200"], {"A200": 149.99}, ["refund denied: over limit"])
    [message] = restart_conversation(facts, "What happens next?")
    content = message["content"]
    assert message["role"] == "user"
    assert all(v in content for v in ("C1", "A200", "149.99", "over limit", "<case_facts>"))
    assert content.rstrip().endswith("What happens next?")


@pytest.mark.parametrize("asked, failed, covered, escalate", [
    (True, 0, True, True), (False, 3, True, True), (False, 0, False, True), (False, 2, True, False),
])
def test_escalation(asked, failed, covered, escalate):
    reason = escalation_reason(
        asked_for_human=asked, failed_attempts=failed, policy_covers_case=covered)
    assert bool(reason) is escalate


def test_merge_keeps_sources_conflicts_and_gaps():
    merged = merge_findings([
        {"source": "orders", "claim": "status", "value": "delivered"},
        {"source": "carrier", "claim": "status", "value": "delivered"},
        {"source": "orders", "claim": "total", "value": 40},
        {"source": "invoice", "claim": "total", "value": 45},
        {"source": "crm", "error": "timeout"},
    ])
    assert merged["facts"] == {"status": {"value": "delivered", "sources": ["orders", "carrier"]}}
    assert merged["conflicts"] == {
        "total": [{"value": 40, "source": "orders"}, {"value": 45, "source": "invoice"}]}
    assert merged["gaps"] == [{"source": "crm", "error": "timeout"}]
