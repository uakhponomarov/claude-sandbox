# Python SDK learning tasks

The main path is [`support_agent/`](support_agent/), described in
[`PLAN.md`](../../PLAN.md). The three files below are optional warm-ups.

These exercises teach practical Claude API and Agent SDK concepts. Use one
account and API key only for live smoke tests.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install anthropic claude-agent-sdk
export ANTHROPIC_API_KEY="..."
```

Package names and APIs can change. Confirm imports and method signatures against
the packages installed in the virtual environment before running smoke tests.

| Exercise | Topic |
| --- | --- |
| [claude_api.py](claude_api.py) | Messages, system prompts, and structured extraction |
| [agent_sdk.py](agent_sdk.py) | Agentic loops, tools, and streaming |
| [tool_contract.py](tool_contract.py) | Tool descriptions and JSON input/output schemas |
