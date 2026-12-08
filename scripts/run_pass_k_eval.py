#!/usr/bin/env python3
"""Stochastic pass^k evaluation harness (Section 4, p.8-9).

Runs a suite of N tasks k times each, computes:
  - empirical pass@1 (mean single-run success rate)
  - empirical pass@k (fraction of tasks passing at least once in k runs)
  - empirical pass^k (fraction of tasks passing ALL k runs — reliability!)
  - theoretical p^k comparison, output variance (distinct outputs / trial), latency & cost summary

Optionally compares against a `--baseline` JSON report and exits non-zero if
empirical pass^k regresses below baseline (Section 4 rule: never ship a model/AGENTS.md
update that regresses on pass^k).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
from typing import Any, Callable, Dict, List, Sequence, Tuple


def run_task_command(command: str, timeout: int = 30, cwd: str | None = None) -> Tuple[bool, str, float]:
    t0 = time.perf_counter()
    try:
        # Eval task commands are shell lines by design (e.g. `claude -p < prompt.md`) and come
        # from the reviewed suite file; the harness is run manually, never on PR code in CI.
        proc = subprocess.run(  # nosemgrep: ise-subprocess-shell-true
            command,
            shell=True,
            text=True,
            capture_output=True,
            timeout=timeout,
            cwd=cwd,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        output = (proc.stdout + "\n" + proc.stderr).strip()
        return proc.returncode == 0, output, elapsed_ms
    except subprocess.TimeoutExpired:
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return False, "TIMEOUT", elapsed_ms


def evaluate_suite(
    tasks: Sequence[Dict[str, Any]],
    k: int = 5,
    model_id: str = "deterministic-local",
    context_ref: str = "AGENTS.md",
    runner: Callable[[str, int, str | None], Tuple[bool, str, float]] = run_task_command,
    cwd: str | None = None,
) -> Dict[str, Any]:
    if k < 1:
        raise ValueError("k must be >= 1")

    task_reports: List[Dict[str, Any]] = []
    total_trials = 0
    total_passes = 0
    tasks_pass_at_k = 0
    tasks_pass_pow_k = 0
    all_latencies: List[float] = []
    total_cost_usd = 0.0

    for task in tasks:
        tid = str(task["id"])
        cmd = str(task["command"])
        timeout = int(task.get("timeout", 30))
        cost_per_run = float(task.get("estimated_cost_usd", 0.0))

        passes = 0
        output_hashes = set()
        latencies: List[float] = []

        for _ in range(k):
            ok, out, elapsed_ms = runner(cmd, timeout, cwd)
            total_trials += 1
            if ok:
                passes += 1
                total_passes += 1
            output_hashes.add(hashlib.sha256(out.encode("utf-8", errors="replace")).hexdigest()[:12])
            latencies.append(elapsed_ms)
            all_latencies.append(elapsed_ms)
            total_cost_usd += cost_per_run

        pass_at_1 = passes / k
        passed_any = passes >= 1
        passed_all = passes == k
        if passed_any:
            tasks_pass_at_k += 1
        if passed_all:
            tasks_pass_pow_k += 1

        # Output variance index: 0.0 = identical output across all k trials, 1.0 = every trial differed
        variance_index = 0.0 if k == 1 else (len(output_hashes) - 1) / (k - 1)
        task_reports.append(
            {
                "id": tid,
                "name": task.get("name", tid),
                "passes": passes,
                "k": k,
                "pass_at_1": round(pass_at_1, 4),
                "pass_at_k": 1.0 if passed_any else 0.0,
                "pass_pow_k": 1.0 if passed_all else 0.0,
                "distinct_outputs": len(output_hashes),
                "output_variance_index": round(variance_index, 4),
                "mean_latency_ms": round(statistics.mean(latencies), 2),
            }
        )

    n_tasks = len(tasks)
    agg_pass_at_1 = (total_passes / total_trials) if total_trials else 0.0
    agg_pass_at_k = (tasks_pass_at_k / n_tasks) if n_tasks else 0.0
    agg_pass_pow_k = (tasks_pass_pow_k / n_tasks) if n_tasks else 0.0
    mean_variance = statistics.mean(t["output_variance_index"] for t in task_reports) if task_reports else 0.0

    return {
        "model_id": model_id,
        "context_ref": context_ref,
        "k": k,
        "task_count": n_tasks,
        "total_trials": total_trials,
        "pass_at_1": round(agg_pass_at_1, 4),
        "pass_at_k": round(agg_pass_at_k, 4),
        "pass_pow_k": round(agg_pass_pow_k, 4),
        "theoretical_p_pow_k": round(agg_pass_at_1 ** k, 4),
        "mean_output_variance_index": round(mean_variance, 4),
        "mean_latency_ms": round(statistics.mean(all_latencies), 2) if all_latencies else 0.0,
        "estimated_total_cost_usd": round(total_cost_usd, 6),
        "tasks": task_reports,
    }


def check_baseline_regression(current: Dict[str, Any], baseline: Dict[str, Any], tolerance: float = 0.0) -> Tuple[bool, str]:
    cur_pk = float(current["pass_pow_k"])
    base_pk = float(baseline["pass_pow_k"])
    delta = cur_pk - base_pk
    if delta < -tolerance:
        return (
            False,
            f"REGRESYON: pass^{current['k']} düştü ({base_pk:.4f} -> {cur_pk:.4f}, Δ={delta:+.4f}). "
            "Kılavuz Bölüm 4 gereği model/AGENTS.md güncellemesi onaylanmaz.",
        )
    return (
        True,
        f"GEÇTİ: pass^{current['k']} korundu/arttı ({base_pk:.4f} -> {cur_pk:.4f}, Δ={delta:+.4f}).",
    )


def format_markdown(report: Dict[str, Any], verdict: str | None = None) -> str:
    k = report["k"]
    lines = [
        f"## pass^{k} Stokastik Değerlendirme Raporu",
        "",
        f"- **Model / Konfigürasyon:** `{report['model_id']}` · **Bağlam:** `{report['context_ref']}`",
        f"- **Görev × Tekrar:** {report['task_count']} × {k} = {report['total_trials']} çalıştırma",
        f"- **pass@1 (Tek deneme):** %{report['pass_at_1'] * 100:.1f}",
        f"- **pass@{k} (Yetenek):** %{report['pass_at_k'] * 100:.1f}",
        f"- **pass^{k} (Güvenilirlik):** **%{report['pass_pow_k'] * 100:.1f}** (teorik p^{k}: %{report['theoretical_p_pow_k'] * 100:.1f})",
        f"- **Çıktı Varyans İndeksi:** {report['mean_output_variance_index']:.3f} (0 = tam tutarlı)",
        f"- **Ortalama Gecikme / Maliyet:** {report['mean_latency_ms']:.1f} ms · ${report['estimated_total_cost_usd']:.4f}",
    ]
    if verdict:
        lines.append(f"- **Baseline Kararı:** {verdict}")
    lines.extend(
        [
            "",
            "| Görev | Geçti / k | pass@1 | pass^k | Farklı Çıktı | Ort. Süre (ms) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for t in report["tasks"]:
        lines.append(
            f"| `{t['id']}` ({t['name']}) | {t['passes']}/{t['k']} | {t['pass_at_1']:.2f} | "
            f"{t['pass_pow_k']:.2f} | {t['distinct_outputs']} | {t['mean_latency_ms']:.1f} |"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run k-trial pass^k reliability evaluation suite.")
    parser.add_argument("--suite", default="evals/sample_tasks.json")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--model-id", default="local-baseline")
    parser.add_argument("--context-ref", default="AGENTS.md")
    parser.add_argument("--baseline", default=None, help="Path to baseline JSON report for regression gate.")
    parser.add_argument("--tolerance", type=float, default=0.0)
    parser.add_argument("--output-json", default=None)
    parser.add_argument("--cwd", default=None)
    args = parser.parse_args()

    with open(args.suite, "r", encoding="utf-8") as f:
        suite_data = json.load(f)
    tasks = suite_data["tasks"] if isinstance(suite_data, dict) else suite_data

    report = evaluate_suite(
        tasks,
        k=args.k,
        model_id=args.model_id,
        context_ref=args.context_ref,
        cwd=args.cwd,
    )

    ok = True
    verdict = None
    if args.baseline and os.path.exists(args.baseline):
        with open(args.baseline, "r", encoding="utf-8") as f:
            baseline = json.load(f)
        ok, verdict = check_baseline_regression(report, baseline, tolerance=args.tolerance)

    if args.output_json:
        os.makedirs(os.path.dirname(args.output_json) or ".", exist_ok=True)
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    print(format_markdown(report, verdict=verdict))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
