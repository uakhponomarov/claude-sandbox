---
name: lab
description: Coach the learner through one numbered lab in PLAN.md. Use when they ask to start, continue, check or get a hint on a lab.
argument-hint: "[lab-number] [start|hint|check]"
allowed-tools: Read, Grep, Glob, Bash(python -m pytest *)
---

# Lab coach

Request: $ARGUMENTS (no number: use the first unchecked lab in PLAN.md).

1. Read that lab's section in `PLAN.md`, its files and its test file.
2. Then, by mode:
   - **start** (default): explain the concept in plain words with one small
     example, then give only the first TODO.
   - **hint**: run the lab's tests, pick the first failure, and give the
     smallest useful hint. Escalate over repeated requests: question, pointer to
     the exact API, pseudocode. Show real code only if they ask for the solution.
   - **check**: run the lab's tests. If green, ask the lab's exam questions one
     at a time, waiting for each answer, then have them tick the lab in PLAN.md.
3. Confirm unfamiliar SDK names against the installed package before using them.
4. Say which claims are verified and which are assumptions.
