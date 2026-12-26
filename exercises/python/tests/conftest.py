"""Offline stand-in for anthropic.Anthropic(), returning real SDK Message objects."""

import copy
from types import SimpleNamespace

import pytest
from anthropic.types import Message


def text(value):
    return {"type": "text", "text": value}


def tool_use(id_, name, **args):
    return {"type": "tool_use", "id": id_, "name": name, "input": args}


def reply(stop_reason, *blocks):
    return Message.model_validate({
        "id": "msg_test", "type": "message", "role": "assistant", "model": "test",
        "content": list(blocks), "stop_reason": stop_reason, "stop_sequence": None,
        "usage": {"input_tokens": 1, "output_tokens": 1},
    })


class FakeClient:
    """Returns scripted replies in order and records each request."""

    def __init__(self, *replies):
        self._replies = list(replies)
        self.requests = []
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **request):
        self.requests.append(copy.deepcopy(request))
        assert self._replies, "The code made more API calls than expected"
        return self._replies.pop(0)


@pytest.fixture
def fake():
    return SimpleNamespace(client=FakeClient, reply=reply, text=text, tool_use=tool_use)


def pytest_report_teststatus(report):
    """Hide the progress dots; the summary below lists every test."""
    if report.when == "call" and report.outcome in ("passed", "failed"):
        return report.outcome, "", ""


def _reason(report):
    crash = getattr(report.longrepr, "reprcrash", None)
    if crash is None:  # for example a syntax error in the lab file
        return "\n        ".join(report.longreprtext.strip().splitlines()[-4:])
    if crash.message.startswith("NotImplementedError"):
        return "not written yet"
    return crash.message.splitlines()[0]


def pytest_terminal_summary(terminalreporter):
    out = terminalreporter
    passed = out.stats.get("passed", [])
    failed = out.stats.get("failed", []) + out.stats.get("error", [])
    total = len(passed) + len(failed)

    out.write_line("")
    for report in passed:
        out.write_line(f"  PASS  {report.nodeid.split('::')[-1]}", green=True)
    for report in failed:
        out.write_line(f"  FAIL  {report.nodeid.split('::')[-1]}", red=True)
        out.write_line(f"        {_reason(report)}")

    out.write_line("-" * 60)
    if failed:
        out.write_line(f"NOT PASSED: {len(passed)} of {total} tests passed", red=True, bold=True)
    elif passed:
        out.write_line(f"PASSED: all {total} tests passed", green=True, bold=True)
    else:
        out.write_line("NO TESTS RAN: check the command", yellow=True, bold=True)
