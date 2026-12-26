"""python -m wetwall : writes reports/, assets/days.png and web/data.json"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

from .model import RULES, average, best, floor

ROOT = Path(__file__).resolve().parents[2]
NAMES = {"clock": "Wait 24 hours after every coat", "ready": "Check the wall, go where it is dry", "fast": "The same, robot twice as fast", "dryer": "The same, one dehumidifier, damp rooms first"}
SIZES, GAME = [4, 6, 8, 10, 12, 16, 20], [21, 2, 23]


def main() -> None:
    c = yaml.safe_load((ROOT / "config.yml").read_text())
    seeds = range(1, c["runs"] + 1)
    table = {r: average(c, r, seeds) for r in RULES}
    size = {n: {r: round(average({**c, "rooms": n}, r, seeds)["days"], 1) for r in RULES} for n in SIZES}
    for r in RULES:
        print(f"{NAMES[r]:46}", {k: round(v, 1) for k, v in table[r].items()})
    for n in SIZES:
        print(n, "rooms", size[n])
    game = [{"seed": s, "rooms": floor(c, s), "best": best(c, floor(c, s))} for s in GAME]
    (ROOT / "reports/results.json").write_text(json.dumps({"table": table, "size": size}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps({"config": c, "table": table, "size": size, "game": game}))
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    for r, col in zip(RULES, ["#9aa0a6", "#4a5560", "#e2622b", "#1f86a8"]):
        y = [size[n][r] for n in SIZES]
        ax.plot(SIZES, y, color=col, lw=2.4, marker="o", ms=6, label=NAMES[r])
    ax.set(xlabel="Rooms on the floor", ylabel="Days until the last room is primed", ylim=(0, None), xticks=SIZES)
    ax.set_title("On a small job the wall is the slow part. On a big one, the robot is", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e5e5e5")
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(ROOT / "assets/days.png", dpi=130)


if __name__ == "__main__":
    main()
