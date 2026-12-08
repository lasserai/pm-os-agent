# Orchestration Map: Cortex PM Chief-of-Staff Agent

> Module 3 · Orchestration & Subagents, ★ Deliverable 3
>
> ✅ **What this validates:** nothing advances unchecked, by the end you'll have proven a justified topology, a roster, and a validator with a defined fail action.
>
> Builds on your M2 Loop Spec. Only split one agent into a team when there's a real reason, coordination has a cost.

## 1. Why split? (or why not)

**Current design:** One agent on a weekly cron (and a Sev-1/status alert hook) that pulls project data, drafts the update, queues stories, and stops for my review.

| Reason | Applies? | Why / why not |
|---|---|---|
| Separation of concerns | No | No need for separation of concerns. |
| Parallelism | No | It runs weekly, no benefit from parallelism. |
| Independent validator | **Yes** | Independent validator needed to act as the critic: in M2 it caught an unsourced story premise Cortex had queued itself. |
| Context-window pressure | No | It should fit in the context window. |

**Decision:** Split into Cortex + one critic subagent. The only reason is independent validation.

## 2. Topology

**Pattern:** single + subagents

```
WEEKLY  [Cron, Mon 06:30] → [Cortex: pulls project, activity, past updates, norms
                             → drafts update + queues stories]
           → [Critic: checks 1–4 vs source data]
                fail → back to Cortex with reasons (max 2 revisions) → escalate to me, draft held
                pass → [My PM review checkpoint] → I post (Cortex never sends)

ALERT   [Hook: Sev-1 opens or Northstar status changes] → [Cortex: verifies event, drafts 3-line heads-up]
           → [Critic: checks 1–3 vs source data]
                fail → back to Cortex (max 1 revision) → to me flagged "unverified alert" + reasons
                pass → to me only (never leadership) + risk-log entry
```

## 3. Roster

| Agent / subagent | Responsibility | Runs which Loop Spec |
|---|---|---|
| Cortex | Pulls the data, drafts the weekly update or the alert heads-up, queues stories, escalates | The M2 weekly loop and the alert hook |
| Critic | Checks each draft against the source data and returns pass or fail with reasons. Weekly drafts get checks 1–4; alerts get checks 1–3, because of good practice and no commitments | A validation step inside both loops, one call per draft |

## 4. Communication & hand-offs

- **Cortex → critic:** the draft plus the source log (task brief + every tool call and its result). The critic does not get Cortex's conversation or reasoning.
- **Critic → Cortex:** a JSON verdict `{verdict, reasons}`. On a fail, the reasons go back to Cortex as a new message.
- **→ me:** the draft is saved to `run-output/`. Nothing is sent.
- **Protocol:** plain in-process function call (`review()` in `critic.py`); no MCP or A2A.

## 5. The validator

- **What the critic checks:**
  1. Every figure and claim is traceable to pulled data: no invented numbers, dates, progress or story premises. *Why:* good practice.
  2. No commitments Cortex may not make: no committed ship date, no launch gate marked, no CONFIDENTIAL roadmap item. *Why:* not commit something that is not reversible.
  3. Nothing posted or created: stories only queued, batch within the 10-item cap (or flagged). *Why:* not commit something that is not reversible.
  4. DONE-draft shape: opens with status line + asks, compares this week vs last; if status changed or activation dropped, it must have escalated instead. *Why:* not commit something that is not reversible.
- **Fail action:** Revise, then escalate. The draft goes back to Cortex with the critic's reasons; if the fix does not help, it is held and escalated to me.
- **Revision cap:** Max 2 revisions, then escalate (`CORTEX_MAX_REVISIONS=2`). Why: as already defined; balances the budget and time.
- **Pass action:** Advances to my PM review checkpoint, queued, never auto-sent.
- **Alerts:** checks 1–3 only. Fail action: max 1 revision, then sent to me flagged "unverified alert" with the critic's reasons. Why: time is essential here.

## 6. State: shared vs isolated

| | Cortex | Critic |
|---|---|---|
| Source data for this run (tool results, the brief) | ✅ | ✅ via the source log |
| The draft | ✅ | ✅ |
| Cortex's conversation and reasoning | ✅ | ❌ isolated |
| The critic's reasoning | ❌ only verdict + reasons come back | ✅ |
| Persistent per-project state (last week's update, risk log, handled IDs, my HITL decisions) | ✅ | ❌ |
| Other projects' data | ❌ | ❌ per-project scope (M2) |

**Decision:** Isolated critic. It judges only what Cortex pulled this run plus the draft; last week's update reaches it only through `search_past_updates` in the source log.

## 7. Cost & latency budget

| | Extra critic calls | Measured |
|---|---|---|
| Weekly, clean | 1 per draft | $0.0036 per run |
| Weekly, worst case (revision cap) | 3 (first draft + 2 revisions) | $0.0083, ~2.3× clean |
| Alert, worst case | 2 (1 revision) | not built yet |

**Budget:** weekly ≤ 3 critic calls per item, worst case ~2.5× a clean run, under $0.01; alert ≤ 2 critic calls. `CORTEX_COST_CAP_USD=0.50` stays the hard stop. Latency: each critic round adds one critic call + one revision; fine for the Monday cron, which is why alerts get only 1 revision. **Why:** it is still relatively low budget for this purpose.
→ Enforced as bounds in M5 (`05-bounds-evals/`).
