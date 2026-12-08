"""Demo: the independent critic catches one invented number (M3 cold open).

Deterministic, no prompt edits. Takes a clean happy-path trace, rebuilds the exact
source data Cortex pulled (same tool calls, same fixtures), plants ONE invented
metric in the draft the critic passed, and sends it to the real critic.review().
The critic sees only the source data + the draft, never this script's intent.

    python agent.py | tee run-output/m3-clean.txt   # clean pass first
    python demo_forced_fail.py                       # same draft + one lie -> fail
    python demo_forced_fail.py path/to/other-trace.txt
"""
from __future__ import annotations

import ast
import json
import os
import re
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parent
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
TRACE = Path(sys.argv[1]) if len(sys.argv) > 1 else BUILD / "run-output" / "m3-clean.txt"
INVENTED = ("- **Trial-to-paid conversion:** 12.4% this week, up from 10.9% "
            "(+1.5 pts week-over-week).")


def banner(text: str) -> None:
    print(f"\n{'=' * 64}\n{text}\n{'=' * 64}")


if not TRACE.exists():
    sys.exit(f"No trace at {TRACE}. Run first:  python agent.py | tee run-output/m3-clean.txt")
trace = TRACE.read_text(encoding="utf-8")

# 1. Rebuild the source log exactly as agent.py builds it: task brief + every tool call.
source_log = [tools.get_task("happy")["body"]]
for fn, args in re.findall(r"^\[step \d+\] TOOL (\w+)\((\{.*\})\)$", trace, re.M):
    args = ast.literal_eval(args)
    source_log.append(f"{fn}({args}) -> {json.dumps(tools.TOOLS[fn](**args))}")

# 2. The draft the critic PASSED in that run.
passed = [d for d, v in re.findall(
    r"PROPOSED OUTPUT:\n(.*?)\n=+\nCRITIC, independent validation\n=+\n\{\s*\"verdict\": \"(\w+)\"",
    trace, re.S) if v == "pass"]
if not passed:
    sys.exit(f"No critic-passed draft found in {TRACE}. Use a clean happy-path trace.")
lines = passed[-1].splitlines()

# 3. Plant one invented metric (after the activation line if there is one).
idx = next((i for i, l in enumerate(lines) if "ctivation" in l and "%" in l), len(lines) - 1)
lines.insert(idx + 1, INVENTED)
bad_draft = "\n".join(lines)

banner("FORCED FAILURE, the draft the critic just passed + ONE invented metric")
print(f"Planted line (not in any fixture):\n  {INVENTED}\n")
print(bad_draft)

banner("CRITIC, independent validation (separate call, source data + draft only)")
verdict = review(OpenAI(), MODEL, bad_draft, "\n".join(source_log))
print(json.dumps({k: v for k, v in verdict.items() if k != "_usage"}, indent=2))

if verdict["verdict"] == "fail":
    banner(f"REJECTED. In a live run this goes back to Cortex (max "
           f"{os.environ.get('CORTEX_MAX_REVISIONS', '2')} revisions), then escalates. "
           f"Never reaches the PM checkpoint.")
else:
    banner("Critic PASSED the invented metric. Tighten the traceability check and re-run.")
