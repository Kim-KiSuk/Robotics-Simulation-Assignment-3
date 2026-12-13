"""Export matched public trials or recompute all reported outcomes from the included CSV."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import median, stdev

NAMES = ("baseline", "vision", "tcp", "final")
TASKS = tuple(f"T{i}" for i in range(1, 11))
STAGES = ("success", "approach", "grasp", "transport", "place", "timeout")
PUBLIC = set(range(100000, 100050))


def trials(name, path):
    import numpy as np
    failures = json.loads((path / "failure_analysis.json").read_text())["episodes"]
    failed = {(e["task"], e["seed"]): e["stage"] for e in failures}
    for task in TASKS:
        for ep in json.loads((path / task / "episodes.json").read_text()):
            seed = ep["seed"]
            stage = "success" if ep["success"] else failed[task, seed]
            distance = ""
            if task == "T3":
                with np.load(path / task / f"episode_seed{seed}.npz") as f:
                    closed = f["actions"][:, 15] <= 0.5
                    start = np.flatnonzero(closed[:-2] & closed[1:-1] & closed[2:])
                    if start.size:
                        trace = json.loads(f["trace"][start[0]])
                        delta = np.subtract(trace["tcp_left"], trace["ketchup"])
                        distance = round(float(np.linalg.norm(delta[:2])) * 100, 6)
            yield (name, task, seed, stage, distance)


def summarize(rows):
    summary, data = {}, {}
    for name in NAMES:
        sub = [r for r in rows if r["condition"] == name]
        table = {(r["task"], int(r["seed"])): r["outcome"] for r in sub}
        if len(sub) != 500 or set(table) != {(t, s) for t in TASKS for s in PUBLIC}:
            raise ValueError(f"{name}: expected exactly 50 public seeds for each task")
        if not set(table.values()) <= set(STAGES):
            raise ValueError("Unknown outcome")
        data[name] = table
        task_counts = {t: sum(table[t, s] == "success" for s in PUBLIC) for t in TASKS}
        counts = Counter(table.values())
        t3 = [r for r in sub if r["task"] == "T3" and r["t3_xy_cm"]]
        summary[name] = {
            "mean_percent": counts["success"] / 5,
            "task_sample_sd_pp": round(stdev(x * 2 for x in task_counts.values()), 1),
            "successes_by_task": task_counts,
            "counts": {stage: counts[stage] for stage in STAGES},
            "t3_measured": len(t3),
            "t3_median_cm": {g: round(median(float(r["t3_xy_cm"]) for r in t3
                                         if g == "all" or r["outcome"] == g), 2)
                              for g in ("all", "success", "grasp")
                              if any(g == "all" or r["outcome"] == g for r in t3)}
        }
    comparisons = {}
    for first, second in (("baseline","vision"),("baseline","tcp"),("vision","final"),
                          ("tcp","final"),("baseline","final")):
        a, b = data[first], data[second]
        win = sum(a[k] != "success" and b[k] == "success" for k in a)
        loss = sum(a[k] == "success" and b[k] != "success" for k in a)
        comparisons[first + "_to_" + second] = dict(delta_pp=(win-loss)/5,
            gained=win, lost=loss, former_grasp_failures=dict(Counter(b[k] for k in a if a[k]=="grasp")))
    comparisons["interaction_pp"] = round(comparisons["vision_to_final"]["delta_pp"]
                                            - comparisons["baseline_to_tcp"]["delta_pp"], 1)
    return {"conditions": summary, "comparisons": comparisons}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--from-eval", type=Path, nargs=4, metavar=("BASE", "VISION", "TCP", "FINAL"))
    p.add_argument("--output", type=Path, default=Path("results"))
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    dest = args.output / "episodes.csv"
    if args.from_eval:
        with dest.open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["condition","task","seed","outcome","t3_xy_cm"])
            for name, path in zip(NAMES, args.from_eval):
                writer.writerows(trials(name, path))
    with dest.open() as f:
        result = summarize(list(csv.DictReader(f)))
    text = json.dumps(result, indent=2) + "\n"
    if args.from_eval:
        (args.output / "summary.json").write_text(text)
    print(text, end="")
