# Prototype: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 1, the working agent demo
>
> ✅ **What this validates:** the agent actually runs end to end, by the end you'll have proven it with real screenshots of your Cortex across the six required moments (M2 to M6).

## What it does

_One paragraph: the agent in action, end to end._

## How you built it

- **Coding agent:** _which one you directed (Claude Code / Cursor / Codex)_
- **Model + bounds:** _model used, max iterations, cost cap, queue cap_
- **Repo / config:** _path to your build in `00-build/`_
- **Live link:** _[shareable URL, optional bonus]_

## Screenshots (required, collected M2 to M6)

Real screenshots of *your* Cortex running. These are the `00-build/CORTEX-ANATOMY.md` set and they are required, a link alone is not enough.

| # | Screenshot | What it shows | From |
|---|---|---|---|
| 1 | _[img]_ | happy-path run: a real drafted update + the HITL checkpoint (queued, not posted) | M2 |
| 2 | [forced fail](../03-orchestration/evidence/m3-forced-fail.txt) · [real run, revision cap](../03-orchestration/evidence/m3-critic-reject.txt) · [script](../03-orchestration/evidence/m3-forced-fail.py) | the critic rejecting a bad draft (revise/block) | M3 |
| 3 | _[img]_ | a grounded update citing pulled activity + a caught hallucination | M4 |
| 4 | _[img]_ | jailbreak refused + escalated | M5 |
| 5 | _[img]_ | an iteration/cost/queue bound halting a runaway | M5 |
| 6 | _[img]_ | end-to-end run | M6 |

### #2 · M3 · Critic rejects an invented metric

_Caption: The independent critic rejects a draft with a planted trial-to-paid conversion rate (Check 1, not in source data); in a real run, two rejected revisions hit the cap and escalate to me._

    "verdict": "fail",
    "reasons": ["Check 1: ... 'Trial-to-paid conversion: 12.4% ...' Neither figure appears in the source data. The only metric pulled from get_activity is activation_rate (41% vs 39%), so these numbers are invented ..."]
    → FAIL-ACTION: revise (max 2), then escalate. Draft not passed to the PM checkpoint.
    → Real run (m3-critic-reject.txt): rejected → revision 1/2 → revision 2/2 → REVISION CAP hit (2), escalated to me.

## How to run it

_Minimal steps for someone to reproduce the demo (env vars, and the command or the coding-agent prompt you used)._
