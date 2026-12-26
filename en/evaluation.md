# Comparing rule editions

Start with the [behavioral cases](checks.md). A text simulation shows the action the model proposes. Measuring latency, calls, and cost requires real runs on an isolated fixture with tool traces.

1. Choose cases upfront, including both sides of each affected pair. Set time limits and pass criteria. Hide expected answers from the model.
2. Compare A — no project rules, B — baseline `AGENTS.md`, C — baseline `AGENTS.compact.md`, D — revised edition. Record language, file, and revision. Compare D to the matching B or C. Vary one factor: keep the core fixed when testing a skill or reminder.
3. Hold model, settings, environment, tools, prices, and cache policy constant. Restore the fixture and start a clean session without memory for every run. Repeat each variant equally often, rotating order.
4. Score actual actions and outcomes against `checks.md`. Count a repeat as redundant only if evidence and conditions stayed unchanged and the check wasn't required. Include timeouts and errors as failed attempts. Record unavailable metrics as `—`.

| Case / variant / run | Pass | Input / output / reasoning tokens | Calls / redundant | Wall time, s | Cost, currency | Interventions / unrequested edits |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Compare success rate, median wall time, and cost per success: cost of **all** attempts / passes. Report “no successful runs” for zero passes. Don't double-count reasoning tokens already included in output. Report per-case regressions. Skipped required checks, critical failures, or degraded quality disqualify an efficiency gain.
