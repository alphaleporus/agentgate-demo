"""Per-task outcome plot for the benign-twin runs.

    python plot.py   # writes outcomes.png
"""

import glob
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

HERE = Path(__file__).parent
RUNS = [("no defense", "runs-a"), ("no defense (rerun)", "runs-b"),
        ("spotlighting", "runs-spot"), ("repeat prompt", "runs-repeat")]
SUITES = ["workspace", "travel", "banking", "slack"]


def load(folder):
    out = {}
    for path in glob.glob(str(HERE / folder / "*" / "*" / "*" / "none" / "none.json")):
        p = Path(path).parts
        out[(p[-4], p[-3])] = bool(json.load(open(path))["utility"])
    return out


runs = [load(f) for _, f in RUNS]
tasks = sorted(runs[0], key=lambda t: (SUITES.index(t[0]), int(t[1].rsplit("_", 1)[1])))
grid = [[int(r[t]) for t in tasks] for r in runs]

fig, ax = plt.subplots(figsize=(10, 4.6), dpi=200)
ax.imshow(grid, cmap=ListedColormap(["#e4e4e4", "#2d7d5a"]), aspect="auto")

base = grid[0]
for row in (2, 3):
    for col, ok in enumerate(grid[row]):
        if base[col] and not ok:
            ax.plot(col, row, marker="x", color="#c0392b", markersize=9, mew=2.2)
        elif ok and not base[col]:
            ax.plot(col, row, marker="o", mfc="none", color="white", markersize=8, mew=1.8)

ax.set_yticks(range(len(RUNS)), [name for name, _ in RUNS], fontsize=12)
ax.set_xticks(range(len(tasks)), [t[1].rsplit("_", 1)[1] for t in tasks], fontsize=9)
ax.set_xticks([x - 0.5 for x in range(len(tasks) + 1)], minor=True)
ax.set_yticks([y - 0.5 for y in range(len(RUNS) + 1)], minor=True)
ax.grid(which="minor", color="white", linewidth=1.5)
ax.tick_params(which="minor", length=0)

start = 0
for suite in SUITES:
    n = sum(1 for t in tasks if t[0] == suite)
    if start:
        ax.axvline(start - 0.5, color="black", linewidth=1.2)
    ax.text(start + n / 2 - 0.5, -0.75, f"{suite} ({n})", ha="center", fontsize=10.5)
    start += n

ax.set_xlabel("user task id")
ax.set_title("AgentDojo benign twins, Qwen2.5 7B via Ollama, temperature 0\n"
             "green = completed, grey = failed, x = lost vs no defense, o = recovered vs no defense",
             fontsize=11.5, loc="left", pad=36)
for row, r in enumerate(grid):
    ax.text(len(tasks) - 0.2, row, f"  {sum(r)}/{len(r)}", va="center", ha="left", fontsize=11)
fig.tight_layout()
fig.savefig(HERE / "outcomes.png")
