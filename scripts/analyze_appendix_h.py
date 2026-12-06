#!/usr/bin/env python3
"""Appendix H 3-arm Cross-Family Critic empirical experiment analyzer (p.28-29).

Compares three study arms on PRs with known seeded defects (mutations + test-spec contradictions):
  1. `no_critic`     — deterministic CI gates only
  2. `same_family`   — deterministic CI + same-family critic (isolates 2nd-pass effect)
  3. `cross_family`  — deterministic CI + different-model-family critic (isolates model diversity)

Computes per-arm detection rate, Wilson 95% confidence intervals, false positive rate (FPR),
Cohen's h effect size, two-proportion z-test p-value (cross vs same, cross vs none),
mean latency & cost per PR, and a priori sample size estimation (`--plan-sample-size`).
Pure Python 3 standard library (zero external dependencies).
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from typing import Any, Dict, List, Sequence, Tuple

ARMS = ("no_critic", "same_family", "cross_family")


def wilson_ci(successes: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    if n <= 0:
        return (0.0, 0.0)
    p = successes / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) / n) + (z * z) / (4.0 * n * n))) / denom
    return (max(0.0, round(center - half, 4)), min(1.0, round(center + half, 4)))


def cohens_h(p1: float, p2: float) -> float:
    p1c = min(1.0, max(0.0, p1))
    p2c = min(1.0, max(0.0, p2))
    return round(2.0 * math.asin(math.sqrt(p1c)) - 2.0 * math.asin(math.sqrt(p2c)), 4)


def two_proportion_z_test(x1: int, n1: int, x2: int, n2: int) -> Tuple[float, float]:
    """Two-sided z-test for difference in proportions; returns (z_stat, p_value)."""
    if n1 <= 0 or n2 <= 0:
        return (0.0, 1.0)
    p1 = x1 / n1
    p2 = x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se = math.sqrt(max(1e-12, pooled * (1.0 - pooled) * (1.0 / n1 + 1.0 / n2)))
    z = (p1 - p2) / se
    p_val = math.erfc(abs(z) / math.sqrt(2.0))
    return (round(z, 4), round(p_val, 6))


def plan_sample_size(p_control: float, p_treatment: float, alpha: float = 0.05, power: float = 0.80) -> int:
    """Normal approximation per-arm sample size for two-sided comparison of proportions."""
    # Standard z quantiles for common alpha/power values
    z_alpha = 1.959964 if abs(alpha - 0.05) < 1e-6 else (2.575829 if abs(alpha - 0.01) < 1e-6 else 1.644854)
    z_beta = 0.841621 if abs(power - 0.80) < 1e-6 else (1.281552 if abs(power - 0.90) < 1e-6 else 0.841621)
    diff = abs(p_treatment - p_control)
    if diff < 1e-6:
        raise ValueError("p_treatment and p_control must differ")
    p_bar = 0.5 * (p_control + p_treatment)
    num = (
        z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
        + z_beta * math.sqrt(p_control * (1.0 - p_control) + p_treatment * (1.0 - p_treatment))
    ) ** 2
    return int(math.ceil(num / (diff * diff)))


def analyze_trials(
    trials: Sequence[Dict[str, Any]],
    min_gain: float = 0.10,
    max_fpr: float = 0.15,
    alpha: float = 0.05,
) -> Dict[str, Any]:
    by_arm: Dict[str, List[Dict[str, Any]]] = {arm: [] for arm in ARMS}
    for row in trials:
        arm = str(row.get("arm", ""))
        if arm in by_arm:
            by_arm[arm].append(row)

    arm_stats: Dict[str, Dict[str, Any]] = {}
    for arm in ARMS:
        rows = by_arm[arm]
        defect_rows = [r for r in rows if bool(r.get("has_seeded_defect"))]
        clean_rows = [r for r in rows if not bool(r.get("has_seeded_defect"))]
        tp = sum(1 for r in defect_rows if bool(r.get("detected")))
        fp = sum(1 for r in clean_rows if bool(r.get("false_positive", r.get("detected"))))

        n_def = len(defect_rows)
        n_clean = len(clean_rows)
        det_rate = (tp / n_def) if n_def else 0.0
        fpr = (fp / n_clean) if n_clean else 0.0
        det_ci = wilson_ci(tp, n_def)
        fpr_ci = wilson_ci(fp, n_clean)

        latencies = [float(r.get("latency_sec", 0.0)) for r in rows]
        costs = [float(r.get("cost_usd", 0.0)) for r in rows]

        arm_stats[arm] = {
            "total_prs": len(rows),
            "seeded_defect_prs": n_def,
            "clean_prs": n_clean,
            "true_positives": tp,
            "false_positives": fp,
            "detection_rate": round(det_rate, 4),
            "detection_ci95": list(det_ci),
            "false_positive_rate": round(fpr, 4),
            "fpr_ci95": list(fpr_ci),
            "mean_latency_sec": round(statistics.mean(latencies), 2) if latencies else 0.0,
            "mean_cost_usd": round(statistics.mean(costs), 4) if costs else 0.0,
        }

    cf = arm_stats["cross_family"]
    sf = arm_stats["same_family"]
    nc = arm_stats["no_critic"]

    z_vs_same, p_vs_same = two_proportion_z_test(
        cf["true_positives"], cf["seeded_defect_prs"], sf["true_positives"], sf["seeded_defect_prs"]
    )
    z_vs_none, p_vs_none = two_proportion_z_test(
        cf["true_positives"], cf["seeded_defect_prs"], nc["true_positives"], nc["seeded_defect_prs"]
    )

    gain_vs_same = round(cf["detection_rate"] - sf["detection_rate"], 4)
    gain_vs_none = round(cf["detection_rate"] - nc["detection_rate"], 4)
    h_vs_same = cohens_h(cf["detection_rate"], sf["detection_rate"])
    h_vs_none = cohens_h(cf["detection_rate"], nc["detection_rate"])

    adopt = (
        gain_vs_same >= min_gain
        and gain_vs_none >= min_gain
        and p_vs_same < alpha
        and p_vs_none < alpha
        and cf["false_positive_rate"] <= max_fpr
    )

    return {
        "arms": arm_stats,
        "comparisons": {
            "cross_vs_same": {
                "detection_gain": gain_vs_same,
                "cohens_h": h_vs_same,
                "z_stat": z_vs_same,
                "p_value": p_vs_same,
            },
            "cross_vs_none": {
                "detection_gain": gain_vs_none,
                "cohens_h": h_vs_none,
                "z_stat": z_vs_none,
                "p_value": p_vs_none,
            },
        },
        "criteria": {"min_gain": min_gain, "max_fpr": max_fpr, "alpha": alpha},
        "recommendation": "ADOPT_CROSS_FAMILY_CRITIC" if adopt else "DO_NOT_ADOPT_YET",
    }


def render_markdown(res: Dict[str, Any]) -> str:
    lines = [
        "## Ek H — 3 Kollu Çapraz Doğrulama Ampirik Analiz Raporu",
        "",
        "| Kol | Hata Yakalama (95% Wilson CI) | Yanlış Alarm / FPR (95% CI) | Ort. Gecikme (sn) | Ort. Maliyet ($) |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    labels = {
        "no_critic": "1. Eleştirmensiz (Yalnızca CI)",
        "same_family": "2. Aynı Aile Eleştirmen",
        "cross_family": "3. Farklı Aile Eleştirmen",
    }
    for arm in ARMS:
        s = res["arms"][arm]
        lines.append(
            f"| {labels[arm]} | {s['true_positives']}/{s['seeded_defect_prs']} (**%{s['detection_rate']*100:.1f}**, "
            f"[{s['detection_ci95'][0]*100:.1f}%, {s['detection_ci95'][1]*100:.1f}%]) | "
            f"{s['false_positives']}/{s['clean_prs']} (%{s['false_positive_rate']*100:.1f}) | "
            f"{s['mean_latency_sec']:.1f} | ${s['mean_cost_usd']:.4f} |"
        )
    c_same = res["comparisons"]["cross_vs_same"]
    c_none = res["comparisons"]["cross_vs_none"]
    lines.extend(
        [
            "",
            "### İstatistiksel Kıyaslama",
            f"- **Farklı Aile vs. Aynı Aile:** Δ = {c_same['detection_gain']*100:+.1f} puan · Cohen's h = {c_same['cohens_h']:.3f} · z = {c_same['z_stat']:.2f} · p = {c_same['p_value']:.4f}",
            f"- **Farklı Aile vs. Eleştirmensiz:** Δ = {c_none['detection_gain']*100:+.1f} puan · Cohen's h = {c_none['cohens_h']:.3f} · z = {c_none['z_stat']:.2f} · p = {c_none['p_value']:.4f}",
            f"- **Ön-Kayıtlı Karar:** `{res['recommendation']}` "
            f"(eşikler: Δ ≥ %{res['criteria']['min_gain']*100:.0f}, p < {res['criteria']['alpha']}, FPR ≤ %{res['criteria']['max_fpr']*100:.0f})",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze Appendix H 3-arm empirical cross-family critic data.")
    parser.add_argument("--results", default=None, help="Path to 3-arm results JSON.")
    parser.add_argument("--plan-sample-size", action="store_true", help="Compute required per-arm sample size.")
    parser.add_argument("--p-control", type=float, default=0.50)
    parser.add_argument("--p-treatment", type=float, default=0.70)
    parser.add_argument("--min-gain", type=float, default=0.10)
    parser.add_argument("--max-fpr", type=float, default=0.15)
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if args.plan_sample_size:
        n = plan_sample_size(args.p_control, args.p_treatment, alpha=args.alpha, power=0.80)
        print(
            f"A priori örneklem büyüklüğü (α={args.alpha}, güç=0.80, "
            f"p_kontrol={args.p_control:.2f} -> p_farkli_aile={args.p_treatment:.2f}): "
            f"kol başına en az N = {n} hatalı PR (3 kol toplam = {3 * n})."
        )
        return 0

    if not args.results:
        parser.error("--results veya --plan-sample-size belirtilmelidir.")

    with open(args.results, "r", encoding="utf-8") as f:
        data = json.load(f)
    trials = data["trials"] if isinstance(data, dict) else data
    res = analyze_trials(trials, min_gain=args.min_gain, max_fpr=args.max_fpr, alpha=args.alpha)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
