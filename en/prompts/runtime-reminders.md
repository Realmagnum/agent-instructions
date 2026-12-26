# Event reminders

Select one message for an observed event. Send the last column manually or through a host hook. This file does not detect events. Don't preload the table or repeat reminders every turn. Reminders don't change permissions or required checks.

| ID | Event | Message |
| --- | --- | --- |
| `repeated-failure` | Same error recurs | What changed since the last attempt? If nothing, test a different hypothesis instead of retrying blindly. |
| `excessive-research` | Searches repeat known facts | Match evidence to questions. Investigate only material gaps and contradictions; if none remain, answer. |
| `slow-command` | A command noticeably delayed progress | Split independent parts of future runs where resources and isolation allow. Preserve all necessary checks and result reliability. |
| `scope-drift` | Work exceeds the request | Match changes to the request. Defer unrelated improvements. |
| `context-pressure` | Compaction approaches | Prepare a handoff: goal, exact paths, decisions, rejected hypotheses and why, checks, pending actions, and next step. Exclude secrets. |
| `verification-loop` | Successful checks repeat | Which criterion still lacks evidence? If all are verified and there are no new concerns, finish. |
| `no-progress` | Several actions yield no new evidence | Identify the blocker. Change approach or state what would unblock progress. |
