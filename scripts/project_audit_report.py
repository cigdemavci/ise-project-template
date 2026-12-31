#!/usr/bin/env python3
"""Monthly project audit report (SPEC-006).

Collects evidence from the repository, git history and the GitHub API into one
report with a fixed structure, so months can be compared:

  setup binding (check_setup) · merged PRs with risk level, gate results and
  approvals · provenance/process metrics (collect_sdlc_metrics) · drift
  (check_cumulative_drift) · audit execution (Denetim Kaydı, SPEC-005) ·
  classifier sample (docs/metrics/classifier-audit.csv) · rule-based findings.

Findings come only from the deterministic rules in `derive_findings` (SPEC-006 R1).
A source that cannot be read is reported as such and produces no findings (R5).
"""
from __future__ import annotations

import argparse
import calendar
import csv
import datetime as dt
import json
import os
import subprocess
import sys
from typing import Any, Callable, Dict, List, Optional, Tuple

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

GATE_CHECKS = (
    "Deterministik CI, Risk Sınıflandırma ve Test Kilidi",
    "Risk Düzeyine Göre Onay Kapısı",
    "Statik Analiz (ruff + semgrep)",
)
SEVERITY_ORDER = ("kritik", "yüksek", "orta", "düşük")
STALE_PR_DAYS = 14
DRIFT_OVERDUE_DAYS = 14
MISSING_SPEC_LIMIT = 0.25
TRUTHY = {"true", "1", "yes", "evet", "x"}

RECOMMENDATIONS = {
    "SETUP_ERROR": "Ruleset / dal korumasını `docs/adoption-guide.md` Bölüm 1'e göre tamamlayın; kapılar o zamana kadar bağlayıcı değildir.",
    "SETUP_WARNING": "Uyarıyı giderin veya gerekçesini Kurulum issue'suna yazın.",
    "MERGED_WITH_RED_GATE": "PR'ın neden kırmızı kapıyla birleştiğini (bypass, zorunlu olmayan kontrol) inceleyip kayda geçirin; gerekiyorsa kontrolü Ruleset'te zorunlu yapın.",
    "MERGED_WITHOUT_GATE": "Kapı iş akışının bu PR'da neden çalışmadığını inceleyin (hedef dal, tetikleyici, devre dışı iş akışı).",
    "LOCKED_TEST_TOUCHED": "Kilitli test değişikliğinin CODEOWNERS onayıyla ve gerekçeli yapıldığını doğrulayın.",
    "MISSING_SPEC_REF": "Commit'lerde `Spec-Ref` trailer'ını zorunlu kılmayı (ISE_REQUIRE_PROVENANCE) veya hook kullanımını değerlendirin.",
    "UNTAGGED_PROVENANCE": "`.githooks/prepare-commit-msg` kancasını etkinleştirin; geçiş süresi bittiyse ISE_REQUIRE_PROVENANCE'ı açın.",
    "DRIFT_FLAGGED": "Eşiği aşan modüller için mimari inceleme yapın ve sonucu sürüklenme issue'suna yazın.",
    "DRIFT_REVIEW_OVERDUE": "Sürüklenme issue'sundaki mimari incelemeyi tamamlayıp sonucu yazın ve issue'yu kapatın.",
    "AUDIT_RUN_MISSING": "Zamanlanmış iş akışının etkin olduğunu ve koşularının başarılı bittiğini Actions sayfasından kontrol edin.",
    "AUDIT_RUN_FAILED": "Başarısız denetim koşusunun log'unu inceleyip nedenini giderin.",
    "FN_FOUND": "Yanlış-negatif üreten yol/kalıp için `classify_risk.py` kuralını güncelleyin (ayrı PR).",
    "FN_REVIEW_PENDING": "Aylık örneklemdeki PR'ları yeniden sınıflandırıp `docs/metrics/classifier-audit.csv` dosyasına işleyin.",
    "STALE_PR": "PR'ı tamamlayın, birleştirin veya gerekçesiyle kapatın.",
}


# ---------------------------------------------------------------- period helpers
def previous_month(today: dt.date) -> Tuple[str, str, str]:
    first_this = today.replace(day=1)
    last_prev = first_this - dt.timedelta(days=1)
    first_prev = last_prev.replace(day=1)
    return first_prev.isoformat(), last_prev.isoformat(), first_prev.strftime("%Y-%m")


def _days(since: str, until: str):
    d, end = dt.date.fromisoformat(since), dt.date.fromisoformat(until)
    while d <= end:
        yield d
        d += dt.timedelta(days=1)


def expected_runs(since: str, until: str) -> Dict[str, int]:
    mondays = sum(1 for d in _days(since, until) if d.weekday() == calendar.MONDAY)
    firsts = sum(1 for d in _days(since, until) if d.day == 1)
    return {"drift": mondays, "setup": mondays, "fn-sample": firsts}


def _bounds(since: str, until: str) -> Tuple[int, int]:
    start = dt.datetime.fromisoformat(since).replace(tzinfo=dt.timezone.utc)
    end = dt.datetime.fromisoformat(until).replace(tzinfo=dt.timezone.utc) + dt.timedelta(days=1)
    return int(start.timestamp()), int(end.timestamp())


def commits_in_period(commits: List[Dict[str, Any]], since: str, until: str) -> List[Dict[str, Any]]:
    lo, hi = _bounds(since, until)
    return [c for c in commits if lo <= int(c["timestamp"]) < hi]


def _in_period(date_str: str, since: str, until: str) -> bool:
    return since <= (date_str or "")[:10] <= until


# ---------------------------------------------------------------- findings (R1, R2)
def _finding(code: str, severity: str, title: str, detail: str, evidence: str = "") -> Dict[str, str]:
    return {"code": code, "severity": severity, "title": title, "detail": detail, "evidence": evidence,
            "recommendation": RECOMMENDATIONS[code]}


def derive_findings(data: Dict[str, Any]) -> List[Dict[str, str]]:
    period = data["period"]
    out: List[Dict[str, str]] = []

    setup = data.get("setup")
    if setup is not None:
        for f in setup.get("findings", []):
            if f.get("level") == "error":
                out.append(_finding("SETUP_ERROR", "kritik", "Kapılar bağlayıcı değil", f"{f.get('code')}: {f.get('message', '')}"))
            elif f.get("level") == "warning":
                out.append(_finding("SETUP_WARNING", "orta", "Kurulum uyarısı", f"{f.get('code')}: {f.get('message', '')}"))

    prs = data.get("prs")
    if prs is not None:
        for pr in prs.get("merged", []):
            checks = pr.get("checks") or {}
            red = [name for name in GATE_CHECKS if checks.get(name) == "failure"]
            if red:
                out.append(_finding("MERGED_WITH_RED_GATE", "yüksek", "Kırmızı kapıyla birleşen PR",
                                    f"#{pr['number']}: {', '.join(red)}", pr.get("url", "")))
        no_gate = [pr for pr in prs.get("merged", []) if not any((pr.get("checks") or {}).get(n) for n in GATE_CHECKS)]
        if no_gate:
            out.append(_finding("MERGED_WITHOUT_GATE", "orta", "Kapı sonucu olmadan birleşen PR",
                                ", ".join(f"#{pr['number']}" for pr in no_gate) + ": kapı kontrolü sonucu bulunamadı",
                                " ".join(pr.get("url", "") for pr in no_gate)))
        stale = prs.get("open_stale", [])
        if stale:
            out.append(_finding("STALE_PR", "düşük", f"{STALE_PR_DAYS} günden eski açık PR",
                                ", ".join(f"#{pr['number']} ({pr['age_days']} gün)" for pr in stale),
                                " ".join(pr.get("url", "") for pr in stale)))

    metrics = data.get("metrics")
    if metrics is not None:
        overall = metrics.get("overall", {})
        locked = metrics.get("locked_commits")
        n_locked = len(locked) if locked is not None else overall.get("locked_test_touches", 0)
        if n_locked > 0:
            out.append(_finding("LOCKED_TEST_TOUCHED", "yüksek", "Kilitli test dizinine dokunuldu",
                                f"{n_locked} commit kilitli test dizinini değiştirdi",
                                ", ".join(f"`{sha}`" for sha in metrics.get("locked_commits", []))))
        if overall.get("commit_count", 0) and overall.get("missing_spec_rate", 0) > MISSING_SPEC_LIMIT:
            out.append(_finding("MISSING_SPEC_REF", "orta", "Spec-Ref eksik commit'ler",
                                f"commit'lerin %{overall['missing_spec_rate'] * 100:.0f}'inde Spec-Ref yok "
                                f"(eşik %{MISSING_SPEC_LIMIT * 100:.0f})"))
        untagged = (metrics.get("by_provenance", {}).get("untagged") or {}).get("commit_count", 0)
        if untagged:
            out.append(_finding("UNTAGGED_PROVENANCE", "orta", "Köken etiketi olmayan commit'ler",
                                f"{untagged} commit'te Provenance / Agent-Harness / AI Co-Authored-By kaydı yok"))

    drift = data.get("drift")
    if drift is not None:
        flagged = drift.get("flagged_modules", [])
        if flagged:
            mods = ", ".join(f"`{m['module']}` %{m.get('agent_share', 0) * 100:.0f}" for m in flagged)
            out.append(_finding("DRIFT_FLAGGED", "orta", "Eşiği aşan modüller", mods))
        issue = drift.get("issue")
        if issue and issue.get("open") and issue.get("age_days", 0) > DRIFT_OVERDUE_DAYS:
            out.append(_finding("DRIFT_REVIEW_OVERDUE", "yüksek", "Mimari inceleme bekliyor",
                                f"#{issue['number']} {issue['age_days']} gündür açık", issue.get("url", "")))

    ledger = data.get("ledger")
    if ledger is not None:
        entries = [e for e in ledger.get("entries", []) if _in_period(e.get("date", ""), period["since"], period["until"])]
        for audit, expected in ledger.get("expected", {}).items():
            got = sum(1 for e in entries if e["audit"] == audit)
            if got < expected:
                out.append(_finding("AUDIT_RUN_MISSING", "yüksek", "Eksik denetim koşusu",
                                    f"{audit}: {got}/{expected} kayıt"))
        failed = [e for e in entries if e.get("status") == "fail"]
        if failed:
            out.append(_finding("AUDIT_RUN_FAILED", "yüksek", "Başarısız denetim koşusu",
                                ", ".join(f"{e['audit']} ({e['date']})" for e in failed)))

    csv_data = data.get("classifier_csv")
    if csv_data is not None:
        rows = [r for r in csv_data.get("rows", []) if _in_period(r.get("audit_date", ""), period["since"], period["until"])]
        fns = [r for r in rows if str(r.get("false_negative", "")).strip().lower() in TRUTHY]
        if fns:
            out.append(_finding("FN_FOUND", "yüksek", "Sınıflandırıcı yanlış-negatifi",
                                ", ".join(f"PR #{r.get('pr_number')}" for r in fns)))
        if csv_data.get("sampled") and not rows:
            out.append(_finding("FN_REVIEW_PENDING", "düşük", "Örneklem incelemesi bekliyor",
                                "Dönemde örnek çekildi ama `classifier-audit.csv` dosyasında satır yok"))

    out.sort(key=lambda f: SEVERITY_ORDER.index(f["severity"]))
    return out


def overall_status(findings: List[Dict[str, str]]) -> str:
    severities = {f["severity"] for f in findings}
    if "kritik" in severities:
        return "kritik"
    if severities & {"yüksek", "orta"}:
        return "dikkat"
    return "iyi"


# ---------------------------------------------------------------- rendering
STATUS_ICON = {"iyi": "🟢", "dikkat": "🟡", "kritik": "🔴"}
SEV_ICON = {"kritik": "🔴", "yüksek": "🟠", "orta": "🟡", "düşük": "⚪"}
CHECK_ICON = {"success": "✅", "failure": "❌", "neutral": "➖", "skipped": "➖", "cancelled": "⛔", None: "—"}
SOURCE_LABEL = {"artifact": "CI artifact'ı", "recomputed": "yeniden hesaplandı", None: "bilinmiyor"}
UNREADABLE = "_Bu kaynak okunamadı; bu bölüm için bulgu üretilmedi._"


def _unreadable(data: Dict[str, Any], key: str) -> str:
    err = (data.get("errors") or {}).get(key)
    return UNREADABLE + (f" (`{err}`)" if err else "")


def render_report(data: Dict[str, Any], findings: List[Dict[str, str]]) -> str:
    p = data["period"]
    status = overall_status(findings)
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in SEVERITY_ORDER}
    L: List[str] = [
        f"# Proje Denetim Raporu — {p['label']}",
        "",
        f"- **Depo:** `{data['repo']}` · **Dönem:** {p['since']} – {p['until']} (UTC)",
        f"- **Üretildi:** {data.get('generated_at', '')} · **`main`:** `{data.get('main_sha', '')}` · **Üretici:** `scripts/project_audit_report.py` (SPEC-006)",
        "",
        "## 1. Özet",
        "",
        f"**Genel durum: {STATUS_ICON[status]} {status}** — "
        + " · ".join(f"{SEV_ICON[s]} {s}: {counts[s]}" for s in SEVERITY_ORDER),
        "",
    ]
    if findings:
        L += [f"- {SEV_ICON[f['severity']]} **{f['title']}** — {f['detail']}" for f in findings[:5]]
        if len(findings) > 5:
            L.append(f"- … ve {len(findings) - 5} bulgu daha (Bölüm 8).")
    else:
        L.append("Kuralların ölçtüğü alanlarda bulgu yok.")

    L += ["", "## 2. Kapıların Bağlayıcılığı", ""]
    setup = data.get("setup")
    if setup is None:
        L.append(_unreadable(data, "setup"))
    elif not setup.get("findings"):
        L.append("✅ Kurulum kontrolü temiz: dal korumalı, zorunlu kontroller ve CODEOWNERS yerinde.")
    else:
        L += [f"- {'❌' if f.get('level') == 'error' else '⚠️'} `{f.get('code')}` — {f.get('message', '')}" for f in setup["findings"]]

    L += ["", "## 3. Dönemde Birleşen PR'lar", ""]
    prs = data.get("prs")
    if prs is None:
        L.append(_unreadable(data, "prs"))
    else:
        merged = prs.get("merged", [])
        if merged:
            L += ["| PR | Başlık | Risk (kaynak) | Deterministik CI | Onay Kapısı | Statik Analiz | Onay |",
                  "|---|---|---|---|---|---|---|"]
            for pr in merged:
                c = pr.get("checks") or {}
                title = pr["title"].replace("|", "\\|")
                L.append(f"| [#{pr['number']}]({pr['url']}) | {title} | {pr.get('risk_level') or '?'} "
                         f"({SOURCE_LABEL.get(pr.get('risk_source'), pr.get('risk_source'))}) | "
                         + " | ".join(CHECK_ICON.get(c.get(n), c.get(n)) for n in GATE_CHECKS)
                         + f" | {pr.get('approvals', '?')} |")
        else:
            L.append("Dönemde birleşen PR yok.")
        stale = prs.get("open_stale", [])
        L += ["", f"**{STALE_PR_DAYS} günden eski açık PR'lar:** {len(stale)}"]
        L += [f"- [#{s['number']}]({s['url']}) {s['title']} — {s['age_days']} gün" for s in stale]

    L += ["", "## 4. Köken ve Süreç Uyumu", ""]
    metrics = data.get("metrics")
    if metrics is None:
        L.append(_unreadable(data, "metrics"))
    else:
        o = metrics.get("overall", {})
        L += ["| Metrik | Değer |", "|---|---|",
              f"| `main` commit sayısı | {o.get('commit_count', 0)} |",
              f"| Spec-Ref eksik oranı | %{o.get('missing_spec_rate', 0) * 100:.0f} |",
              f"| Kilitli test dokunuşu (kök commit hariç) | {len(metrics['locked_commits']) if 'locked_commits' in metrics else o.get('locked_test_touches', 0)} |",
              f"| Geri alma oranı | %{o.get('revert_rate', 0) * 100:.0f} |",
              f"| 7 günlük rework oranı | %{o.get('rework_rate_7d', 0) * 100:.0f} |",
              f"| Test dosyasına dokunan commit oranı | %{o.get('test_touch_rate', 0) * 100:.0f} |",
              f"| Diff boyutu (medyan / p90 satır) | {o.get('median_diff_lines', 0):.0f} / {o.get('p90_diff_lines', 0):.0f} |",
              "", "Köken dağılımı: " + " · ".join(
                  f"`{k}` {v.get('commit_count', 0)}" for k, v in metrics.get("by_provenance", {}).items())]

    L += ["", "## 5. Mimari Sürüklenme", ""]
    drift = data.get("drift")
    if drift is None:
        L.append(_unreadable(data, "drift"))
    else:
        flagged = drift.get("flagged_modules", [])
        L.append(f"Dönem boyunca eşiği aşan modül: **{len(flagged)}**")
        L += [f"- `{m['module']}`: %{m.get('agent_share', 0) * 100:.0f} agent satırı" for m in flagged]
        issue = drift.get("issue")
        if issue:
            L.append(f"\nSürüklenme issue'su: [#{issue['number']}]({issue['url']}) — "
                     f"{'açık, ' + str(issue['age_days']) + ' gün' if issue.get('open') else 'kapalı'}")

    L += ["", "## 6. Denetim Yürütme Kaydı", ""]
    ledger = data.get("ledger")
    if ledger is None:
        L.append(_unreadable(data, "ledger"))
    else:
        entries = [e for e in ledger.get("entries", []) if _in_period(e.get("date", ""), p["since"], p["until"])]
        L += ["| Denetim | Beklenen | Kayıtlı | ok | warn | fail | skip |", "|---|---|---|---|---|---|---|"]
        audits = list(ledger.get("expected", {})) + sorted({e["audit"] for e in entries} - set(ledger.get("expected", {})))
        for audit in audits:
            mine = [e for e in entries if e["audit"] == audit]
            L.append(f"| `{audit}` | {ledger.get('expected', {}).get(audit, '—')} | {len(mine)} | "
                     + " | ".join(str(sum(1 for e in mine if e['status'] == s)) for s in ("ok", "warn", "fail", "skip")) + " |")

    L += ["", "## 7. Sınıflandırıcı Örneklemi", ""]
    csv_data = data.get("classifier_csv")
    if csv_data is None:
        L.append(_unreadable(data, "classifier_csv"))
    else:
        rows = [r for r in csv_data.get("rows", []) if _in_period(r.get("audit_date", ""), p["since"], p["until"])]
        fns = sum(1 for r in rows if str(r.get("false_negative", "")).strip().lower() in TRUTHY)
        L.append(f"Dönemde örnek çekildi mi: **{'evet' if csv_data.get('sampled') else 'hayır'}** · "
                 f"`classifier-audit.csv` satırı: **{len(rows)}** · yanlış-negatif: **{fns}**")

    L += ["", "## 8. Bulgular ve Öneriler", ""]
    if findings:
        for i, f in enumerate(findings, 1):
            L += [f"### {i}. {SEV_ICON[f['severity']]} {f['severity']} · `{f['code']}` — {f['title']}", "",
                  f"- **Tespit:** {f['detail']}"]
            if f.get("evidence"):
                L.append(f"- **Kanıt:** {f['evidence']}")
            L += [f"- **Öneri:** {f['recommendation']}", ""]
    else:
        L.append("Bulgu yok.")

    L += ["", "## 9. Yöntem ve Sınırlar", "",
          "- Bulgular yalnızca SPEC-006 R1'deki deterministik kurallardan türetilir; kod kalitesi veya mimari uygunluk hakkında insan yargısının yerini tutmaz.",
          "- Risk düzeyi önce PR'ın CI artifact'ından okunur; artifact süresi dolmuşsa bugünkü sınıflandırıcıyla git geçmişinden **yeniden hesaplanır**.",
          "- Metrik ve sürüklenme, dönem içinde `main`'e ulaşan commit'lerden hesaplanır.",
          "- Birleşme yöntemi ne olursa olsun, kapı sonuçları PR'ın son head commit'indeki check-run'lardan okunur.",
          "- Okunamayan kaynaklar ilgili bölümde belirtilir ve bulgu üretmez."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- collection (GitHub + git)
def _gh_pages(path: str) -> List[Any]:
    out = subprocess.run(["gh", "api", "--paginate", "--slurp", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out or "[]")


def _gh_list(path: str) -> List[Any]:
    return [item for page in _gh_pages(path) for item in page]


def _age_days(created_at: str, until: str) -> int:
    created = dt.datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    end = dt.datetime.fromisoformat(until).replace(tzinfo=dt.timezone.utc) + dt.timedelta(days=1)
    return max(0, (end - created).days)


def collect_setup(repo: str) -> Dict[str, Any]:
    import check_setup
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    branch = check_setup._get(f"{api}/repos/{repo}/branches/main", token)
    rules = check_setup._get(f"{api}/repos/{repo}/rules/branches/main", token)
    codeowners = None
    if os.path.isfile(".github/CODEOWNERS"):
        with open(".github/CODEOWNERS", encoding="utf-8") as f:
            codeowners = f.read()
    kwargs = {}
    if hasattr(check_setup, "gate_checks_from_workflows"):
        kwargs["expected_checks"] = check_setup.gate_checks_from_workflows(".github/workflows")
    findings = check_setup.evaluate(branch if isinstance(branch, dict) else None,
                                    rules if isinstance(rules, list) else [], codeowners, repo.split("/", 1)[0], **kwargs)
    return {"findings": findings}


def _gate_results(repo: str, sha: str) -> Dict[str, str]:
    runs = _gh_pages(f"repos/{repo}/commits/{sha}/check-runs?per_page=100")
    latest: Dict[str, Tuple[str, str]] = {}
    for page in runs:
        for run in page.get("check_runs", []):
            name = run.get("name")
            if name in GATE_CHECKS:
                stamp = run.get("completed_at") or run.get("started_at") or ""
                if name not in latest or stamp > latest[name][0]:
                    latest[name] = (stamp, run.get("conclusion") or run.get("status"))
    return {name: value for name, (_, value) in latest.items()}


def _approvals(repo: str, number: int, author: str) -> int:
    latest: Dict[str, str] = {}
    for r in sorted(_gh_list(f"repos/{repo}/pulls/{number}/reviews?per_page=100"), key=lambda r: r.get("submitted_at") or ""):
        user = (r.get("user") or {}).get("login", "")
        if user and user != author and r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            latest[user] = r["state"]
    return sum(1 for s in latest.values() if s == "APPROVED")


def collect_prs(repo: str, since: str, until: str, level_for: Callable[[Dict[str, Any]], Tuple[Optional[str], Optional[str]]]) -> Dict[str, Any]:
    merged = []
    for p in _gh_list(f"repos/{repo}/pulls?state=closed&base=main&per_page=100"):
        if not p.get("merged_at") or not _in_period(p["merged_at"], since, until):
            continue
        pr = {"number": p["number"], "title": p["title"], "url": p["html_url"], "merged_at": p["merged_at"],
              "merge_commit_sha": p.get("merge_commit_sha") or "", "head_sha": p["head"]["sha"], "base_sha": p["base"]["sha"]}
        pr["risk_level"], pr["risk_source"] = level_for(pr)
        pr["checks"] = _gate_results(repo, pr["head_sha"])
        pr["approvals"] = _approvals(repo, p["number"], (p.get("user") or {}).get("login", ""))
        merged.append(pr)
    merged.sort(key=lambda x: x["merged_at"])
    stale = []
    for p in _gh_list(f"repos/{repo}/pulls?state=open&per_page=100"):
        age = _age_days(p["created_at"], until)
        if p["created_at"][:10] <= until and age > STALE_PR_DAYS:
            stale.append({"number": p["number"], "title": p["title"], "url": p["html_url"], "age_days": age})
    stale.sort(key=lambda x: -x["age_days"])
    return {"merged": merged, "open_stale": stale}


GIT_REF = os.environ.get("ISE_REPORT_REF", "HEAD")


def _git_log(since: str, until: str, pretty: str) -> str:
    end = (dt.date.fromisoformat(until) + dt.timedelta(days=1)).isoformat()
    return subprocess.check_output(
        ["git", "log", GIT_REF, f"--since={since}T00:00:00Z", f"--until={end}T00:00:00Z", "--no-renames", "--numstat",
         f"--pretty=format:{pretty}"], text=True)


def _is_root(sha: str) -> bool:
    out = subprocess.run(["git", "rev-list", "--parents", "-n", "1", sha], capture_output=True, text=True).stdout.split()
    return len(out) == 1


def collect_metrics(since: str, until: str) -> Dict[str, Any]:
    import collect_sdlc_metrics as m
    raw = _git_log(since, until, "===COMMIT_START===%n%H%n%ct%n%B%n===MSG_END===")
    commits = commits_in_period(m.parse_git_metrics_log(raw), since, until)
    report = m.compute_metrics(commits)
    # The root commit creates the locked tests; it is not a change to them (SPEC-006 R1).
    report["locked_commits"] = [c["sha"][:8] for c in commits if c.get("touches_locked") and not _is_root(c["sha"])]
    return report


def collect_drift(repo: str, since: str, until: str) -> Dict[str, Any]:
    import audit_ledger
    import check_cumulative_drift as d
    raw = _git_log(since, until, "===COMMIT_START===%n%H%n%B%n===MSG_END===")
    result = d.compute_cumulative_drift(d.parse_git_numstat_log(raw))
    issue = None
    for i in _gh_list(f"repos/{repo}/issues?state=all&per_page=100"):
        if "pull_request" not in i and i.get("title") == audit_ledger.DRIFT_TITLE and i["created_at"][:10] <= until:
            issue = {"number": i["number"], "url": i["html_url"], "open": i["state"] == "open",
                     "age_days": _age_days(i["created_at"], until)}
            break
    return {"flagged_modules": result["flagged_modules"], "issue": issue}


def collect_ledger(repo: str, since: str, until: str) -> Dict[str, Any]:
    import audit_ledger
    numbers = [i["number"] for i in _gh_list(f"repos/{repo}/issues?state=all&per_page=100")
               if "pull_request" not in i and i.get("title") == audit_ledger.LEDGER_TITLE]
    if not numbers:
        raise LookupError("Denetim Kaydı issue'su henüz yok (SPEC-005 öncesi dönem)")
    entries = [e for n in numbers for e in audit_ledger.parse_entries(audit_ledger.issue_comments(repo, n))]
    return {"entries": entries, "expected": expected_runs(since, until), "issues": numbers}


def collect_classifier_csv(since: str, until: str, ledger: Optional[Dict[str, Any]],
                           path: str = "docs/metrics/classifier-audit.csv") -> Dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    sampled = any(e["audit"] == "fn-sample" and e["status"] == "ok" and _in_period(e["date"], since, until)
                  for e in (ledger or {}).get("entries", []))
    return {"rows": rows, "sampled": sampled}


def collect(repo: str, since: str, until: str, label: str) -> Dict[str, Any]:
    import sample_classifier_fn as s
    data: Dict[str, Any] = {
        "repo": repo,
        "period": {"since": since, "until": until, "label": label},
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "main_sha": subprocess.run(["git", "rev-parse", "--short", GIT_REF], capture_output=True, text=True).stdout.strip(),
        "errors": {},
    }

    def guarded(key: str, fn: Callable[[], Any]) -> None:
        # R5: an unreadable source is recorded and shown in the report, never silently skipped.
        try:
            data[key] = fn()
        except Exception as exc:  # noqa: BLE001 — recorded in data["errors"] and rendered
            data[key] = None
            data["errors"][key] = f"{type(exc).__name__}: {str(exc)[:160]}"

    def level_for(pr: Dict[str, Any]) -> Tuple[Optional[str], Optional[str]]:
        if str(pr["number"]) in artifact_levels:
            return artifact_levels[str(pr["number"])], "artifact"
        level = s.recompute_level(pr)
        return level, ("recomputed" if level else None)

    try:
        artifact_levels = s.fetch_artifact_levels(repo)
    except Exception as exc:  # noqa: BLE001 — fall back to recomputation, noted in errors
        artifact_levels = {}
        data["errors"]["artifacts"] = f"{type(exc).__name__}: {str(exc)[:160]}"

    guarded("setup", lambda: collect_setup(repo))
    guarded("prs", lambda: collect_prs(repo, since, until, level_for))
    guarded("metrics", lambda: collect_metrics(since, until))
    guarded("drift", lambda: collect_drift(repo, since, until))
    guarded("ledger", lambda: collect_ledger(repo, since, until))
    guarded("classifier_csv", lambda: collect_classifier_csv(since, until, data.get("ledger")))
    return data


LEDGER_STATUS = {"iyi": "ok", "dikkat": "warn", "kritik": "fail"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Monthly project audit report (SPEC-006).")
    parser.add_argument("--repo", required=True)
    parser.add_argument("--since", help="YYYY-MM-DD (default: first day of previous month, UTC)")
    parser.add_argument("--until", help="YYYY-MM-DD inclusive (default: last day of previous month, UTC)")
    parser.add_argument("--out", required=True)
    parser.add_argument("--json-out", required=True)
    args = parser.parse_args()

    since, until, label = previous_month(dt.datetime.now(dt.timezone.utc).date())
    if args.since or args.until:
        since, until = args.since or since, args.until or until
        label = since[:7] if since[:7] == until[:7] else f"{since} – {until}"

    data = collect(args.repo, since, until, label)
    findings = derive_findings(data)
    status = overall_status(findings)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(render_report(data, findings))
    with open(args.json_out, "w", encoding="utf-8") as f:
        json.dump({**data, "findings": findings, "overall_status": status,
                   "ledger_status": LEDGER_STATUS[status], "title": f"📋 Proje Denetim Raporu — {label}"},
                  f, ensure_ascii=False, indent=2)
    print(f"Proje Denetim Raporu {label}: {status} ({len(findings)} bulgu)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
