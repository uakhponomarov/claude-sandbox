import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

CLAUDE = Path(__file__).resolve().parents[3] / ".claude"


def run_hook(stdin):
    return subprocess.run([sys.executable, str(CLAUDE / "hooks/refund_guard.py")],
                          input=stdin, capture_output=True, text=True, timeout=10)


def refund(**tool_input):
    return json.dumps({"hook_event_name": "PreToolUse",
                       "tool_name": "mcp__support__process_refund", "tool_input": tool_input})


@pytest.mark.parametrize("amount", [1, 50])
def test_hook_stays_silent_within_limit(amount):
    done = run_hook(refund(order_id="A100", amount=amount))
    assert (done.returncode, done.stdout.strip()) == (0, ""), done.stderr


@pytest.mark.parametrize("tool_input", [
    {"order_id": "A200", "amount": 50.01},
    {"order_id": "A200"},
    {"order_id": "A200", "amount": "lots"},
])
def test_hook_denies(tool_input):
    done = run_hook(refund(**tool_input))
    assert done.returncode == 0, done.stderr
    output = json.loads(done.stdout)["hookSpecificOutput"]
    assert output["hookEventName"] == "PreToolUse"
    assert output["permissionDecision"] == "deny"
    assert output["permissionDecisionReason"]


def test_hook_fails_closed_on_bad_json():
    done = run_hook("not json")
    assert done.returncode == 2 and done.stderr.strip()


def frontmatter(path):
    assert path.exists(), f"Create {path.relative_to(CLAUDE.parent)} from templates/"
    source = path.read_text(encoding="utf-8")
    assert "TODO" not in source
    return dict(re.findall(r"^([\w-]+):\s*(.+)$", source.split("---")[1], re.M)), source


def test_agent_is_read_only():
    meta, _ = frontmatter(CLAUDE / "agents/policy-researcher.md")
    assert meta["name"] == "policy-researcher"
    assert len(meta["description"]) >= 40
    tools = {t.strip() for t in meta["tools"].split(",")}
    assert tools and tools <= {"Read", "Grep", "Glob"}


def test_skill_takes_an_argument():
    meta, source = frontmatter(CLAUDE / "skills/triage/SKILL.md")
    assert meta["name"] == "triage"
    assert len(meta["description"]) >= 40
    assert meta["argument-hint"] and "$ARGUMENTS" in source
