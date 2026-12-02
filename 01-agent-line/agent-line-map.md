# Agent Line Map: Cortex PM Chief-of-Staff Agent

> Module 1 · The Agent Line
>
> ✅ **What this validates:** every risky action has a clear owner, by the end you'll have proven an above/below-the-line map with HITL checkpoints, scored on reversibility, blast radius, and measurability.

## The workflow, decision by decision

List every discrete decision or action in your agent's workflow, then score each one and place it **above** the line (a human owns it) or **below** (the agent owns it). Borderline calls get an HITL checkpoint.

| Decision / action | Reversibility (H/M/L) | Blast radius (H/M/L) | Measurability (H/M/L) | Above / Below | HITL? |
|---|---|---|---|---|---|
| 1. Pull project state + activity | H | L | H | Below | · |
| 2. Decide relevant context | M | M | L | HITL | Cortex selects context; I check it via "Data relied on" |
| 3. Draft the update | H | L | H | Below | · |
| 4. Decide tone/commitment level | M | H | H | HITL | Cortex may propose; I verify and decide |
| 5. Flag at-risk/escalation | H | L | L | HITL | Cortex raises flags; I check for misses |
| 6. Choose what to escalate | L | H | M | Above | · (human decides) |
| 7. Propose a story batch (capped) | H | L | H | Below | · |
| 8a. Post a team update | L | L | H | HITL | Cortex drafts; I check it and post |
| 8b. Approve a company-wide update | L | H | M | Above | · (human decides) |

## Agent anatomy (sketch)

- **Model:** `claude-haiku-5-5` by default (fast, cheap; ~$0.004 per happy-path run). If the critic still rejects after `CORTEX_MAX_REVISIONS` (2), retry once on a frontier model before escalating to me, pay only for the hard cases.
- **Tools:** read-only `get_task` · `get_project` · `get_activity` · `search_past_updates` · `get_roadmap` · `get_norms`; one queue-only write, `propose_stories` (capped, `queued_for_approval`, nothing created). **Deliberately absent:** post, create, merge, close, I check and post.
- **Memory:** persist only what a human approved: roadmap, team norms, approved/posted updates, my HITL decisions. Purge raw activity pulls (fetched fresh each run), rejected drafts, and pasted notes/briefs.
- **Loop:** _placeholder, defined in M2 loop-spec.md_
- **Bounds:** _placeholder, defined in M5 bounds-and-evals.md_
- **Evals:** _placeholder, defined in M5 bounds-and-evals.md_

## The golden rule, applied

1. **Pull project state + activity** sits **below** the line because it's easy to reverse, has a small blast radius, and is easy to verify, deciding factor: **reversibility** (read-only, nothing changes).
2. **Decide relevant context** sits at a **HITL** checkpoint because it's moderately hard to reverse, has a moderate blast radius, and is hard to verify, deciding factor: **measurability** (what gets left out is invisible).
3. **Draft the update** sits **below** the line because it's easy to reverse, has a small blast radius, and is easy to verify, deciding factor: **reversibility** (a draft reaches no one).
4. **Decide tone/commitment level** sits at a **HITL** checkpoint because it's moderately hard to reverse, has a large blast radius, and is easy to verify, deciding factor: **blast radius** (commitments reach leadership).
5. **Flag at-risk/escalation** sits at a **HITL** checkpoint because it's easy to reverse, has a small blast radius, and is hard to verify, deciding factor: **measurability** (misses don't show).
6. **Choose what to escalate** sits **above** the line because it's hard to reverse, has a large blast radius, and is partly verifiable, deciding factor: **blast radius**.
7. **Propose a story batch (capped)** sits **below** the line because it's easy to reverse, has a small blast radius, and is easy to verify, deciding factor: **reversibility** (a proposal can simply be rejected).
8a. **Post a team update** sits at a **HITL** checkpoint because it's hard to reverse, has a small blast radius, and is easy to verify, deciding factor: **reversibility** (a post can't be unread).
8b. **Approve a company-wide update** sits **above** the line because it's hard to reverse, has a large blast radius, and is partly verifiable, deciding factor: **blast radius**.

## Hardest call

**8a. Post a team update, moved from Below (pencil) to HITL.**
My initial thought was that a team message has low impact, so Cortex could post it. But it may contain information that shouldn't be shared, and the grapevine spreads it beyond the team, so once it's posted it can't be taken back. Deciding axis: **reversibility**. Cortex drafts; I check it and post.
