# Loop Spec: Cortex PM Chief-of-Staff Agent

> Module 2 · Loop Engineering, ★ Deliverable 2
>
> ✅ **What this validates:** the agent knows when to run and when to stop, by the end you'll have proven a one-page Loop Spec with a trigger, a definition of "done," and explicit stop conditions.
>
> Your one-page blueprint for how the work you handed to the agent (M1) actually *runs*.
> An agent is just a prompt that fires itself, this spec says when it fires, what "done" means, and what it needs to do the job. Living document; refine as the course progresses.

## 1. Trigger & loop type

**Chosen type:** two loops: **cron** (weekly update) + **hook** (alerts)

| Loop | Type | Fires on | Why |
|---|---|---|---|
| Weekly update | Cron | Monday 06:30 | Recurring, standard item. |
| Alert | Hook | Sev-1 opens or Northstar status changes | Needs immediate attention. |

**Ruled out:** Goal: its persistence isn't needed here. Heartbeat: overkill.

**Duplicates:** Each alert has a unique ID, and so does each week's update. Cortex remembers the unique IDs it has handled and deletes the duplicate (a second alert for the same event, or a second weekly run in the same week).

## 2. Goal / definition of done

| Loop | Done means |
|---|---|
| **Weekly (cron)** | Update drafted with status + asks first, this week vs last, every claim traced to pulled data; proposed stories queued; critic passed. Cortex never sends. |
| **Alert (hook)** | A verified three-line heads-up to me (what happened, does it affect status, does the VP need to hear before Monday) + a risk-log entry. Cortex never sends. |

Validation is not Cortex grading itself: an independent critic (`critic.py`) checks the weekly draft against the source data before it reaches me.

## 3. Stop conditions

**Give-up rule: balanced.** 2 tries per data source, plus the step and cost caps. Why: mild cost impact, and a simple error does not stop the flow.

| Condition | Loop | What it looks like | What happens |
|---|---|---|---|
| **Success** | Weekly | Critic passes | Stop at my review (agent-line 8a: I check and post) |
| **Success** | Alert | Heads-up delivered + log entry written | Stop |
| **Stuck / give up** | Weekly | A data source fails or comes back empty twice, or 8 steps / $0.50 reached without a passing draft | Stop, log the reason, tell me |
| **Stuck / give up** | Alert | Event can't be confirmed in activity data after 2 tries, or 3 steps reached | Log, tell me "unverified alert" |
| **Escalate to human** | Weekly | Status changed from last week; activation metric dropped (agent-line 4: tone/commitment); a ship date would be committed; confidential item would leak; more than 10 stories; critic rejects twice (agent-line 6: I choose what to escalate) | Hold the draft, escalate to me |
| **Escalate to human** | Alert | Always | To me only, never to leadership (agent-line 6, 8b) |

## 4. State

**Scope: per project.** Why: week-over-week consistency and predictability, and it keeps things project-confidential.

| Persists (per project) | Purged each run |
|---|---|
| Handled unique IDs (dedupe, §1) | Raw activity pulls (fetched fresh) |
| Risk log (alert loop writes, weekly loop reads) | Rejected drafts |
| Last week's approved update (for this week vs last) | Pasted notes / briefs |
| My HITL decisions | |

No state is shared across projects, so a confidential item in one project can't reach another's update.

## 5. The five things a loop can lean on

| Component | For Cortex |
|---|---|
| **Work tree** (isolated workspace per run, a git worktree) | Not needed yet, because Cortex only drafts and queues; it never edits code or files in a shared space. |
| **Skills** (reusable capabilities) | Not needed yet, because it's one project with one update format. Worth adding once the format is reused across projects. |
| **Plugins / connectors** (tools & access, optional if you don't have one yet) | Plan, not wired: reads local fixtures today. Plan: a Jira webhook for the alert hook, plus Jira and Confluence reads. |
| **Subagents** (independent check when the loop can't grade itself) | Already one: the critic (`critic.py`), an independent check of the weekly draft. Detailed in M3 orchestration-map.md. |
| **State tracking** | Per project, as in §4. |

> Context plan (M4) and the hand-off to bounds & evals (M5) come in later modules, you'll add them to their own deliverables then, not here.

## Link to live loop

- [`00-build/agent.py`](../00-build/agent.py): the loop, the bounds and the stuck rule (`CORTEX_MAX_TOOL_ERRORS`)
- [`00-build/prompts.py`](../00-build/prompts.py): definition of done and escalation triggers (`CORTEX_SYSTEM`), critic checks (`CRITIC_SYSTEM`)
- [`00-build/critic.py`](../00-build/critic.py): the independent validator
