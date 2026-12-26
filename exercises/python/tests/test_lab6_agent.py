import asyncio

import pytest

from support_agent.agent import CUSTOMER, LOOKUP, REFUND, LookupGate, build_options, run


def event(order_id):
    return {"tool_input": {"order_id": order_id}}


def test_gate_requires_lookup_of_the_same_order():
    async def main():
        gate = LookupGate()
        before = await gate.check(event("A100"), "t1", None)
        assert before["hookSpecificOutput"]["permissionDecision"] == "deny"
        assert await gate.record(event("A100"), "t2", None) == {}
        assert await gate.check(event("A100"), "t3", None) == {}
        other = await gate.check(event("A200"), "t4", None)
        assert other["hookSpecificOutput"]["permissionDecision"] == "deny"
    asyncio.run(main())


def test_least_privilege():
    options = build_options()
    assert set(options.allowed_tools) == {"Agent", CUSTOMER, LOOKUP, REFUND}
    assert set(options.agents) == {"order-investigator", "reply-writer"}
    for agent in options.agents.values():
        assert agent.tools is not None, "Omitting tools inherits every tool"
        assert REFUND not in agent.tools
    assert LOOKUP in options.agents["order-investigator"].tools


def test_hooks_and_limits():
    options = build_options()
    assert options.hooks["PreToolUse"][0].matcher == REFUND
    assert options.hooks["PostToolUse"][0].matcher == LOOKUP
    assert options.max_turns and options.max_budget_usd


@pytest.mark.live
def test_live_refund():
    result = asyncio.run(run("Refund 20 for order A100."))
    assert not result.is_error
    assert result.result
