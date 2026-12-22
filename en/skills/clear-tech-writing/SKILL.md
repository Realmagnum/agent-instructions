---
name: clear-tech-writing
description: >-
  Drafts and edits technical documentation, READMEs, runbooks, architecture notes, and articles in crisp,
  concrete English with zero AI slop, buzzwords, or corporate fluff. Use whenever creating or polishing
  human-facing technical prose.
---

# Clear Technical Writing (Zero AI Slop)

Goal: prose a busy human understands on the first read — dense with fact, natural in cadence, and stripped of machine-generated polish.

## 1. Pick Exactly One Mode (Diátaxis)

Never mix modes on a single page:
- **Procedure (Runbook / How-to):** prerequisites → numbered imperative steps (1 step = 1 action) → how to verify it worked. No history lessons.
- **Explanation:** core takeaway in sentence one → physical mechanism → concrete impact (numbers or example) → boundaries and where it breaks.
- **Reference:** exact parameters, types, defaults, and terse purpose. Zero narrative padding.

## 2. AI-Slop Blacklist (Purge During Self-Edit)

- **Throat-clearing openers:** *"In today's fast-paced landscape..."*, *"When working with X, it is often necessary to..."*, *"Let's dive in and explore..."*.
- **Inflated significance:** *"plays a pivotal role"*, *"serves as a testament to"*, *"unlocks new possibilities"*, *"at the intersection of"*.
- **Lexical AI tells:** *delve, unpack, tapestry, underscore, seamless, robust, leverage, foster, beacon, realm, paradigm shift*.
- **Structural LLM tics:**
  - The *"It's not just X — it's Y"* reframe.
  - Identical 3–4 line paragraphs ending with a moralizing one-liner.
  - Bullet lists where every item artificially starts with **`**Bold Label With Colon:**`** when a plain sentence suffices.
  - Mechanical rule-of-three adjective/bullet triads and compulsive em-dash (`—`) splicing.
- **Corporate nominalizations:** *"perform an investigation"*, *"facilitate the initialization"*, *"ensure the availability of"* → replace with direct verbs (*check, start, verify*).

## 3. Mechanics of Live Technical Prose

1. **Concrete subject + active verb:** *"the proxy drops requests after 15s"*, never *"request termination is experienced at the proxy layer"*.
2. **Mechanisms over adjectives:** replace *"fast"*, *"scalable"*, *"efficient"* with numbers, orders of magnitude, or the physical reason why. If there is no mechanism, cut the adjective.
3. **Varied human cadence:** alternate short sentences (5–8 words) with medium ones (12–18 words). Split anything past 25 words.
4. **Identifier fidelity (`verbatim`):** keep file names, paths, JSON/YAML keys, CLI flags, model IDs, and addresses byte-exact. Use one word per concept throughout (no synonym drift).

## 4. Mandatory Pre-Output Pass

Re-read the draft and check:
- Can the first or last paragraph be deleted without losing a fact? If yes, cut it.
- Did any *robust / seamless / leverage / facilitate / pivotal* survive? Swap for an action or metric.
- Is 100% of the original technical truth, numbers, conditions, and commands intact? Simplify phrasing, never the facts.

## 5. Quick De-Slop Preset (for Voice Notes & Draft Cleanup)

```text
Rewrite this text in direct, natural English with zero fluff, corporate jargon, or AI polish.
- Start straight with the core point; delete warm-up intros and grand closing summaries.
- Replace nominalizations and passive voice with concrete subjects and active verbs.
- Strip unbacked adjectives (robust, seamless, efficient, pivotal) and "not just X, but Y" reframes.
- Vary sentence length naturally; avoid uniform paragraphs and bold-colon bullet templates.
- Preserve 100% of facts, numbers, conditions, paths, flags, and technical identifiers verbatim — invent nothing and rename nothing.
- Return only the finished text with no commentary.
```
