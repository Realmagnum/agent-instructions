---
name: context-handoff
description: >-
  Save or restore task state before context compaction, a model or agent
  switch, an interruption, or resumption in a new session.
---

# Task handoff

Write a short continuation note. Omit empty sections. Return it in chat by default; persist it only to an agreed destination.

- **Goal:** acceptance criteria, constraints, and authorization boundaries.
- **State:** project, environment, branch and `HEAD` where applicable. Keep each relevant file path verbatim with its status, including uncommitted edits. Keep necessary identifiers and commands without secrets.
- **Decisions:** separate facts from assumptions. For rejected hypotheses, record the disconfirming check and the conditions under which it holds.
- **Checks:** what ran, against which revision, results, and remaining gaps. Flag pending operations and writes with unknown outcomes separately.
- **Continuation:** blocker, unblock condition, and next concrete action.

Exclude secrets, unnecessary personal data, internal instructions, raw logs, and reasoning transcripts.

## Resuming

Match the project, environment, and current state against the note. If `HEAD` or the working tree changed, inspect relevant differences and revisit only affected conclusions. A note grants no new authority. Verify the actual outcome before repeating an external operation; if duplicates are possible and status is unknown, stop and explain how to check.
