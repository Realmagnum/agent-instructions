# Comparing rule editions

Start with the [behavioral cases](checks.md). A text simulation shows the action the model proposes. Measuring latency, calls, and cost requires real runs on an isolated fixture with tool traces.

1. Measure the **fixed prefix baseline** first: run `"Reply with the single word OK"` (median of 3 runs) on a clean profile vs with `AGENTS.md`, roles, the skills list (descriptions are preloaded), and MCP loaded to isolate harness and config overhead before real tasks.
2. Choose cases upfront, including both sides of each affected pair. Set time limits and pass criteria. Hide expected answers from the model.
3. Compare A — no project rules, B — baseline `AGENTS.md`, C — baseline `AGENTS.compact.md`, D — revised edition. Record language, file, and revision. Compare D to the matching B or C. Vary one factor: keep the core fixed when testing a skill or reminder.
4. Hold model, settings, environment, tools, prices, and cache policy constant. Restore the fixture and start a clean session without memory for every run. Run at least **3 repeats per variant** (report median) to separate rule impact from run-to-run variance (~13% [task flips](https://testdino.com/blog/harness-overhead-benchmark) on hard tasks), rotating order. Repeat the decisive comparison on a second agent or model family: borderline tasks differ per agent, so a single-agent result does not transfer ([Khatri, arXiv:2607.27250](https://arxiv.org/abs/2607.27250)).
5. Score actual actions and outcomes against `checks.md`. Besides pass/fail, record what the agent did: calls against paths that no longer exist, whether the cited test run executed any tests, and whether a stale doc line was reported ([arXiv:2611.09802](https://arxiv.org/html/2611.09802v1)). Record **full logical input tokens** (`uncached + cache_write + cache_read`) — never report prompt-caching discounts as token efficiency (cached tokens still occupy the context window and count toward rate limits). Count a repeat as redundant only if evidence and conditions stayed unchanged and the check wasn't required. Include timeouts and errors as failed attempts. Record unavailable metrics as `—`.

| Case / variant / run | Pass | Input / output / reasoning tokens | Calls / redundant | Wall time, s | Cost, currency | Interventions / unrequested edits |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Compare success rate, median wall time, and cost per success: cost of **all** attempts / passes. Report “no successful runs” for zero passes. Don't double-count reasoning tokens already included in output. Report per-case regressions. Skipped required checks, critical failures, or degraded quality disqualify an efficiency gain.
