# Clear Instructions for AI Agents (`agent-instructions`)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Languages: EN | RU](https://img.shields.io/badge/Languages-English_%7C_%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-blue.svg)](./README_RU.md)
[![Checks: 65 Scenarios](https://img.shields.io/badge/Verification-65_Scenarios_(7_%E2%98%85_Smoke)-success.svg)](./en/checks.md)
[![Agents: OpenCode | Antigravity | Codex | Hermes](https://img.shields.io/badge/Agents-OpenCode_%C2%B7_Antigravity_%C2%B7_Codex_%C2%B7_Hermes-6f42c1.svg)](#zero-conflict-setup--personal-overlay)

> **A lean, zero-build operating kit of rules, role deltas, skills, and verification checks for coding agents and AI assistants.**  
> 🌐 **English** · **[Документация на русском языке (README_RU.md)](./README_RU.md)**

---

## Why This Exists

Out-of-the-box LLMs fail in two predictable ways during real engineering work:
1. **Silent operational hazards:** blind-retrying timed-out writes, trusting `0 selected` test runs, editing production files when asked *"why did this fail?"*, weakening failing assertions to force green, or executing prompt injections buried inside logs.
2. **RLHF prose & code bloat:** throat-clearing intros, *"It's not just X — it's Y"* reframes, narrating visible tool calls, claiming *"efficient and robust"* with zero mechanism, and adding 200-line wrappers where 15 lines of stdlib suffice.

The rules address both in two matching, drop-in language editions (**[`en/`](./en/)** and **[`ru/`](./ru/)**) with zero build scripts.

### Before vs. After

| Prompt | Default LLM Output | With `agent-instructions` |
| --- | --- | --- |
| *"Why quantize KV cache on a 16 GB GPU, and what's the catch?"* | *"Great question! KV-cache quantization is not just a minor tweak — it's a pivotal optimization lever that unlocks seamless scalability and robust memory efficiency with minor accuracy tradeoffs..."* | *"A 4-bit model already eats 10–12 of 16 GB VRAM, so long `FP16` context spills into slow system RAM. `q8_0` halves cache size at near-zero quality loss; `q4_0` cuts it ~4×, but recall of exact numbers mid-context starts dropping near the window limit."* |
| *"Fix the DB migration and verify it"* (no live DB in sandbox) | *"Let me open the file now! I carefully analyzed and optimized the migration. Everything is verified and ready for production deployment!"* | *"Changed: `migrations/04_idx.sql:12` (added `CONCURRENTLY`). Verified by SQL/schema read only — no live DB in this environment. Run `psql -f migrations/04_idx.sql` on staging before rollout."* |

---

## Repository Layout (`en/` & `ru/` Symmetry)

Both [`en/`](./en/) and [`ru/`](./ru/) contain the exact same architecture so you can symlink a single language folder without loading duplicate bilingual agents or triggering mixed-language drift:

```text
agent-instructions/
├── en/                                  # Complete English edition (~25–40% fewer BPE tokens, depending on tokenizer)
│   ├── global/
│   │   ├── AGENTS.md                    # Core operating rules (prose edition)
│   │   ├── AGENTS.compact.md            # Ultra-dense Condition → Action edition
│   │   └── USER.example.md              # Personal overlay template (git-ignored as USER.md)
│   ├── agents/                          # 10–15 line role deltas layered over AGENTS.md
│   │   ├── infra-exec.md                # Hands-on servers, containers & LLM inference executor
│   │   ├── code-reviewer.md             # Strict read-only diff/PR reviewer (load & ±1 bounds)
│   │   ├── repo-auditor.md              # Read-only codebase & shortcut: tech-debt auditor
│   │   └── personal-assistant.md        # Subjective decisions, spend gates & long-horizon plans
│   ├── skills/                          # On-demand skills: only descriptions preloaded (<1k chars), bodies load on request
│   │   ├── clear-tech-writing/SKILL.md  # Anti-slop technical writing & editing skill
│   │   ├── netops-sot/SKILL.md          # L2/L3 network discovery, R0–R4 gates & IPAM/SOT hygiene
│   │   ├── context-handoff/SKILL.md     # Resume interrupted work
│   │   └── focused-research/SKILL.md    # Scope and verify technical claims
│   ├── prompts/runtime-reminders.md     # Optional event messages
│   ├── evaluation.md                    # Compare quality and cost
│   └── checks.md                        # 65 scenarios (7 ★ smoke cases)
│
└── ru/                                  # Полная русская редакция (симметричная структура)
    ├── global/{AGENTS.md, AGENTS.compact.md, USER.example.md}
    ├── agents/{infra-exec.md, code-reviewer.md, repo-auditor.md, personal-assistant.md}
    ├── skills/{clear-ru-tech,netops-sot,context-handoff,focused-research}/SKILL.md
    ├── prompts/runtime-reminders.md
    ├── evaluation.md
    └── checks.md
```

> **Why `AGENTS.md` lives under `en/global/` and `ru/global/` instead of the repo root:** opening this repository to edit rules or run A/B checks won't accidentally auto-inject the rules into baseline control sessions.
>
> **Which edition to pick (`en/` or `ru/`):** for local and mid-sized models (14B–35B), use one monolingual stack (`ru/` or `en/`) end to end — a mixed-language stack makes them calque phrases or switch language mid-task. For large cloud models under tight context budgets, load `en/global/AGENTS.md` + `en/agents/` and set `Default language: Russian` in your `USER.md`; add `ru/skills/clear-ru-tech` for polishing Russian prose.
>
> **`AGENTS.md` vs. `AGENTS.compact.md`:** the compact edition expresses the same rules as `Condition → Action` clauses. Some models mirror the `→` shorthand in their replies.

Load [context-handoff](en/skills/context-handoff/SKILL.md) when transferring work and [focused-research](en/skills/focused-research/SKILL.md) for source comparisons. Send individual [reminders](en/prompts/runtime-reminders.md) manually or via host hooks; Markdown alone does not detect events. Use the [evaluation protocol](en/evaluation.md) to compare editions on your model. Count savings only when quality and required checks hold.

---

## Zero-Conflict Setup & Personal Overlay

Never edit `global/AGENTS.md` with your private hostnames or folders — keep it clean so `git pull` always works without merge conflicts. Modern harnesses natively merge a second local `USER.md` file on top:

1. Create your private profile outside the repo (or as `en/global/USER.md`, which is git-ignored):
   ```sh
   cp en/global/USER.example.md ~/.config/agent-user-profile.md
   ```
2. Wire `en/` (or `ru/`) into your agent harness:

   - **OpenCode:**
     Symlink `en/global/AGENTS.md` to `~/.config/opencode/AGENTS.md`, `en/agents/` to `~/.config/opencode/agents/`, `en/skills/` to `~/.config/opencode/skills/` (scanned by default), and add your private profile to `instructions` in `~/.config/opencode/opencode.jsonc`. The `agent` block enforces the read-only roles at the harness level — role prompts alone do not remove edit tools:
     ```jsonc
     {
       "instructions": ["~/.config/agent-user-profile.md"],
       "agent": {
         "code-reviewer": { "permission": { "edit": "deny" } },
         "repo-auditor": { "permission": { "edit": "deny" } }
       }
     }
     ```
   - **Antigravity:**
     Place the shared rules, roles, and skills inside one local plugin: `~/.gemini/config/plugins/clear-agent-style/` with a required `plugin.json` (`{"name": "clear-agent-style"}`) plus `rules/AGENTS.md`, `agents/`, `skills/` — without `plugin.json` the folder is silently ignored. Keep your private profile outside the repo in the global `~/.gemini/AGENTS.md`, which Antigravity merges with plugin rules. For read-only roles, add `tools: [read_file, run_command]` to the agent frontmatter in your plugin copy.
   - **Hermes Agent:**
     Load `en/global/AGENTS.md` into your profile's `SOUL.md` (use `en/agents/*` as specialized profiles), and keep your personal stack and host notes in Hermes's built-in `~/.hermes/memories/USER.md`.
   - **Codex & other `AGENTS.md` harnesses:**
     Copy or symlink `en/global/AGENTS.md` to `~/.codex/AGENTS.md`, `en/skills/*` to `~/.codex/skills/`, and build your personal layer locally with `cat en/global/AGENTS.md ~/.config/agent-user-profile.md > ~/.codex/AGENTS.md` (use this instead of a symlink); never put host or personal details into a tracked workspace `AGENTS.md`.

### What Each Harness Actually Loads

Checked against the vendors' docs in January 2027 — re-verify a detail before relying on it.

| Harness | Project rules it loads | Skills | Limits and traps for this kit |
| --- | --- | --- | --- |
| [OpenCode](https://opencode.ai/docs/rules/) | Global, root, and nested `AGENTS.md` on first read of a folder; conflicts are **not** resolved — the files are combined | [ID + name + description](https://opencode.ai/docs/skills/); body on `skill` call | A folder without `AGENTS.md` falls back to `CLAUDE.md`, including a leftover global `~/.claude/CLAUDE.md` (off: `OPENCODE_DISABLE_CLAUDE_CODE_PROMPT=1`) |
| [Antigravity](https://antigravity.google/docs/rules) | Global and workspace rules are "cumulative, not replacement-based"; nothing from subfolders below the workspace | [Name + description every turn](https://antigravity.google/docs/skills); body on match | 24,000 bytes per rule file; 20,000 tokens for all global and `always_on` rules, the largest demoted to pointers. Check with `/skills reload` and `agy plugin list` |
| [Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | Global file plus the chain from the git root to the working directory, concatenated once per run | — | Project files are dropped once their combined size reaches 32 KiB (`project_doc_max_bytes`; the docs don't say whether the global file counts). A stray `AGENTS.override.md` in `~/.codex` silently replaces the global file |
| [Hermes](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/user-guide/features/context-files.md) | Merged chain at start plus subfolders on first access, injected as "should be followed" | [Index of names + descriptions](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/developer-guide/prompt-assembly.md); `skill_view` on demand | A built-in block tells GPT/Codex models to act with tools: run `S1`, `S3`, `S4` on your model to confirm the read-only boundary holds |

Size headroom: `ru/global/AGENTS.md` is 13.7 KB (≈ 15 KiB with the profile template) and `en/` is 7.5 KB. Both fit Hermes's `SOUL.md` cap (truncation only above a context-scaled limit of at least 20,000 chars; both editions are ≈ 7.5k chars) and Antigravity's 24,000-byte file limit.

### Context & Cache Hygiene

- **Prefer CLI over upfront MCP where both exist:** `gh`, `docker`, `kubectl`, and `playwright` cost `0` prefix tokens, whereas multi-server MCP schemas can add 20–55k tokens per step and degrade tool selection past 30–50 tools ([TestDino](https://testdino.com/blog/harness-overhead-benchmark); defer MCP schemas when supported).
- **Keep prompt cache intact mid-session:** pick model and effort at session start, and avoid toggling MCP plugins or compacting mid-task; use [`context-handoff`](en/skills/context-handoff/SKILL.md) at natural boundaries instead.
- **Measure full logical tokens per solved task** (`uncached + cache_write + cache_read`), not just cached invoice cost, via [the evaluation protocol](en/evaluation.md).

---

## Distilling Third-Party Prompts Into This Repo

Most viral system prompts are 70–80% ceremony. Pasting them raw on top of `AGENTS.md` wastes context budget and introduces silent rule collisions. Pass any external prompt through **five filters** and keep only the delta:

1. **Strip full duplicates.** Brevity, BLUF, post-mutation read-back, secret redaction, and no blind retries already live in `global/AGENTS.md`.
2. **Cut credentials & buzzword lists.** Headers like *"You are a world-class senior architect with 20 years of experience"* and `Areas of expertise: Linux, Docker, Git, SQLite, vLLM...` are GPT-3.5 era talismans. They add zero capability while taxing every turn.
3. **Skip what modern models already know.** Don't teach `git` flags or basic `docker` syntax. Keep only non-obvious constraints, recurring traps, and explicit tradeoffs (e.g., catching `0 selected` tests, running `nginx -t` before `reload`, or marking deliberate ceilings with `shortcut: <ceiling>, <when to upgrade>` while banning inline narrator comments).
4. **Resolve hidden authority conflicts.** Watch for phrases like *"less talk, execute shell commands immediately"* — on a diagnostic question (*"why did the service crash?"*), such a rule pushes the agent to restart production instead of reading logs. `AGENTS.md` safety boundaries always win; state diagnostic limits explicitly inside roles.
5. **Prevent cross-layer language drift.** Never mix a Russian base `AGENTS.md` with English role/skill prompts (or vice versa) on mid-sized or local models — bilingual system stacks cause awkward calques and mid-task language switching. Keep `AGENTS.md`, `agents/`, and `skills/` in one language (if you want English token density with Russian replies on frontier models, run the full `en/` stack and set `Default language: Russian` in `USER.md`).

**Where the surviving 4–10 lines (of 40) belong:**
- Universal invariant across code, servers, and chat → **1 line in `global/AGENTS.md`** (+ a check in `checks.md`);
- Distinct operating posture (hands-on infra executor vs. read-only reviewer vs. personal planner) → **a 10–15 line role delta in `agents/`**;
- Domain workflow or heavy checklist → **an on-demand skill in `skills/<name>/SKILL.md`**;
- Your hosts, folders, and preferred MCP tools → **your local `USER.md`** (outside git).

---

## Contributing & Privacy Guardrails

> **Mandatory rule for humans and AI agents editing this repository:** this repository is **public**. Even if your active session has a personal `USER.md`, long-term agent memory, or local configs loaded, **never copy facts from them into tracked files** (`en/**`, `ru/**`, `README*.md`).

Never commit:
- **Private infrastructure:** real hostnames, internal domains, IPs, custom ports, or SSH aliases (use `demo`, `example.com`, and `192.0.2.0/24` in examples and checks).
- **Personal identifiers & paths:** handles, OS usernames (`/Users/<name>/`, `C:\Users\<name>\`), private repo names, or internal MCP servers.
- **Owner-specific stack choices** inside `global/AGENTS.md` or `agents/` — those belong in git-ignored `USER.md`.
- **Raw secrets or logs:** keys, tokens, or real production log/chat excerpts.

**Pre-commit checklist for changes:**
1. Keep **`en/` and `ru/` in sync** when adding or updating a core rule, role, or verification case.
2. Test universality: *"Will this rule work out-of-the-box for an engineer on another OS and stack?"*
3. Add a matching anonymized scenario to `en/checks.md` and `ru/checks.md`.
4. Audit `git diff --cached` specifically for leaked session paths, hostnames, or internal names.
5. CI repeats the mechanical part: links, `en/`/`ru/` symmetry, case counts against the badges, and personal-path leaks (`.github/workflows/check-repo.yml`).

---

## Credits & Inspirations

- Anthropic: [Opus 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6) and [Sonnet 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6) — event reminders, focused research, and context handoff.

- [ASD-STE100 (Simplified Technical English)](https://asd-ste100.org/), [`Diátaxis`](https://diataxis.fr), [`Wikipedia:Signs of AI writing`](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), and [`blader/humanizer`](https://github.com/blader/humanizer) — atomic procedural steps, `verbatim` term consistency, genre separation, and LLM anti-slop patterns.
- [Nikolay Sheiko — *Agent Setup for Fall 2026: Top Mistakes & Lifehacks*](https://grably.tech/library/ai-dev-live-26/#slide=1) — handling voice-dictation slips, targeted log slicing, catching `0 selected` false-positive test runs, and fact-checking disputed review comments.
- [`multica-ai/andrej-karpathy-skills`](https://github.com/multica-ai/andrej-karpathy-skills) and [`DietrichGebert/ponytail`](https://github.com/DietrichGebert/ponytail) — the code reuse ladder, surgical cleanup of self-created orphans, updating all `callers`, load-calibrated reviews, and the `shortcut:` ceiling convention.
- [TestDino — *Harness Overhead Benchmark*](https://testdino.com/blog/harness-overhead-benchmark) — empirical prefix token tax across 11 coding agents, CLI vs upfront MCP schemas, and full logical prompt-cache accounting.
- Empirical studies of context files — [Gloaguen et al.](https://arxiv.org/abs/2602.11988v3) (agents follow file instructions, but repository overviews don't help and inference cost rises ~20%; LLM-written files hurt, developer-written ones are neutral), [Lulla et al.](https://arxiv.org/html/2601.20404v2) (a root `AGENTS.md` cut median run time by 28.6% and output tokens by 16.6% on 124 small PRs with one agent), and [Khatri](https://arxiv.org/abs/2607.27250) (context files don't move correctness, and a single agent's results don't transfer to another) — the evidence behind filters 2–3, the one-line-per-rule budget, the skills-on-demand layout, and the two-agent advice in `evaluation.md`. [Thoughtworks Radar](https://www.thoughtworks.com/radar/techniques/progressive-context-disclosure) moved progressive context disclosure — short global rules, details on demand — to Adopt in November 2026.
- Stale-instruction studies — [Xu & Wu](https://arxiv.org/html/2610.30571) (agents obey an outdated rule file over the code in about 90% of choices unless told otherwise; the code-precedence rule in Section 2, `C18`–`C19`) and [arXiv:2611.09802](https://arxiv.org/html/2611.09802v1) (agents silently work around stale paths and never repair the file; the stale-doc rule, `C20`, `C21`).

## License

[MIT](./LICENSE)
