# Claude learning workspace

## Purpose

This repository supports Claude Certified Architect – Foundations preparation
and hands-on Python practice. Treat exam objectives as a study map, not as
assurance of exact test content.

## Working rules

- Prefer concise, production-oriented explanations and examples.
- Use current official Anthropic documentation as the source of truth.
- Distinguish verified behavior from an assumption or an exercise guess.
- For architectural answers, state requirements, alternatives, tradeoffs,
  failure modes, and a verification strategy.
- Keep secrets in environment variables. Never commit API keys or credentials.
- Do not invent SDK APIs. Confirm unfamiliar methods against installed package
  documentation or official sources.
- Keep examples minimal and runnable. Add validation and error handling when
  demonstrating production patterns.

## Study areas

Prioritize agentic architecture and orchestration, tool design and MCP,
Claude Code configuration and workflows, prompt engineering and structured
output, and context management and reliability.

## Exercise conventions

- Implement learning tasks in `exercises/python/`.
- Start in TODO sections; do not replace exercise instructions silently.
- Add or run tests that exercise behavior without making live API calls.
- Mark network-dependent smoke tests separately from offline unit tests.
- The numbered labs live in `exercises/python/support_agent/`; `PLAN.md` defines them.
- Run offline tests with `python -m pytest`. Unfinished labs fail by design.
- Run live tests only when asked: `python -m pytest -m live` uses the subscription.
