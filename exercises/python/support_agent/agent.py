"""Lab 6: the same agent on the Claude Agent SDK, with subagents and hooks."""

import asyncio
import sys
from pathlib import Path

from claude_agent_sdk import (
    AgentDefinition,
    ClaudeAgentOptions,
    HookMatcher,
    ResultMessage,
    query,
)

PYTHON_DIR = Path(__file__).resolve().parents[1]
LOOKUP = "mcp__support__lookup_order"
REFUND = "mcp__support__process_refund"
CUSTOMER = "mcp__support__get_customer"


class LookupGate:
    """Code-enforced order: no refund until that order was looked up."""

    def __init__(self) -> None:
        self.seen: set[str] = set()

    async def record(self, event, tool_use_id, context) -> dict:
        """PostToolUse hook for LOOKUP. It runs only after a successful call."""
        # TODO 1: remember event["tool_input"]["order_id"] and return {}. | DONE
        self.seen.add(event["tool_input"]["order_id"])
        return {}

    async def check(self, event, tool_use_id, context) -> dict:
        """PreToolUse hook for REFUND."""
        # TODO 2: return {} if the order was seen. Otherwise return the same | DONE
        #         "deny" JSON shape you used in Lab 5, with a useful reason.
        order_id = event["tool_input"]["order_id"]
        if order_id in self.seen:
            return {}
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    f"Order {order_id} has not been looked up. Call lookup_order "
                    "for it first, then retry the refund."
                ),
            }
        }


def build_options() -> ClaudeAgentOptions:
    gate = LookupGate()
    return ClaudeAgentOptions(
        system_prompt="You are a support coordinator. Delegate research, then act.",
        mcp_servers={
            "support": {
                "command": sys.executable,
                "args": ["-m", "support_agent.mcp_server"],
                "env": {"PYTHONPATH": str(PYTHON_DIR)},
            }
        },
        setting_sources=[],  # isolate from this repo's own .claude/ settings
        permission_mode="dontAsk",  # anything not allowed below is denied
        tools=["Agent"],  # the only built-in tool
        # TODO 3: allowed_tools=[...]: "Agent" plus the three support tools.
        # TODO 4: agents={...}: two AgentDefinition entries, "order-investigator"
        #         (LOOKUP and CUSTOMER) and "reply-writer" (tools=[]). Neither may
        #         have REFUND: only the coordinator acts.
        # TODO 5: hooks={"PreToolUse": [HookMatcher(matcher=REFUND, hooks=[gate.check])],
        #                "PostToolUse": [HookMatcher(matcher=LOOKUP, hooks=[gate.record])]}
        # TODO 6: max_turns and max_budget_usd, so a run always ends.
    )


async def run(prompt: str) -> ResultMessage:
    """Live: uses your Claude Code login."""
    result = None
    async for message in query(prompt=prompt, options=build_options()):
        if isinstance(message, ResultMessage):
            result = message
    if result is None:
        raise RuntimeError("The agent ended without a result")
    return result


if __name__ == "__main__":
    task = " ".join(sys.argv[1:]) or "Refund 20 for order A100 and draft a reply."
    outcome = asyncio.run(run(task))
    print(outcome.subtype, outcome.num_turns, "turns")
    print(outcome.result)
