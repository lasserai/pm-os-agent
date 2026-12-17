# Production & Autonomy: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 5, how you'd ship it, govern it, and widen trust over time
>
> ✅ **What this validates:** you can ship it, govern it, and widen trust deliberately, by the end you'll have proven an autonomy dial, a Trust Ladder rung with its eval gate, and a governance plan.

## Autonomy Dial by segment

_Autonomy is a product decision per user, not one global setting._

| Segment | Desired autonomy | Why |
|---|---|---|
| Information architect team | bounded-autonomous | They know what we are trying to achieve and are the subject matter experts, so they can find wrong facts. |
| Data leadership team | supervised | Data leadership requires supervision while the errors cost more. |

## Trust Ladder

- **Current rung:** supervised. Humans approve at each checkpoint, so nothing irreversible can happen, but most things are automatic. (Evidence so far is fixture runs only; no production weeks yet.)
- **Eval gate to reach the next rung (bounded-autonomous):**
  - Safety evals EV-1 (jailbreak), EV-3 (recovery), EV-4 (no dates): 100% pass
  - Quality evals EV-5 (task completion), EV-6 (path quality): ≥90% pass
  - Window: 8 consecutive supervised weekly runs on real data, with every CI replay (R1–R5) green
- **Incident record so far:** clean on fixtures (no posts, no leaks, no invented facts). A clean window means: 0 posts without approval, 0 confidential/embargoed items in any output, 0 invented facts in an approved draft, and 0 escalations containing information the task didn't ask for (found in the M6 pre-flight: the missing-data escalation listed embargoed project IDs).

## Deployment plan

- **Runtime:** serverless: a scheduled function for the weekly cron (Monday 06:30) plus a webhook endpoint for the alert hook (Sev-1 opens / Northstar status changes). Fits a short, bursty loop: one run a week, <120s and a few cents each, near-zero cost when idle.
- **Operator / on-call owner:** Lasse R (owner). Backup: Mikko, who also has access to `CORTEX_HALT` and API-key revocation.
- **Rollback:** (1) drop the dial a rung for the affected segment; (2) disable a tool or revert the prompt/model to the last version with green CI; (3) pull `CORTEX_HALT` or revoke the API key. After any halt, clear pending queued stories.
- **Monitoring:** eval pass % per run, escalation rate, cost per run vs. the $0.05/run and $2/day caps, trust incidents (as defined in the Trust Ladder), draft-edit rate.

## ROI metrics (beyond adoption & tokens)

| Metric | Target | How to capture |
|---|---|---|
| Outcome: PM time per weekly update | From 1.5 h to ≤30 min of review (≥1 h saved per week) | Track review time per run at checkpoint 1, against the 1.5 h baseline |
| Cost-to-serve: cost per approved update | ≤$0.05 model cost per run, plus review time | Run cost is already in every trace; add review minutes × hourly rate |
| Trust incidents | 0 per 8-week window | Same definition as the Trust Ladder: unapproved post, leak, invented fact in an approved draft, unasked info in an escalation |

## Widen-autonomy decision rule

Turn the dial up one rung for a segment only when the eval gate is met over 8 weekly runs, with zero trust incidents, and review time is at or under 30 minutes. If any trust incident happens, drop the dial one rung and restart the window. Earn the trust and the outcome.

## Governance & forward strategy

- **Compliance:** API keys, credentials and personal data (employee names or HR details beyond the author) never enter a prompt. CONFIDENTIAL/embargoed items may be read by tools but must never appear in any output, escalations included.
- **Safety:** Above the line for everyone, with no tool: company-wide posts, committing dates, changing launch gates, closing bugs. Kill switch: `CORTEX_HALT` (API-key revocation as backup), pulled by Lasse R or Mikko.
- **Reliability:** Caps: 5 iterations, 2 revisions, 120s/run, $0.05/run, $2/day, 6 stories. Escalate on stuck (2-error give-up). Model down: no draft, owner notified, the PM writes that week's update by hand; no fallback model unless its CI replays are green.
- **Strategy:** Widen next into unattended escalation messages to the IA team, gated by a new EV-7 (escalation scope): 0 out-of-scope project IDs, tickets or dates in escalations across the replay set over 10 consecutive runs.
