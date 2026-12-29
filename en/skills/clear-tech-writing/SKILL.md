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
- **Procedure (Runbook / How-to):** prerequisites → numbered imperative steps (1 step = 1 action) → how to verify it worked (without repeating steps). No history lessons.
- **Explanation:** core takeaway in sentence one → physical mechanism → concrete impact (numbers or example) → boundaries and where it breaks.
- **Reference:** exact parameters, defaults, and terse purpose. Zero narrative padding; never invent types or caveats absent from the source.

## 2. AI-Slop Blacklist (Apply Both When Writing From Scratch and Editing)

- **Throat-clearing openers:** *"In today's fast-paced landscape..."*, *"When working with X, it is often necessary to..."*, *"Let's dive in and explore..."*.
- **Inflated significance:** *"plays a pivotal role"*, *"serves as a testament to"*, *"unlocks new possibilities"*, *"at the intersection of"*.
- **Lexical AI tells:** *delve, unpack, tapestry, underscore, seamless, robust, leverage, foster, beacon, realm, paradigm shift*.
- **Structural LLM tics:**
  - The *"It's not just X — it's Y"* reframe.
  - Identical 3–4 line paragraphs ending with a moralizing one-liner.
  - Bullet lists where every item artificially starts with **`**Bold Label With Colon:**`** when a plain sentence suffices.
  - Mechanical rule-of-three adjective/bullet triads and compulsive em-dash (`—`) splicing.
- **Corporate nominalizations:** *"perform an investigation"*, *"facilitate the initialization"*, *"ensure the availability of"* → replace with direct verbs (*check, start, verify*).
- **Dangling participial `-ing` tails:** *"..., thereby ensuring..."*, *"..., highlighting the importance..."*, *"..., enabling seamless..."* → split into a second active clause or cut the filler.
- **List-for-list's-sake bloat:** 2–3 short items of 3–5 words belong in one plain sentence, not a bullet list; reserve numbered lists for ordered steps.

## 3. Mechanics of Live Technical Prose

1. **Concrete subject + active verb:** *"the proxy drops requests after 15s"*, never *"request termination is experienced at the proxy layer"*.
2. **Mechanisms over adjectives:** replace *"fast"*, *"scalable"*, *"efficient"* with numbers, orders of magnitude, or the physical reason why. If there is no mechanism, cut the adjective.
3. **Varied human cadence:** alternate short sentences (5–8 words) with medium ones (12–18 words). Split anything past 25 words.
4. **Identifier fidelity (`verbatim`):** keep file names, paths, JSON/YAML keys, CLI flags, case (`gomemlimit`), signs (`-14%`), and ranges (`02:00–02:30 UTC`) byte-exact. When editing, never invent missing prerequisites, commands, or guarantees.
5. **End-focus (known → new):** put shared context at the start of the sentence and land the new takeaway or cause at the end.
6. **No dry telegraph:** keep natural logical connectors (*so, but, if, in practice*) and honest confidence bounds instead of robotic bullet-speak or fake certainty. Keep reader address consistent and strip decorative emoji bullets.

## 4. Before → After

- **`-ing` tail → active verb:** *"Restart your service, thereby ensuring the new config is applied."* → *"Restart the service to load the new config."*
- **End-focus:** *"Timeout errors occur due to connection pool exhaustion under peak load."* → *"Under peak load, the connection pool fills up and triggers timeouts."*
- **Fluff → mechanism:** *"This robust solution delivers high performance."* → *"In-memory caching cuts read latency from 12 ms to 0.4 ms."*

## 5. Mandatory Pre-Output Pass

Re-read the draft and check:
- Can the first or last paragraph be deleted without losing a fact? If yes, cut it.
- Did any *robust / seamless / leverage / facilitate / pivotal*, dangling `-ing` tail, or bloated 2-item bullet list survive? Swap for an action, metric, or plain sentence.
- Are natural connectors and 100% of the original technical truth, numbers, dates, conditions, and commands intact? Simplify phrasing, never the facts.

## 6. Quick De-Slop Preset (for Voice Notes & Draft Cleanup)

```text
Rewrite this text in direct, natural English with zero fluff, corporate jargon, or AI polish.
- Start straight with the core point; delete warm-up intros and grand closing summaries.
- Replace nominalizations, passive voice, and dangling "-ing" tails with concrete subjects and active verbs.
- Strip unbacked adjectives (robust, seamless, efficient, pivotal) and "not just X, but Y" reframes, while keeping natural connectors (so, but, if).
- Vary sentence length naturally; avoid uniform paragraphs, bold-colon bullet templates, and lists for 2–3 short items.
- Preserve 100% of facts, numbers, dates, conditions, paths, flags, and technical identifiers verbatim — invent nothing and rename nothing.
- Return only the finished text with no commentary.
```
