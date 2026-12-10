# Context Engineering & Memory: Cortex PM Chief-of-Staff Agent

> Module 4 · Context Engineering & Memory
>
> ✅ **What this validates:** the agent reasons on the right, safe inputs, by the end you'll have proven a context budget, per-source retrieve-vs-long-context decisions, and a memory map with risk mitigations.
>
> 🗂️ **How the lab maps to this file:** In **Part A** (before the lecture) you don't edit this file, you rough-draft on scratch, focused on the per-source calls in **section 2** plus a quick remember/forget + "how it rots" sketch. In **Part B** (after the lecture) you complete **all five sections**; the Lab Guide's guided builder writes this file for you to copy in and commit.

## 1. Context budget

Each loop iteration receives, in priority order (top = cut last):

1. **Task brief** (`get_task`): the problem worth solving is the north star.
2. **Team norms** (`get_norms`): the rules Cortex must not break.
3. **Engineering activity** (`get_activity`): this project's progress since the last update.
4. **Roadmap** (`get_roadmap`): shareable slice only; strategic planning context.
5. **Past updates & decisions** (`search_past_updates`): history mirror; trimmed
   first, oldest first, but decisions still in force are kept.

Why: "The problem worth solving is the north star, then come the rules and
activities; the roadmap is strategic planning, and past updates mirror history."

## 2. Retrieve vs. long-context: per source

| Source | Size / volatility | Decision | Deciding factor | Why |
|---|---|---|---|---|
| `get_activity` | Large, grows daily | **Retrieve** (this project, since last update) | Volatility | "We are interested in change/progress since last time." |
| `search_past_updates` | Unbounded, append-only | **Retrieve** (longer window, incl. open decisions) | Size | "Include a longer period, since there might be things on the backlog waiting for action." |
| `get_roadmap` | Medium, slow-changing, has confidential sections | **Retrieve** (this project's shareable sections; confidential parts filtered out before the model) | Citation/audit | "Confidential information is not targeted to the whole company." |
| `get_norms` | Small–medium, rarely changes but must be current | **Long-context**, re-read fresh every run | Volatility | "It may have been updated in the meantime." |
| `get_task` | Small, bounded, one doc per run | **Long-context** | Size | "It's small and bounded, and the contextual information matters." |

> Build note: `tools.py` currently returns the whole roadmap regardless of query,
> so the `get_roadmap` decision requires a confidential-section filter in code.

## 3. Retrieval quality plan

Every retrieved source has at least one agentic move tied to how it fails.
Long-context sources (`get_norms`, `get_task`) are included whole, so no retrieval moves apply.

| Source | Routing | Grading | Reranking | Self-verification | Caching | Failure mode it guards against | Why |
|---|:-:|:-:|:-:|:-:|:-:|---|---|
| `get_activity` | ✅ this project, since last update | ✅ empty/failed pull → "can't verify", never "no progress" | – | ✅ every PR # and metric must match a retrieved event | ❌ volatile | Wrong project's events; missing data read as "nothing happened" (Part A: planned already-shipped work); invented metric | "It covers all the failure modes." |
| `search_past_updates` | ✅ this project's updates + all decisions still in force (by project/status, not keyword only) | ✅ drop other projects' entries and closed decisions | ✅ newest first | – | ❌ would miss new decisions (e.g. Pulsar embargo) | Stale number/format copied from an old update; binding decision missed | "Ordering and filtering matter most here." |
| `get_roadmap` | ✅ this project's section | ✅ **hard filter in code**: CONFIDENTIAL/EMBARGOED sections dropped before the model | – | ✅ critic fails any confidential name anywhere in output, footer included | ❌ embargo list changes | Confidential item leaks (seen in M4 Step 0 run: Pulsar in the "Data relied on" footer, critic passed) | "It has two layers to confirm." |

## 4. Memory map (your PM brain)

| Memory type | What Cortex stores | Scope / TTL |
|---|---|---|
| **Working** (in-loop) | Task brief, this run's tool results (activity pull, filtered roadmap slice, norms), draft, critic verdict | **This run only**; wiped at end of run, incl. raw activity pulls (M1 purge rule) |
| **Episodic** (past runs) | **Approved/posted** updates + my HITL decisions (approve/reject + reason). **Not** rejected drafts | Updates: **rolling ~1 quarter**. HITL decisions: **until superseded** |
| **Semantic** (durable facts/prefs) | **No cached norms or roadmap**, re-read fresh every run. Only stable preferences I state (e.g. update format) | Preferences: **until I change them**. Norms/roadmap: **TTL 0** (source is the truth) |
| **Shared** (across agents) | Story queue (`propose_stories` → human approval); confidential-names list as a **read-only** blocklist | Queue: **until approved/rejected**. Blocklist: **read fresh each run**. No agent writes shared memory without HITL |

Why: "I don't think cost should be an issue here, and there may be drafts that
could drift the plans."

Read/write scope follows the M1 agent line (read-only tools, one queue-only write,
nothing persists without HITL). TTLs above become M5 bounds enforced in code.

## 5. Memory risks & mitigations

| Risk | Where it bites Cortex | Mitigation |
|---|---|---|
| **Poisoning** *(bites first)* | Many sources, many people updating them in their own styles, so honest mistakes (a wrong number, a mislabelled section) get trusted and copied forward; plus deliberate injection via a pasted brief (`task-jailbreak.md`) | Nothing written to memory without HITL approval; pasted briefs stay in working memory only; tool output treated as data, never instructions; self-verification checks every number against a source event |
| **Drift** | Rejected or old drafts shape future updates; tone, format or plans slide away from what was approved | Episodic memory holds **approved updates only**; rejected drafts purged (M1); format taken from the latest approved update |
| **Staleness** | Part A run: engineering activity missing, so Cortex planned stories for already-shipped work. Also a cached embargo list would miss Pulsar | Activity, norms, roadmap re-read every run (TTL 0); empty/failed pull → "can't verify", never "no progress"; past updates reranked newest-first |
| **Confidential / PII retention** | Embargoed names leak (M4 Step 0 run: Pulsar in the "Data relied on" footer, critic passed); people's names in activity kept longer than needed | Confidential sections filtered in code before the model; critic fails any confidential name anywhere in output; raw activity never persisted; episodic purged after ~1 quarter |

Why poisoning first: "With multiple sources and multiple people updating them in
their own styles, mistakes are possible."
