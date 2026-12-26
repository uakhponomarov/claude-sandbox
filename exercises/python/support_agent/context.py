"""Lab 7: keep context small, facts exact, and failures visible."""

from dataclasses import dataclass, field


@dataclass
class CaseFacts:
    """Exact values that must survive when the conversation is compacted."""

    customer_id: str | None = None
    order_ids: list[str] = field(default_factory=list)
    amounts: dict[str, float] = field(default_factory=dict)
    decisions: list[str] = field(default_factory=list)


def trim_order(order: dict) -> dict:
    # TODO 1: keep only order_id, customer_id, status and total.
    raise NotImplementedError("Lab 7")


def restart_conversation(facts: CaseFacts, question: str) -> list[dict]:
    """Start a fresh, short conversation instead of editing the old history."""
    # TODO 2: return ONE user message: the facts inside <case_facts> tags (JSON is
    #         fine), then the question last.
    raise NotImplementedError("Lab 7")


def escalation_reason(
    *, asked_for_human: bool, failed_attempts: int, policy_covers_case: bool
) -> str | None:
    # TODO 3: return a reason if the customer asked for a human, the policy does not
    #         cover the case, or there were 3+ failed attempts. Otherwise None.
    #         Use these signals, not the model's own confidence or the mood.
    raise NotImplementedError("Lab 7")


def merge_findings(results: list[dict]) -> dict:
    """Combine subagent results without hiding conflicts or failures.

    Each result is {"source", "claim", "value"} or {"source", "error"}.
    Return {"facts": {claim: {"value", "sources"}},
            "conflicts": {claim: [{"value", "source"}, ...]},
            "gaps": [{"source", "error"}, ...]}.
    """
    # TODO 4: same value from several sources -> one fact listing every source.
    # TODO 5: different values for a claim -> a conflict, and not a fact.
    # TODO 6: errors -> gaps. Never drop them silently.
    raise NotImplementedError("Lab 7")
