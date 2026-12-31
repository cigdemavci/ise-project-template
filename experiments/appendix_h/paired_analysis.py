#!/usr/bin/env python3
"""Appendix H protocol v2: paired, crossed (producer x critic) analysis.

Primary estimand: the family-match effect on defective PRs,
    delta = mean over producer families of mean_PR(cross detection - same detection).
Weighting the producer families equally cancels a general capability
difference between the critics. The standard error is clustered by task.

Subcommands: analyze, pilot, plan, simulate. Python standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import defaultdict
from statistics import NormalDist, mean
from typing import Any, Dict, List, Sequence, Tuple

Unit = Tuple[str, str, float]  # (task_id, producer family, cross - same)
FIELDS = ("pr_id", "task_id", "producer", "critic", "rep", "label", "detected", "blocked")
MIN_TASKS = 30  # below this the normal approximation is not used for a decision


def estimate(units: Sequence[Unit], alpha: float = 0.05) -> Dict[str, Any]:
    """Equal-weight family-match effect with a task-clustered confidence interval."""
    by_producer: Dict[str, List[float]] = defaultdict(list)
    for _, producer, diff in units:
        by_producer[producer].append(diff)
    if len(by_producer) != 2:
        raise ValueError("exactly two producer families with defective PRs are required")
    means = {p: mean(v) for p, v in by_producer.items()}
    delta = mean(means.values())
    clusters: Dict[str, float] = defaultdict(float)
    for task, producer, diff in units:
        clusters[task] += (diff - means[producer]) / (2 * len(by_producer[producer]))
    n_tasks = len(clusters)
    if n_tasks < 2:
        raise ValueError("at least two tasks are required")
    se = math.sqrt(n_tasks / (n_tasks - 1) * sum(c * c for c in clusters.values()))
    normal = NormalDist()
    z_crit = normal.inv_cdf(1 - alpha / 2)
    if se > 0:
        p_value = 2 * (1 - normal.cdf(abs(delta) / se))
    else:
        p_value = 1.0  # no variation: inference is not possible
    return {
        "delta": delta,
        "se": se,
        "ci": [delta - z_crit * se, delta + z_crit * se],
        "p_value": p_value,
        "delta_by_producer": means,
        "n_prs": len(units),
        "n_tasks": n_tasks,
        "inference_ok": se > 0 and n_tasks >= MIN_TASKS,
    }


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value from the two discordant counts."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2**n
    return min(1.0, 2 * tail)


def load_cells(rows: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Validate trial rows and group them by PR; reject incomplete designs."""
    prs: Dict[str, Dict[str, Any]] = {}
    seen = set()
    for i, row in enumerate(rows):
        missing = [f for f in FIELDS if f not in row]
        if missing:
            raise ValueError(f"row {i}: missing fields {missing}")
        if row["label"] not in ("defective", "clean"):
            raise ValueError(f"row {i}: label must be 'defective' or 'clean'")
        if not isinstance(row["detected"], bool) or not isinstance(row["blocked"], bool):
            raise ValueError(f"row {i}: detected and blocked must be true or false")
        key = (row["pr_id"], row["critic"], row["rep"])
        if key in seen:
            raise ValueError(f"row {i}: duplicate trial {key}")
        seen.add(key)
        identity = (row["task_id"], row["producer"], row["label"])
        pr = prs.setdefault(row["pr_id"], {"identity": identity, "critics": defaultdict(list)})
        if pr["identity"] != identity:
            raise ValueError(f"row {i}: task, producer or label changes within {row['pr_id']}")
        pr["critics"][row["critic"]].append(row)
    families = {pr["identity"][1] for pr in prs.values()}
    if len(families) != 2:
        raise ValueError(f"exactly two producer families are required, found {sorted(families)}")
    reps = {len(v) for pr in prs.values() for v in pr["critics"].values()}
    for pr_id, pr in prs.items():
        if set(pr["critics"]) != families:
            raise ValueError(f"{pr_id}: every PR needs trials from both critic families")
    if len(reps) != 1:
        raise ValueError("every PR x critic cell needs the same number of repetitions")
    return prs


def analyze(rows: Sequence[Dict[str, Any]], alpha: float = 0.05) -> Dict[str, Any]:
    prs = load_cells(rows)
    units: List[Unit] = []
    block_units: List[Unit] = []
    false_blocks: Dict[str, List[float]] = {"same": [], "cross": []}
    detections: Dict[str, List[float]] = {"same": [], "cross": []}
    for pr in prs.values():
        task, producer, label = pr["identity"]
        field = "detected" if label == "defective" else "blocked"
        rate = {
            ("same" if critic == producer else "cross"): mean(float(r[field]) for r in trials)
            for critic, trials in pr["critics"].items()
        }
        target = detections if label == "defective" else false_blocks
        for arm in ("same", "cross"):
            target[arm].append(rate[arm])
        (units if label == "defective" else block_units).append(
            (task, producer, rate["cross"] - rate["same"])
        )
    result: Dict[str, Any] = {
        "primary_match_effect": estimate(units, alpha),
        "detection_rate": {a: mean(v) for a, v in detections.items()},
        "false_block_rate": {a: mean(v) if v else None for a, v in false_blocks.items()},
        "n_clean_prs": len(block_units),
    }
    if len({p for _, p, _ in block_units}) == 2 and len({t for t, _, _ in block_units}) > 1:
        result["false_block_difference"] = estimate(block_units, alpha)
    return result


def pilot_summary(rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Planning inputs only: never reveals the sign or size of the effect."""
    squares: List[float] = []
    clean_blocks: List[float] = []
    for pr in load_cells(rows).values():
        _, producer, label = pr["identity"]
        if label == "defective":
            rate = {c: mean(float(r["detected"]) for r in t) for c, t in pr["critics"].items()}
            other = next(c for c in rate if c != producer)
            squares.append((rate[other] - rate[producer]) ** 2)
        else:
            clean_blocks += [float(r["blocked"]) for t in pr["critics"].values() for r in t]
    return {
        "n_defective_prs": len(squares),
        "n_clean_prs": sum(p["identity"][2] == "clean" for p in load_cells(rows).values()),
        "discordance": mean(squares) if squares else None,
        "pooled_false_block_rate": mean(clean_blocks) if clean_blocks else None,
    }


def plan_prs(delta: float, discordance: float, design_effect: float = 1.0,
             alpha: float = 0.05, power: float = 0.80) -> int:
    """Total defective PRs (both producers) needed to reject delta = 0.

    `discordance` is the mean squared cross - same difference per PR; with one
    repetition this is the share of PRs on which the two critics disagree.
    """
    if not 0 < delta < 1 or not delta <= discordance <= 1 or design_effect < 1:
        raise ValueError("need 0 < delta <= discordance <= 1 and design_effect >= 1")
    normal = NormalDist()
    z = normal.inv_cdf(1 - alpha / 2) + normal.inv_cdf(power)
    return math.ceil(z * z * (discordance - delta * delta) / (delta * delta) * design_effect)


def _simulate_once(rng: random.Random, n_tasks: int, capability: float, match: float,
                   reps: int, crossed: bool) -> List[Tuple[str, str, List[bool], List[bool]]]:
    """One study: per task one defective PR per producer; critic B is stronger by `capability`."""
    out = []
    for t in range(n_tasks):
        task_effect = rng.gauss(0, 0.15)
        for producer in ("A", "B") if crossed else ("A", "A"):
            base = 0.5 + task_effect + rng.gauss(0, 0.15)
            hits = {}
            for critic in ("A", "B"):
                p = base + capability * (0.5 if critic == "B" else -0.5)
                p += match * (0.5 if critic != producer else -0.5)
                hits[critic] = [rng.random() < p for _ in range(reps)]
            same = hits[producer]
            cross = hits["B" if producer == "A" else "A"]
            out.append((f"T{t}", producer, same, cross))
    return out


def simulate(n_sims: int, n_tasks: int, capability: float, match: float, reps: int,
             seed: int) -> Dict[str, float]:
    """Share of studies that report 'cross-family is better' (p < .05, gain > 0)."""
    from scripts.analyze_appendix_h import two_proportion_z_test

    rng = random.Random(seed)
    v1 = v1_mcnemar = v2 = v2_two_sided = v2_and_margin = 0
    for _ in range(n_sims):
        single = _simulate_once(rng, n_tasks, capability, match, 1, crossed=False)
        x_cross = sum(c[0] for *_, c in single)
        x_same = sum(s[0] for _, _, s, _ in single)
        _, p = two_proportion_z_test(x_cross, len(single), x_same, len(single))
        v1 += p < 0.05 and x_cross > x_same
        b = sum(c[0] and not s[0] for _, _, s, c in single)
        d = sum(s[0] and not c[0] for _, _, s, c in single)
        v1_mcnemar += mcnemar_exact(b, d) < 0.05 and b > d
        crossed = _simulate_once(rng, n_tasks, capability, match, reps, crossed=True)
        est = estimate([(t, p_, mean(c) - mean(s)) for t, p_, s, c in crossed])
        significant = est["p_value"] < 0.05
        v2_two_sided += significant
        v2 += significant and est["delta"] > 0
        v2_and_margin += significant and est["delta"] >= 0.10
    return {
        "v1_single_producer_z": v1 / n_sims,
        "v1_single_producer_mcnemar": v1_mcnemar / n_sims,
        "v2_crossed": v2 / n_sims,
        "v2_two_sided_rejection": v2_two_sided / n_sims,
        "v2_crossed_and_gain_ge_10pt": v2_and_margin / n_sims,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze")
    a.add_argument("--results", required=True)
    a.add_argument("--alpha", type=float, default=0.05)
    q = sub.add_parser("pilot")
    q.add_argument("--results", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--delta", type=float, required=True)
    p.add_argument("--discordance", type=float, required=True)
    p.add_argument("--design-effect", type=float, default=1.0)
    p.add_argument("--power", type=float, default=0.80)
    s = sub.add_parser("simulate")
    s.add_argument("--n-sims", type=int, default=2000)
    s.add_argument("--n-tasks", type=int, default=150)
    s.add_argument("--capability", type=float, default=0.0)
    s.add_argument("--match", type=float, default=0.0)
    s.add_argument("--reps", type=int, default=3)
    s.add_argument("--seed", type=int, default=20261231)
    args = parser.parse_args()
    if args.cmd in ("analyze", "pilot"):
        with open(args.results, encoding="utf-8") as f:
            data = json.load(f)
        trials = data["trials"]
        out: Any = analyze(trials, args.alpha) if args.cmd == "analyze" else pilot_summary(trials)
        out["synthetic"] = bool(data.get("synthetic_template_data", False))
    elif args.cmd == "plan":
        out = {"defective_prs_total": plan_prs(args.delta, args.discordance,
                                               args.design_effect, power=args.power)}
    else:
        out = simulate(args.n_sims, args.n_tasks, args.capability, args.match, args.reps, args.seed)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
