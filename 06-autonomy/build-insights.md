# Build Insights: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 4, what you learned building it
>
> ✅ **What this validates:** you can reflect on what building it taught you, by the end you'll have proven the friction, the learning, and the aha that changes how you'd design your next agent.

## Friction

Most friction came when a bound changed from 10 to 6 stories in `.env` but did not change in `team-norms.md`. Cortex quoted the old cap, and the critic did not notice it.

## Learning

- Even in a fairly safe environment, you need to think in advance about the worst scenario and what could go wrong.
- Understand what needs human attention and what does not.
- Trust must be earned.

## Aha moment

Escalations themselves can leak. The message meant for a human may carry confidential information to others.

## What you'd do differently

Keep every bound in one place, one master, read by both the code and the norms. Measure each eval over a series of runs, not just one.
