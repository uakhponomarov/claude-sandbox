"""Lab 5: PreToolUse hook that stops refunds above the agent's own limit.

Claude Code sends the event as JSON on stdin. Exit 0 with no output means
"no decision" (normal permissions apply). Until you finish this file the hook
crashes, and a crash does NOT block the call. That is why main() must fail closed.
"""

import json
import sys

AGENT_LIMIT = 50.0  # stricter than the tool's REFUND_LIMIT: defence in depth


def decide(event: dict) -> str | None:
    """Return a denial reason, or None to make no decision."""
    # TODO 1: read event["tool_input"]["amount"].
    # TODO 2: missing or non-numeric amount -> return a reason (fail closed).
    # TODO 3: amount above AGENT_LIMIT -> return a reason that tells Claude
    #         what to do instead (escalate to a human).
    raise NotImplementedError("Lab 5")


def main() -> int:
    # TODO 4: parse stdin with json.load. On invalid JSON, print a reason to
    #         stderr and return 2 (exit code 2 blocks the call).
    # TODO 5: if decide() gives a reason, print this JSON and return 0:
    #         {"hookSpecificOutput": {"hookEventName": "PreToolUse",
    #          "permissionDecision": "deny", "permissionDecisionReason": reason}}
    # TODO 6: otherwise print nothing and return 0.
    raise NotImplementedError("Lab 5")


if __name__ == "__main__":
    sys.exit(main())
