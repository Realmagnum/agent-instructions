# `clear-ru-tech` Eval Suite

Reproducible, zero-secret evaluation suite for [`ru/skills/clear-ru-tech/SKILL.md`](../../ru/skills/clear-ru-tech/SKILL.md) across four model tiers (ultra-light, light, medium, frontier).

## Methodology

- **Frozen corpus (`cases.json`):** 6 Russian technical writing tasks covering `Procedure`, `Explanation`, `Reference`, voice-note cleanup, and release-note de-slopping.
- **Deterministic scorer (`scorer.py`):** checks `verbatim_rate` (hard gate on exact commands, paths, numbers, case, and ranges), `preamble_violation`, 5 slop categories (AI openers/closers, structural LLM tics, Russian bureaucratese, translationese, 3+ genitive chains), sentence `burstiness`, and logical `connector_count` (anti-telegraph guard).
- **Blind LLM-as-a-judge (`run_eval.py`):** scores each output 1–5 on `humanity`, `conciseness_rhythm`, `fidelity`, `genre_purity`, and `publish_ready`, plus position-swapped pairwise A/B (`(A, B)` and `(B, A)`).

## Running

1. Copy `models.example.json` to `models.local.json` (git-ignored) and set your provider names and model IDs. Provider `baseURL` and `apiKey` are read at runtime from `~/.config/opencode/opencode.jsonc` (or `EVAL_BASE_URL` / `EVAL_API_KEY` env vars). Outputs are written to `results/clear-ru-tech/` (git-ignored).

```sh
cp evals/clear-ru-tech/models.example.json evals/clear-ru-tech/models.local.json
python evals/clear-ru-tech/run_eval.py --probe
python evals/clear-ru-tech/run_eval.py --variant V0_baseline
python evals/clear-ru-tech/run_eval.py --variant V1_current --skill ru/skills/clear-ru-tech/SKILL.md
python evals/clear-ru-tech/run_eval.py --pairwise results/clear-ru-tech/V0_baseline.json results/clear-ru-tech/V1_current.json results/clear-ru-tech/AB_V0_vs_V1.json
```

## Benchmark Summary (4 Model Tiers × 6 Cases)

| Variant | Body lines | Ultra-light (35B MoE) | Light | Medium | Frontier | Mean Judge (1–5) |
| --- | --- | --- | --- | --- | --- | --- |
| `V0_baseline` | 1 | 3.23 | 4.20 | 4.23 | 3.97 | 3.91 |
| `V1_current` | 59 | 3.27 | 4.37 | 4.53 | 4.30 | 4.12 |
| `V2_refined` | 52 | 3.47 | 4.53 | 4.73 | 4.67 | **4.35** |
| `V3_lean` | 38 | 3.73 | 4.43 | 4.77 | 4.37 | 4.33 |
