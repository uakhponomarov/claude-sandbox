"""Lab 2: the agentic loop, written by hand on the Messages API."""

from dataclasses import dataclass, field

from support_agent.tools import TOOLS, run_tool

SYSTEM = "You are a support agent. Look up an order before you refund it."


@dataclass
class LoopResult:
    status: str  # "done", "max_turns", or the unexpected stop_reason
    text: str
    turns: int
    messages: list = field(default_factory=list)


def run_loop(client, model: str, user_message: str, max_turns: int = 8) -> LoopResult:
    """Call Claude until it stops asking for tools.

    `client` is an anthropic.Anthropic() instance, or the fake one in the tests.
    """
    # TODO 1: start `messages` with the user message.
    # TODO 2: for each turn up to max_turns, call client.messages.create(
    #           model=..., max_tokens=16000, system=SYSTEM, tools=TOOLS, messages=messages)
    # TODO 3: append {"role": "assistant", "content": response.content}. Append the
    #         whole content, not only its text, or the tool_use ids are lost.
    # TODO 4: decide by response.stop_reason, never by parsing the text:
    #           "end_turn" -> return status "done" with the joined text blocks
    #           "tool_use" -> run every tool_use block with run_tool
    #           other      -> return with status=response.stop_reason
    # TODO 5: send ALL results back in ONE user message. Each block is
    #           {"type": "tool_result", "tool_use_id": ..., "content": ..., "is_error": ...}
    # TODO 6: out of turns -> return status "max_turns".
    raise NotImplementedError("Lab 2")
