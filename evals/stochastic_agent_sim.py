#!/usr/bin/env python3
"""Stochastic agent simulator for the pass^k teaching demo (Section 4, Lab 4).

A real coding agent does not behave the same way on every run. This simulator
stands in for one: each call "solves" a task with a given success probability
and prints a slightly different pseudo patch every time, so that
`scripts/run_pass_k_eval.py` sees both non-deterministic outcomes and output
variance without any API key or network access.

Usage:
    python3 evals/stochastic_agent_sim.py --p 0.85 [--task T07]
Exit code 0 = success, 1 = failure.

This is a teaching stand-in, not a model of any particular LLM. Replace the
commands in `evals/stochastic_tasks.json` with real agent invocations
(`claude -p ...`, `codex exec ...`) to measure an actual agent.
"""
from __future__ import annotations

import argparse
import random
import sys
from typing import Tuple

_FAILURE_MODES = (
    "assertion mismatch on boundary input",
    "hallucinated helper function",
    "edited the wrong file",
    "timeout while exploring the repository",
    "test weakened instead of fixing code",
)


def simulate(p: float, rng: random.Random, task: str = "task") -> Tuple[bool, str]:
    """Return (success, output). Output differs between trials to expose variance."""
    if not 0.0 <= p <= 1.0:
        raise ValueError("p must be within [0, 1]")
    token = rng.getrandbits(32)
    if rng.random() < p:
        return True, f"[{task}] PASS patch#{token:08x}"
    return False, f"[{task}] FAIL patch#{token:08x}: {rng.choice(_FAILURE_MODES)}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulate one stochastic agent attempt.")
    parser.add_argument("--p", type=float, required=True, help="Success probability in [0, 1].")
    parser.add_argument("--task", default="task")
    parser.add_argument("--seed", type=int, default=None, help="Only for debugging; a fixed seed removes the stochasticity.")
    args = parser.parse_args()

    rng = random.Random(args.seed) if args.seed is not None else random.SystemRandom()
    ok, out = simulate(args.p, rng, args.task)
    print(out)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
