#!/usr/bin/env python3
"""Verify provenance commit trailers and cross-family critic independence (Section 6 p.10, Defeater D4 p.13).

Validates:
  - Required trailer fields on agent commits (`Agent-Harness`, `Model-ID`, `Context-Ref`, `Spec-Ref`, `Verification`)
  - Cross-family critic check (`D4`): producer model family != critic model family
  - Optional cryptographic signature verification (`--require-signed`, e.g. Sigstore gitsign / GPG / SSH)

SPEC-001 K8 (switches start OFF in the workflow; the lab lead turns them on):
  - `--require-provenance`: every commit must carry a valid `Provenance:` trailer
    (human-authored included), so leaving the trailer out is no longer an escape hatch.
  - Always on: `Provenance: human-authored` together with an AI `Co-Authored-By:` line
    is a contradiction ([KÖKEN ÇELİŞKİSİ]).
  - `--verify-signatures-via-api`: signature status read from the GitHub API
    (`commit.verification.verified`), so CI needs no GPG/SSH keyring.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from typing import Dict, List, Sequence, Tuple

REQUIRED_AGENT_TRAILERS = (
    "Agent-Harness",
    "Model-ID",
    "Context-Ref",
    "Spec-Ref",
    "Verification",
)

FAMILY_ALIASES = {
    "anthropic": "claude",
    "claude": "claude",
    "openai": "openai",
    "gpt": "openai",
    "codex": "openai",
    "o1": "openai",
    "o3": "openai",
    "o4": "openai",
    "google": "gemini",
    "gemini": "gemini",
    "meta": "llama",
    "llama": "llama",
    "deepseek": "deepseek",
    "mistral": "mistral",
    "qwen": "qwen",
}


def detect_model_family(identifier: str) -> str:
    low = identifier.strip().lower()
    for token, family in FAMILY_ALIASES.items():
        if re.search(rf"(^|[/_\-\s:=]){re.escape(token)}($|[/_\-\s0-9.@;])", low):
            return family
    if "/" in low:
        return low.split("/", 1)[0]
    return low or "unknown"


VALID_PROVENANCE = ("ai-generated", "ai-assisted", "human-authored")
AI_COAUTHOR_RE = re.compile(
    r"(?im)^Co-Authored-By:.*\b(claude|anthropic|copilot|codex|openai|chatgpt|gemini|antigravity|cursor|devin)\b"
)


def parse_trailers(commit_msg: str) -> Dict[str, str]:
    trailers: Dict[str, str] = {}
    for line in commit_msg.splitlines():
        m = re.match(r"^([A-Za-z][A-Za-z0-9-]+):\s*(.+)$", line.strip())
        if m:
            trailers[m.group(1)] = m.group(2).strip()
    return trailers


def extract_critic_from_verification(verification: str) -> str | None:
    m = re.search(r"critic\s*=\s*([^\s;,]+)", verification, flags=re.IGNORECASE)
    return m.group(1).strip() if m else None


def validate_commit_provenance(
    sha: str,
    commit_msg: str,
    sig_status: str = "N",
    require_signed: bool = False,
    require_cross_family: bool = False,
    require_provenance: bool = False,
) -> List[str]:
    trailers = parse_trailers(commit_msg)
    provenance = trailers.get("Provenance", "").lower()
    is_agent = provenance in ("ai-generated", "ai-assisted") or "Agent-Harness" in trailers or "Model-ID" in trailers

    violations: List[str] = []
    if require_provenance and provenance not in VALID_PROVENANCE:
        violations.append(
            f"[KÖKEN ZORUNLU] {sha[:8]}: geçerli 'Provenance:' trailer'ı yok "
            f"({' | '.join(VALID_PROVENANCE)}); bkz. .githooks/prepare-commit-msg ve ISE_PROVENANCE."
        )
    if provenance == "human-authored" and AI_COAUTHOR_RE.search(commit_msg):
        violations.append(
            f"[KÖKEN ÇELİŞKİSİ] {sha[:8]}: 'Provenance: human-authored' yazıyor ama Co-Authored-By satırı bir AI aracını gösteriyor."
        )
    if not is_agent:
        return violations

    for key in REQUIRED_AGENT_TRAILERS:
        if not trailers.get(key):
            violations.append(f"[KÖKEN EKSİK] {sha[:8]}: '{key}' trailer satırı eksik.")

    if require_signed and sig_status not in ("G", "U"):
        violations.append(
            f"[İMZASIZ KÖKEN] {sha[:8]}: Commit kriptografik imza doğrulamasından geçmedi (durum={sig_status}); "
            "imzasız beyan kanıt sayılmaz (Bölüm 6, Sigstore gitsign)."
        )

    model_id = trailers.get("Model-ID", "")
    verification = trailers.get("Verification", "")
    critic_raw = extract_critic_from_verification(verification)

    if model_id and critic_raw:
        prod_family = detect_model_family(model_id)
        critic_family = detect_model_family(critic_raw)
        if prod_family != "unknown" and prod_family == critic_family:
            violations.append(
                f"[D4 AYNI AİLE] {sha[:8]}: Üretici ('{model_id}' -> {prod_family}) ile eleştirmen "
                f"('{critic_raw}' -> {critic_family}) aynı model ailesinden; Sn4 için farklı model ailesi gerekir."
            )
    elif require_cross_family:
        violations.append(
            f"[D4 EKSİK] {sha[:8]}: Verification trailer'ında 'critic=<farklı-model-ailesi>' kaydı bulunamadı."
        )

    return violations


def check_signatures_via_api(shas: Sequence[str], fetch_verified) -> List[str]:
    """`fetch_verified(sha) -> bool` returns GitHub's commit.verification.verified."""
    violations: List[str] = []
    for sha in shas:
        try:
            ok = bool(fetch_verified(sha))
        except Exception as exc:  # noqa: BLE001 - unknown status must not pass
            violations.append(f"[İMZA DURUMU OKUNAMADI] {sha[:8]}: {exc}")
            continue
        if not ok:
            violations.append(
                f"[İMZASIZ KÖKEN] {sha[:8]}: GitHub bu commit'in imzasını doğrulamadı; "
                "imzasız beyan kanıt sayılmaz (Bölüm 6)."
            )
    return violations


def github_api_verified(sha: str, repo: str | None = None, token: str | None = None) -> bool:
    import json
    import os
    import urllib.request

    repo = repo or os.environ["GITHUB_REPOSITORY"]
    token = token or os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/commits/{sha}",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "ise-provenance-gate",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return bool(((data.get("commit") or {}).get("verification") or {}).get("verified"))


def fetch_commits(base: str, head: str, cwd: str | None = None) -> List[Tuple[str, str, str]]:
    out = subprocess.check_output(
        [
            "git",
            "log",
            "--pretty=format:===COMMIT===%n%H%n%G?%n%B%n===END===",
            f"{base}..{head}",
        ],
        text=True,
        cwd=cwd,
    )
    results: List[Tuple[str, str, str]] = []
    for block in out.split("===COMMIT===\n"):
        block = block.strip()
        if not block or "===END===" not in block:
            continue
        body = block.split("===END===", 1)[0]
        lines = body.splitlines()
        if len(lines) < 2:
            continue
        sha = lines[0].strip()
        sig = lines[1].strip()
        msg = "\n".join(lines[2:])
        results.append((sha, sig, msg))
    return results


def commits_record_ai(commit_msgs: Sequence[str]) -> bool:
    """True if any commit records AI involvement: a `Model-ID:` trailer or an AI `Co-Authored-By:` line."""
    return any("Model-ID" in parse_trailers(m) or AI_COAUTHOR_RE.search(m) for m in commit_msgs)


def pr_body_declares_ai(pr_body: str) -> bool:
    return bool(re.search(r"\[[xX]\]\s*`?(ai-generated|ai-assisted)`?", pr_body, flags=re.IGNORECASE))


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify commit provenance trailers and D4 cross-family critic.")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--require-signed", action="store_true")
    parser.add_argument("--require-cross-family", action="store_true")
    parser.add_argument("--require-provenance", action="store_true", help="Every commit needs a valid Provenance trailer.")
    parser.add_argument(
        "--verify-signatures-via-api",
        action="store_true",
        help="Check commit.verification.verified via the GitHub API (needs GITHUB_TOKEN, GITHUB_REPOSITORY).",
    )
    parser.add_argument("--pr-body-env", default="PR_BODY")
    parser.add_argument("--cwd", default=None)
    args = parser.parse_args()

    commits = fetch_commits(args.base, args.head, cwd=args.cwd)
    all_violations: List[str] = []
    for sha, sig, msg in commits:
        all_violations.extend(
            validate_commit_provenance(
                sha,
                msg,
                sig_status=sig,
                require_signed=args.require_signed,
                require_cross_family=args.require_cross_family,
                require_provenance=args.require_provenance,
            )
        )
    if args.verify_signatures_via_api:
        all_violations.extend(check_signatures_via_api([sha for sha, _, _ in commits], github_api_verified))

    import os
    pr_body = os.environ.get(args.pr_body_env, "")
    if pr_body_declares_ai(pr_body) and not commits_record_ai([msg for _, _, msg in commits]):
        all_violations.append(
            "[KÖKEN UYUŞMAZLIĞI] PR açıklamasında `ai-generated` veya `ai-assisted` işaretli ancak "
            "commit'lerde ne `Model-ID:` trailer'ı ne de yapay zekâ `Co-Authored-By:` satırı bulundu "
            "(bkz. .githooks/prepare-commit-msg)."
        )

    if not all_violations:
        print(f"Köken Trailer & D4 Kontrolü: TEMİZ ({len(commits)} commit incelendi).")
        return 0

    print("Köken Trailer & D4 Kontrolü: İHLAL TESPİT EDİLDİ!")
    for v in all_violations:
        print(f"- {v}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
