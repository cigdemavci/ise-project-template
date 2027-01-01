#!/usr/bin/env python3
"""Anti-slopsquatting & package allowlist CI gate (Section 1, p.4-5).

Extracts newly added Python packages from manifest diffs (*requirements*.txt, pyproject.toml),
verifies every new dependency against `.github/allowed-packages.txt`, and optionally confirms
the package exists on PyPI (`--check-pypi`).

SPEC-007 (RM-A15) closes the paths that used to bypass both checks: direct URL / VCS
requirements, package-source options (index URLs, find-links, trusted hosts), includes of
files that are not scanned, and allowlist additions whose existence was never verified.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

MANIFEST_PATTERNS = (
    re.compile(r"(^|/)[^/]*requirements[^/]*\.txt$"),
    re.compile(r"(^|/)pyproject\.toml$"),
)

REQ_LINE_RE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[[^\]]+\])?\s*(?:==|>=|<=|~=|!=|>|<|;|$)")
TOML_DEP_RE = re.compile(r'["\']([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[[^\]]+\])?(?:\s*(?:==|>=|<=|~=|!=|>|<|;).*)?["\']')


def canonicalize_pkg(name: str) -> str:
    """PEP 503 canonical package name."""
    return re.sub(r"[-_.]+", "-", name.strip()).lower()


def is_manifest(path: str) -> bool:
    p = path.strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    return any(pat.search(p) for pat in MANIFEST_PATTERNS)


def parse_added_packages_from_diff(diff_text: str) -> Dict[str, List[str]]:
    """Return {manifest_path: [canonical_pkg_names]} for added dependency lines."""
    added: Dict[str, Set[str]] = {}
    current_file = ""
    in_toml_deps = False

    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            current_file = ""
            in_toml_deps = False
            continue
        if line.startswith("+++ b/"):
            current_file = line[6:].strip()
            in_toml_deps = False
            continue
        if not current_file or not is_manifest(current_file):
            continue

        if current_file.endswith("pyproject.toml"):
            stripped = line[1:].strip() if line[:1] in ("+", "-", " ") else line.strip()
            if re.match(r"^(dependencies|optional-dependencies)\b", stripped) or stripped.startswith("[project.optional-dependencies"):
                in_toml_deps = True
            elif stripped.startswith("[") and not stripped.startswith("[project.optional-dependencies"):
                in_toml_deps = False
            if line.startswith("+") and not line.startswith("+++"):
                content = line[1:].strip()
                if in_toml_deps or "==" in content or ">=" in content or "~=" in content:
                    for match in TOML_DEP_RE.finditer(content):
                        pkg = canonicalize_pkg(match.group(1))
                        if pkg not in ("python", "requires-python"):
                            added.setdefault(current_file, set()).add(pkg)
            continue

        # requirements*.txt
        if line.startswith("+") and not line.startswith("+++"):
            content = line[1:].split("#", 1)[0].strip()
            if not content or content.startswith(("-", "git+", "http://", "https://")):
                continue
            m = REQ_LINE_RE.match(content)
            if m:
                added.setdefault(current_file, set()).add(canonicalize_pkg(m.group(1)))

    return {k: sorted(v) for k, v in added.items() if v}


ALLOWLIST_PATH = ".github/allowed-packages.txt"
YOUNG_PACKAGE_DAYS = 90
_COMMENT_RE = re.compile(r"(^|\s)#.*$")
_SOURCE_OPT_RE = re.compile(r"^(-i|--index-url|--extra-index-url|-f|--find-links|--trusted-host)(\s|=|$)")
_INCLUDE_RE = re.compile(r"^(-r|--requirement|-c|--constraint)(?:\s+|=)(\S+)")
_EDITABLE_RE = re.compile(r"^(-e|--editable)(?:\s+|=)(\S+)")
_PEP508_URL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*(\[[^\]]+\])?\s*@\s*\S+")
_URL_RE = re.compile(r"^(git\+|hg\+|svn\+|bzr\+|https?://|file:)", re.IGNORECASE)
_TOML_DIRECT_RE = re.compile(r'["\'][A-Za-z0-9][A-Za-z0-9._-]*(\[[^\]]+\])?\s*@\s*[^"\']+["\']')


def _added_lines(diff_text: str, want: Callable[[str], bool]):
    """Yield (path, added_line) for files selected by `want`."""
    current = ""
    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            current = ""
        elif line.startswith("+++ b/"):
            current = line[6:].strip()
        elif current and want(current) and line.startswith("+") and not line.startswith("+++"):
            yield current, line[1:]


def _is_remote(target: str) -> bool:
    return "://" in target or bool(_URL_RE.match(target))


def parse_added_sources_from_diff(diff_text: str) -> List[Tuple[str, str, str]]:
    """Return (manifest, kind, line) for added lines that bring packages from outside the allowlist/PyPI path.

    kind: "direct" (URL / VCS requirement), "index" (package-source option), "include" (unscanned file).
    """
    found: List[Tuple[str, str, str]] = []
    for path, raw in _added_lines(diff_text, is_manifest):
        content = _COMMENT_RE.sub("", raw).strip()
        if not content:
            continue
        if path.endswith("pyproject.toml"):
            if _TOML_DIRECT_RE.search(content):
                found.append((path, "direct", content))
            continue
        if _SOURCE_OPT_RE.match(content):
            found.append((path, "index", content))
            continue
        inc = _INCLUDE_RE.match(content)
        if inc:
            target = inc.group(2)
            resolved = os.path.normpath(os.path.join(os.path.dirname(path), target)).replace("\\", "/")
            if _is_remote(target) or not is_manifest(resolved):
                found.append((path, "include", content))
            continue
        ed = _EDITABLE_RE.match(content)
        if ed:
            if _is_remote(ed.group(2)):
                found.append((path, "direct", content))
            continue
        if _PEP508_URL_RE.match(content) or _URL_RE.match(content):
            found.append((path, "direct", content))
    return found


SOURCE_MESSAGES = {
    "direct": ("[DOĞRUDAN KAYNAK]", "paket PyPI dışından (URL/VCS) geliyor; izin listesi ve varlık kontrolü uygulanamaz. "
               "Paketi PyPI adıyla ve izin listesiyle ekleyin."),
    "index": ("[PAKET KAYNAĞI]", "manifest içinde paket kaynağı değiştiriliyor (bağımlılık karışıklığı riski). "
              "Özel dizin gerekiyorsa karar lab sorumlusunundur."),
    "include": ("[TARANMAYAN DOSYA]", "dahil edilen dosya bağımlılık taramasının kapsamında değil; "
                "adı `*requirements*.txt` kalıbına uymalı."),
}


def evaluate_sources(sources: Sequence[Tuple[str, str, str]]) -> List[str]:
    out = []
    for manifest, kind, line in sources:
        tag, why = SOURCE_MESSAGES[kind]
        out.append(f"{tag} {manifest}: `{line}` — {why}")
    return out


def parse_added_allowlist_entries(diff_text: str, allowlist_path: str = ALLOWLIST_PATH) -> List[str]:
    names: List[str] = []
    for _path, raw in _added_lines(diff_text, lambda p: p == allowlist_path):
        clean = raw.split("#", 1)[0].strip()
        if clean and canonicalize_pkg(clean) not in names:
            names.append(canonicalize_pkg(clean))
    return names


def pypi_first_release(package: str, timeout: float = 10.0) -> Optional[_dt.date]:
    """Date of the earliest file upload on PyPI, or None if unknown."""
    req = urllib.request.Request(f"https://pypi.org/pypi/{package}/json", headers={"User-Agent": "ise-assurance-gate/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, ValueError, OSError):
        return None
    stamps = [f.get("upload_time_iso_8601") or f.get("upload_time") or ""
              for files in (data.get("releases") or {}).values() for f in files]
    stamps = [s for s in stamps if s]
    return _dt.date.fromisoformat(min(stamps)[:10]) if stamps else None


TRIAL_WORKFLOW_PATH = ".github/workflows/package-trial.yml"
TRIAL_RUN_PREFIX = "Paket denemesi: "
_TRIAL_LINE_RE = re.compile(r"^\s*Package-Trial:\s*(\S+)\s+(\S+)\s*$", re.MULTILINE)
_RUN_URL_RE = re.compile(r"^https://github\.com/([^/\s]+/[^/\s]+)/actions/runs/(\d+)(?:/attempts/\d+)?/?$")


def parse_trial_evidence(body: str) -> Dict[str, str]:
    """`Package-Trial: <package> <run-url>` lines from a PR body, keyed by canonical package name."""
    return {canonicalize_pkg(m.group(1)): m.group(2) for m in _TRIAL_LINE_RE.finditer(body or "")}


def github_run_fetcher(token: str, api: str = "https://api.github.com") -> Callable[[str, str], dict]:
    def fetch(repo: str, run_id: str) -> dict:
        req = urllib.request.Request(f"{api}/repos/{repo}/actions/runs/{run_id}", headers={
            "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
            "User-Agent": "ise-assurance-gate/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    return fetch


def verify_trial_run(url: str, package: str, repo: str, fetch_run: Callable[[str, str], dict]) -> Tuple[bool, str]:
    """A trial counts only if it is a successful package-trial.yml run in this repo for this package."""
    m = _RUN_URL_RE.match(url or "")
    if not m or m.group(1).lower() != repo.lower():
        return False, f"deneme bağlantısı bu deponun bir Actions run'ı değil: {url}"
    try:
        run = fetch_run(repo, m.group(2))
    except Exception as exc:  # noqa: BLE001 — fail closed: an unverifiable trial is no evidence
        return False, f"deneme run'ı doğrulanamadı ({exc})"
    if run.get("path", "").split("@", 1)[0] != TRIAL_WORKFLOW_PATH:
        return False, f"run `{TRIAL_WORKFLOW_PATH}` iş akışına ait değil"
    if (run.get("repository") or {}).get("full_name", "").lower() != repo.lower():
        return False, "run başka bir depoya ait"
    if run.get("conclusion") != "success":
        return False, f"deneme run'ı başarıyla bitmemiş ({run.get('conclusion')})"
    title = run.get("display_title") or run.get("name") or ""
    if not title.startswith(TRIAL_RUN_PREFIX) or canonicalize_pkg(title[len(TRIAL_RUN_PREFIX):].split()[0] if title[len(TRIAL_RUN_PREFIX):].split() else "") != package:
        return False, f"run başka bir paket için koşmuş: `{title}`"
    return True, url


def evaluate_allowlist_additions(
    names: Sequence[str],
    exists: Callable[[str], Tuple[bool, str]],
    first_release: Callable[[str], Optional[_dt.date]],
    today: Optional[_dt.date] = None,
    young_days: int = YOUNG_PACKAGE_DAYS,
    trial_verified: Optional[Callable[[str], Tuple[bool, str]]] = None,
) -> Tuple[List[str], List[str]]:
    today = today or _dt.datetime.now(_dt.timezone.utc).date()
    violations: List[str] = []
    notes: List[str] = []
    for name in names:
        ok, msg = exists(name)
        if not ok:
            violations.append(f"[İZİN LİSTESİ · PYPI] '{name}' izin listesine ekleniyor ama {msg}")
            continue
        first = first_release(name)
        if first is None:
            notes.append(f"'{name}': PyPI'da var; ilk yükleme tarihi okunamadı.")
        elif (today - first).days < young_days and trial_verified is not None:
            ok, detail = trial_verified(name)
            if ok:
                notes.append(f"[YENİ PAKET] '{name}': ilk yükleme {first.isoformat()}; deneme raporu doğrulandı: {detail}")
            else:
                violations.append(
                    f"[YENİ PAKET · DENEME YOK] '{name}': ilk yükleme {first.isoformat()} ({(today - first).days} gün önce). "
                    f"{young_days} günden yeni paketler için önce `package-trial.yml` çalıştırılmalı ve PR açıklamasına "
                    f"`Package-Trial: {name} <run-url>` eklenmeli. Sorun: {detail}")
        elif (today - first).days < young_days:
            notes.append(f"[YENİ PAKET] '{name}': ilk yükleme {first.isoformat()} ({(today - first).days} gün önce). "
                         "Yeni kaydedilmiş adlar slopsquatting için tipiktir; yayıncıyı ve depoyu elle doğrulayın.")
        else:
            notes.append(f"'{name}': PyPI'da var; ilk yükleme {first.isoformat()}.")
    return violations, notes


def load_allowlist(path: str) -> Set[str]:
    if not os.path.exists(path):
        return set()
    pkgs: Set[str] = set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            clean = line.split("#", 1)[0].strip()
            if clean:
                pkgs.add(canonicalize_pkg(clean))
    return pkgs


def verify_pypi_exists(package: str, timeout: float = 5.0) -> Tuple[bool, str]:
    url = f"https://pypi.org/pypi/{package}/json"
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "ise-assurance-gate/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if 200 <= resp.status < 300:
                return True, "PyPI kaydı doğrulandı"
            return False, f"PyPI HTTP {resp.status}"
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return False, "PyPI'da bulunamadı (olası slopsquatting / halüsinasyon paket!)"
        return False, f"PyPI HTTP {exc.code}"
    except Exception as exc:
        return False, f"PyPI doğrulama hatası: {exc}"


def evaluate_dependencies(
    added_by_file: Dict[str, Sequence[str]],
    allowlist: Set[str],
    check_pypi: bool = False,
    pypi_checker=verify_pypi_exists,
) -> List[str]:
    violations: List[str] = []
    for manifest, pkgs in added_by_file.items():
        for pkg in pkgs:
            if pkg not in allowlist:
                violations.append(
                    f"[İZİNSİZ PAKET] {manifest}: '{pkg}' izinli listede (.github/allowed-packages.txt) yok. "
                    "Slopsquatting riskine karşı paketi doğrulayıp insan onayıyla izin listesine ekleyin."
                )
            if check_pypi:
                ok, msg = pypi_checker(pkg)
                if not ok:
                    violations.append(f"[PYPI DOĞRULAMA] {manifest}: '{pkg}' -> {msg}")
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Anti-slopsquatting package allowlist CI gate.")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--allowlist", default=".github/allowed-packages.txt")
    parser.add_argument("--check-pypi", action="store_true", help="Also verify package existence on PyPI.")
    parser.add_argument("--cwd", default=None)
    parser.add_argument("--pr-body-env", default=None,
                        help="Env var holding the PR body; enables the trial-evidence requirement for young packages (SPEC-007 D7).")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    args = parser.parse_args()

    diff_text = subprocess.check_output(
        ["git", "diff", "--no-renames", "-U0", f"{args.base}...{args.head}"],
        text=True,
        cwd=args.cwd,
    )
    added = parse_added_packages_from_diff(diff_text)
    sources = parse_added_sources_from_diff(diff_text)
    allowlist_added = parse_added_allowlist_entries(diff_text)
    if not added and not sources and not allowlist_added:
        print("Bağımlılık Doğrulama: TEMİZ (yeni paket eklenmedi).")
        return 0

    allowlist_path = args.allowlist if os.path.isabs(args.allowlist) else os.path.join(args.cwd or ".", args.allowlist)
    allowlist = load_allowlist(allowlist_path)
    violations = evaluate_dependencies(added, allowlist, check_pypi=args.check_pypi)
    violations += evaluate_sources(sources)
    notes: List[str] = []
    if allowlist_added:
        if args.check_pypi:
            trial_verified = None
            if args.pr_body_env is not None:
                evidence = parse_trial_evidence(os.environ.get(args.pr_body_env, ""))
                token = os.environ.get("GITHUB_TOKEN", "")

                def fetch_run(repo: str, run_id: str) -> dict:
                    if not token:
                        raise RuntimeError("GITHUB_TOKEN yok")
                    return github_run_fetcher(token)(repo, run_id)

                def trial_verified(name: str) -> Tuple[bool, str]:
                    if name not in evidence:
                        return False, "PR açıklamasında Package-Trial satırı yok"
                    return verify_trial_run(evidence[name], name, args.repo, fetch_run)
            v, notes = evaluate_allowlist_additions(allowlist_added, verify_pypi_exists, pypi_first_release,
                                                    trial_verified=trial_verified)
            violations += v
        else:
            notes = [f"İzin listesine eklenen {len(allowlist_added)} ad `--check-pypi` olmadan doğrulanmadı: "
                     + ", ".join(allowlist_added)]

    if not violations:
        total = sum(len(v) for v in added.values())
        print(f"Bağımlılık Doğrulama: TEMİZ ({total} yeni/güncellenen paket izinli listede).")
    else:
        print("Bağımlılık Doğrulama: İHLAL TESPİT EDİLDİ!")
        for v in violations:
            print(f"- {v}")
    for n in notes:
        print(f"- Not: {n}")
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
