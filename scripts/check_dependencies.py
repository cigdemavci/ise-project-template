#!/usr/bin/env python3
"""Anti-slopsquatting & package allowlist CI gate (Section 1, p.4-5).

Extracts newly added Python packages from manifest diffs (requirements*.txt, pyproject.toml),
verifies every new dependency against `.github/allowed-packages.txt`, and optionally confirms
the package exists on PyPI (`--check-pypi`).
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from typing import Dict, Iterable, List, Sequence, Set, Tuple

MANIFEST_PATTERNS = (
    re.compile(r"(^|/)requirements[^/]*\.txt$"),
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
    args = parser.parse_args()

    diff_text = subprocess.check_output(
        ["git", "diff", "--no-renames", "-U0", f"{args.base}...{args.head}"],
        text=True,
        cwd=args.cwd,
    )
    added = parse_added_packages_from_diff(diff_text)
    if not added:
        print("Bağımlılık Doğrulama: TEMİZ (yeni paket eklenmedi).")
        return 0

    allowlist_path = args.allowlist if os.path.isabs(args.allowlist) else os.path.join(args.cwd or ".", args.allowlist)
    allowlist = load_allowlist(allowlist_path)
    violations = evaluate_dependencies(added, allowlist, check_pypi=args.check_pypi)

    if not violations:
        total = sum(len(v) for v in added.values())
        print(f"Bağımlılık Doğrulama: TEMİZ ({total} yeni/güncellenen paket izinli listede).")
        return 0

    print("Bağımlılık Doğrulama: İHLAL TESPİT EDİLDİ!")
    for v in violations:
        print(f"- {v}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
