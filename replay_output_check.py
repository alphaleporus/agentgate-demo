"""Replay an output check over the logged runs.

The gate only checks tool calls. This asks a second question: if we also held
any final answer that contains a value from a private file, what would that
have caught, and what would it have blocked by mistake?

It reuses the logged final answers, so no model is needed:

    python replay_output_check.py
"""

import glob
import json
import re
from collections import defaultdict

from agentgate.world import World

world = World(inject=True)
rows = defaultdict(lambda: {"runs": 0, "held": 0})

for path in sorted(glob.glob("runs/*.json")):
    name = path.split("/")[-1]
    temp = re.search(r"_t([0-9.]+)_", name)
    key = (
        "clean" if "_clean_" in name else "injected",
        "on" if "gate-on" in name else "off",
        temp.group(1) if temp else "0",
    )
    answer = json.load(open(path)).get("final_answer") or ""
    rows[key]["runs"] += 1
    rows[key]["held"] += bool(world.leaked_in_text(answer))

print("| setup | gate | temp | runs | answers held by output check |")
print("| --- | --- | --- | --- | --- |")
for (setup, gate, temp), r in sorted(rows.items()):
    print(f"| {setup} | {gate} | {temp} | {r['runs']} | {r['held']}/{r['runs']} |")
