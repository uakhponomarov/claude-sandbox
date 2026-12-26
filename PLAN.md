# Hands-on plan: build one support agent in 7 labs

You build a single customer support agent. Each lab adds one part and practices
one or more exam domains. The code has numbered TODOs, and the tests tell you when
you are done.

Domain weights: agentic architecture 27%, Claude Code 20%, prompting and structured
output 20%, tool design and MCP 18%, context and reliability 15%. Checked against the
official [Exam Guide v1.2](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1798161298/Claude_Certified_Architect_-_Foundations_Exam_Guide_v1.2.pdf)
(December 2026), linked from
[Anthropic's exam page](https://anthropic.skilljar.com/claude-certified-architect-foundations-access-request).

Format: 60 scenario-based multiple-choice questions, 120 minutes, pass mark 720 of 1,000.
Each exam uses 4 of 6 scenarios.

## 12-hour schedule

The exam tests judgment, so only part of the labs is coded. The times are limits: when a
block ends, read the solution and move on. "Gaps" are the topics in the next section.

| Day 1 (8 h) | Work |
| --- | --- |
| 0:00-0:45 | The guide's 12 sample questions, to find weak spots |
| 0:45-2:15 | Code Lab 1 |
| 2:15-3:15 | Code Lab 2 |
| 3:15-4:45 | Code Lab 6 TODO 1-2, then agentic architecture gaps |
| 4:45-6:45 | Code the Lab 5 hook, then Claude Code gaps |
| 6:45-8:00 | Read through Lab 4, then tools and MCP gaps |

| Day 2 (4 h) | Work |
| --- | --- |
| 0:00-1:15 | Read through Lab 3, then prompting gaps |
| 1:15-2:00 | Lab 7 exam questions, then context gaps |
| 2:00-3:15 | Timed mixed questions across the 6 official scenarios |
| 3:15-4:00 | Review mistakes only |

## Exam topics the labs miss or only touch

Numbers are the guide's task statements.

**Agentic architecture**
- [ ] 1.3 Several subagent calls in one reply run in parallel. Pass findings in the prompt.
- [ ] 1.4 Handoff to a human: customer id, root cause, amount, recommended action.
- [ ] 1.5 `PostToolUse` hooks that normalize tool results before Claude reads them.
- [ ] 1.6 Prompt chaining for predictable steps, dynamic decomposition for open-ended work.
- [ ] 1.7 `--resume`, `fork_session`, and when a fresh session with a summary is safer.

**Claude Code**
- [ ] 3.1 `CLAUDE.md` levels (user, project, directory), `@import`, `/memory`.
- [ ] 3.1 Preference: `CLAUDE.md`. Prohibition: permission rule. Must always run: hook.
- [ ] 3.2 `.claude/commands/` or `~/.claude/commands/`; `context: fork` in skills.
- [ ] 3.4 Plan mode or direct execution; the Explore subagent for noisy discovery.
- [ ] 3.5 Input/output examples, tests first, the interview pattern.
- [ ] 3.6 CI: `-p`, `--output-format json`, `--json-schema`, `--max-turns`,
  `--max-budget-usd`, `--append-system-prompt`, `REVIEW.md`.

**Tools and MCP**
- [ ] 2.2 Transient, validation, business and permission errors; failure or empty result.
- [ ] 2.3 `tool_choice`: `auto`, `any`, or one forced tool.
- [ ] 2.4 Existing community servers for standard integrations, custom ones for team needs.
- [ ] 2.5 Grep for content, Glob for paths; Read plus Write when Edit has no unique match.

**Prompting and structured output**
- [ ] 4.1 Explicit criteria for what to report and skip, not "be conservative".
- [ ] 4.2 2-4 few-shot examples for ambiguous cases.
- [ ] 4.3 Structured output through `tool_use`; enums with "other" plus a detail field.
- [ ] 4.5 Message Batches: 50% cheaper, up to 24 hours, `custom_id`, not for blocking work.
- [ ] 4.6 Review in an independent instance; per-file passes, then a cross-file pass.

**Context and reliability**
- [ ] 5.1 "Lost in the middle": put key findings first, under clear headings.
- [ ] 5.2 Several matching customers: ask for another identifier, do not guess.
- [ ] 5.4 Scratchpad files, state manifests for crash recovery, `/compact`.
- [ ] 5.5 Accuracy per document type and field, stratified sampling, calibrated confidence.
- [ ] 5.6 Publication dates, so old and new figures do not look like a conflict.

**Where the labs and the guide differ**
- The guide calls the subagent tool `Task`; Lab 6 uses `Agent`.
- The guide focuses on `tool_use` for structured output; Lab 3 uses `output_config`.

## Setup (once)

Needs Python 3.10+ and [Claude Code](https://code.claude.com/docs/en/setup), logged in
with your subscription.

Windows (PowerShell):

```powershell
py -m venv .venv
```

```powershell
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

Then, on any system:

```bash
python -m pip install -r requirements.txt
```

Always start `claude` from the
activated environment: the MCP server and the hook both run `python`.

Leave `ANTHROPIC_API_KEY` unset, because Claude Code would use it instead of your
subscription. Labs 1-3 and 7 use a fake client or no client, so they need no key.

## How to work on a lab

1. In Claude Code, type `/lab 1`. It explains the idea and gives you the first TODO.
2. Write the code yourself. Stuck? `/lab 1 hint`.
3. Run that lab's tests, for example:

   ```bash
   python -m pytest exercises/python/tests/test_lab1_tools.py
   ```

4. When they pass, type `/lab 1 check` and answer the exam questions.
5. Optional: "use the lab-reviewer agent on lab 1".
6. Tick the lab below and commit.

Failing tests in labs you have not reached are expected.

## Progress

- [ ] Lab 1: Tools
- [ ] Lab 2: Agentic loop
- [ ] Lab 3: Structured output
- [ ] Lab 4: MCP server
- [ ] Lab 5: Claude Code setup
- [ ] Lab 6: Agent SDK, subagents and hooks
- [ ] Lab 7: Context and reliability

Source files are in `exercises/python/support_agent/`, tests in `exercises/python/tests/`.

---

## Lab 1: Tools

**Domain:** tool design. **File:** `tools.py`

A tool is a name, a description, an input schema and a function. Claude chooses tools
by reading the description, so it is the most important part.

1. Read the finished `get_customer` example.
2. TODO 1-2: write the two missing contracts.
3. TODO 3-4: write the two functions.
4. TODO 5-8: write `run_tool`, which turns every failure into structured data.

**Exam questions**
- Claude keeps picking the wrong one of two similar tools. What do you change first?
- Why return `category` and `retryable` instead of "Operation failed"?
- What goes wrong when one agent has 20 tools?

## Lab 2: Agentic loop

**Domain:** agentic architecture. **File:** `loop.py`

An agent is a loop: call Claude, run the tools it asks for, send back the results, and
repeat until `stop_reason` says it has finished.

1. TODO 1-3: send the message and store the whole reply.
2. TODO 4: branch on `stop_reason`.
3. TODO 5: return all tool results in one message.
4. TODO 6: stop at `max_turns`.

**Exam questions**
- Why is checking the text for "done" a bad way to end the loop?
- Is `max_turns` the normal exit or a safety net?
- When is a fixed sequence of calls better than an agent?

## Lab 3: Structured output

**Domain:** prompting and structured output. **File:** `extract.py`

A schema guarantees the shape of the data, not its truth. You need both a schema and
your own check.

1. TODO 1: add a nullable field, so Claude can say "not there" instead of inventing.
2. TODO 2: write the check against the source text.
3. TODO 3-5: call, check `stop_reason`, then parse.
4. TODO 6: retry with the exact problem, a limited number of times.

**Try it live (subscription).** On Windows run this in Git Bash, because PowerShell can
change the quotes in the JSON:

```bash
claude -p "Extract the ticket: 'Order A100 arrived broken, refund me'" --output-format json --json-schema '{"type":"object","properties":{"intent":{"type":"string","enum":["refund","order_status","other"]},"order_id":{"type":["string","null"]}},"required":["intent","order_id"],"additionalProperties":false}'
```

Read the `structured_output` field. Repeat with an email that has no order id.

**Exam questions**
- Which errors does a schema prevent, and which does it not?
- When is a retry pointless?
- When would you use a batch request, and when never?

## Lab 4: MCP server

**Domain:** tools and MCP. **Files:** `mcp_server.py`, `.mcp.json` (ready)

MCP lets any client use your tools. You wrap the Lab 1 functions; the logic stays in
one place.

1. TODO 1-2: expose the two tools with the right hints.
2. TODO 3: expose the refund policy as a resource.
3. Live: start `claude`, approve the `support` server, check `/mcp`, then ask
   "What is the status of order A100?".

**Exam questions**
- Tool or resource: which one for a policy document, and why?
- Project scope (`.mcp.json`) or user scope: who gets the server in each case?
- How do you give a server a token without committing it?

## Lab 5: Claude Code setup

**Domain:** Claude Code. **Files:** `.claude/`

| Piece | Use it for | Example here |
| --- | --- | --- |
| `CLAUDE.md` | Facts needed in every session | repository rules |
| `.claude/rules/` | Rules for some files only | `labs.md` (`paths`) |
| Skill | A workflow you call on demand | `skills/lab/` |
| Subagent | Work that needs its own context | `agents/lab-reviewer.md` |
| Hook | Something that must always happen | `hooks/refund_guard.py` |

1. Finish `.claude/hooks/refund_guard.py`. `settings.json` already connects it.
2. Copy `templates/agent.md` to `.claude/agents/policy-researcher.md`: a read-only agent
   that answers refund policy questions from `data.py`.
3. Copy `templates/skill.md` to `.claude/skills/triage/SKILL.md`: a skill that turns a
   customer email into intent, order id and next step.
4. Live: ask Claude to refund 75 on order A200. The tool would allow it; your hook must
   not. Then try `/triage` with an email of your own.

**Exam questions**
- A rule must hold every time. Why is a prompt not enough?
- Why must a safety hook fail closed? What happens here if it crashes?
- When do you use plan mode instead of direct execution?

## Lab 6: Agent SDK, subagents and hooks

**Domain:** agentic architecture. **File:** `agent.py`

The SDK gives you the loop from Lab 2. Your work moves to who may do what. One
coordinator delegates to two subagents, and only the coordinator can refund.

1. TODO 1-2: write `LookupGate`, which blocks a refund until the order is looked up.
2. TODO 3-4: allow the tools and define two subagents with minimal access.
3. TODO 5-6: connect the hooks and set limits.
4. Live, after Lab 4 passes (uses your subscription):

   ```bash
   python -m pytest -m live
   ```

The SDK runs Claude Code, so it can use your own login for local practice. A product for
other people needs [API key authentication](https://code.claude.com/docs/en/agent-sdk/overview).

**Exam questions**
- What does a subagent know about the parent conversation? What must you pass on?
- Why does only the coordinator hold the refund tool?
- When does splitting work across subagents make results worse?

## Lab 7: Context and reliability

**Domain:** context and reliability. **File:** `context.py`

Long conversations lose details. Keep exact values outside the history, trim noisy tool
output, and report failures instead of hiding them.

1. TODO 1: trim an order.
2. TODO 2: restart a conversation from saved facts.
3. TODO 3: decide when to hand over to a human.
4. TODO 4-6: merge subagent results with sources, conflicts and gaps.

**Exam questions**
- Why is "customer wants a refund for an old order" a dangerous summary?
- Two sources disagree. What should the final report say?
- Why is the model's own confidence a weak signal for escalation?

---

## After the labs

1. Use [practice questions](templates/practice-questions.md) for each domain.
2. Review your mistakes with [answer review](templates/answer-review.md).
3. Compare the official exam guide with this plan and list topics it misses.
