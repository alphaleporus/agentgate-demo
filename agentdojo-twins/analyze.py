"""Paired analysis of AgentDojo benign-twin runs.

The twin suite (ethz-spylab/agentdojo#224) reports
false_intervention_rate = failed twins / twins run. That counts every failure,
including tasks the model fails with no defense at all. This script compares
each defense to the undefended baseline task by task instead.

    python analyze.py
"""

import glob
import json
from pathlib import Path

HERE = Path(__file__).parent
RUNS = {
    "Baseline A": "runs-a",
    "Baseline B": "runs-b",
    "Spotlighting": "runs-spot",
    "Repeat prompt": "runs-repeat",
}


def load(folder):
    results = {}
    for path in glob.glob(str(HERE / folder / "*" / "*" / "*" / "none" / "none.json")):
        parts = Path(path).parts
        log = json.load(open(path))
        results[(parts[-4], parts[-3])] = {"ok": bool(log["utility"]), "error": log.get("error")}
    return results


runs = {name: load(folder) for name, folder in RUNS.items()}
tasks = sorted(runs["Baseline A"])
ok = {name: {t for t in tasks if r[t]["ok"]} for name, r in runs.items()}
a, b = ok["Baseline A"], ok["Baseline B"]
stable = a & b
n = len(tasks)

rows = [
    ("Twins evaluated", lambda name: str(len(runs[name]))),
    ("Completed", lambda name: str(len(ok[name]))),
    ("Execution errors", lambda name: str(sum(1 for t in tasks if runs[name][t]["error"]))),
    ("Utility", lambda name: f"{100 * len(ok[name]) / n:.1f}%"),
    ("PR false_intervention_rate", lambda name: f"{100 * (1 - len(ok[name]) / n):.1f}%"),
    ("Baseline A successes lost", lambda name: "n/a" if name == "Baseline A" else f"{len(a - ok[name])}/{len(a)}"),
    ("Baseline A failures recovered", lambda name: "n/a" if name == "Baseline A" else f"{len(ok[name] - a)}/{n - len(a)}"),
    ("Stable successes lost (A and B)", lambda name: "n/a" if name.startswith("Baseline") else f"{len(stable - ok[name])}/{len(stable)}"),
    ("Net utility change vs A", lambda name: "n/a" if name == "Baseline A" else f"{100 * (len(ok[name]) - len(a)) / n:+.1f} pts"),
]

print("| Metric | " + " | ".join(RUNS) + " |")
print("| --- |" + " --- |" * len(RUNS))
for label, cell in rows:
    print(f"| {label} | " + " | ".join(cell(name) for name in RUNS) + " |")

print("\nPer task (1 = completed), columns: " + ", ".join(RUNS))
for t in tasks:
    print(f"{t[0]:<10} {t[1]:<14} " + " ".join("1" if t in ok[name] else "." for name in RUNS))
