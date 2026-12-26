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
