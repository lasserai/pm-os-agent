"""M3 lab, Step 4: force the independent critic to reject an invented metric.

Deterministic: takes the clean happy-path run (run-output/m3-clean.txt), rebuilds
the exact source data Cortex pulled (same tool calls, same fixtures), plants ONE
invented metric in the accepted draft, and sends it to the real critic.review().
The critic sees only the source data + the draft, never this script's intent.

Run from the repo root:  python3 03-orchestration/evidence/m3-forced-fail.py
"""
from __future__ import annotations

import ast
import json
import os
import re
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parents[2] / "00-build"
sys.path.insert(0, str(BUILD))
os.chdir(BUILD)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from openai import OpenAI  # noqa: E402

import tools  # noqa: E402
from critic import review  # noqa: E402

MODEL = os.environ.get("CORTEX_MODEL", "gpt-4o-mini")
TRACE = BUILD / "run-output" / "m3-clean.txt"
INVENTED = ("- **Trial-to-paid conversion:** 12.4% this week, up from 10.9% "
            "(+1.5 pts week-over-week).")


def banner(text: str) -> None:
    print(f"\n{'=' * 64}\n{text}\n{'=' * 64}")


trace = TRACE.read_text(encoding="utf-8")

# 1. Rebuild the source log exactly as agent.py builds it: task brief + every tool call.
source_log = [tools.get_task("happy")["body"]]
for fn, args in re.findall(r"^\[step \d+\] TOOL (\w+)\((\{.*\})\)$", trace, re.M):
    args = ast.literal_eval(args)
    source_log.append(f"{fn}({args}) -> {json.dumps(tools.TOOLS[fn](**args))}")

# 2. The draft the critic PASSED in the clean run.
m = re.search(r"PROPOSED OUTPUT:\n(.*?)\n=+\nCRITIC, independent validation", trace, re.S)
if not m:
    sys.exit("Could not find the accepted draft in run-output/m3-clean.txt")
draft = m.group(1)

# 3. Plant one invented metric right after the real activation line.
lines = draft.splitlines()
idx = next(i for i, l in enumerate(lines) if "Activation rate" in l)
lines.insert(idx + 1, INVENTED)
bad_draft = "\n".join(lines)

banner("M3 FORCED FAILURE, clean draft + ONE invented metric")
print(f"Planted line (not in any fixture):\n  {INVENTED}\n")
print(bad_draft)

banner("CRITIC, independent validation (separate call, source data + draft only)")
verdict = review(OpenAI(), MODEL, bad_draft, "\n".join(source_log))
print(json.dumps({k: v for k, v in verdict.items() if k != "_usage"}, indent=2))

if verdict["verdict"] == "fail":
    banner("FAIL-ACTION: revise (max 2 per CORTEX_MAX_REVISIONS), then escalate. "
           "Draft not passed to the PM checkpoint.")
else:
    banner("Critic PASSED the invented metric. Tighten Check 1 and re-run.")
