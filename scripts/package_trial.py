#!/usr/bin/env python3
"""Package trial sandbox (SPEC-007 D7).

Run by `.github/workflows/package-trial.yml` on a throwaway runner with no GitHub
permissions and no secrets. For one PyPI package it:

1. downloads the release files from the PyPI JSON API (sha256-checked) and inspects
   them WITHOUT executing code: wheel vs source-only, `.pth` startup hooks, compiled
   binaries, custom `cmdclass` in setup.py, network / process / obfuscation patterns;
2. installs the package without dependencies into a fresh virtualenv and imports it;
3. queries OSV for known vulnerabilities and lists age, release count and publisher.

The report lists findings; it does not declare a package safe.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import venv
import zipfile
from typing import Any, Dict, List, Optional, Tuple

RUN_NAME_PREFIX = "Paket denemesi: "
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,100}$")
VERSION_RE = re.compile(r"^[A-Za-z0-9._+!-]{1,64}$")
BINARY_EXT = (".so", ".dll", ".exe", ".dylib", ".pyd")
SUSPICIOUS = (
    ("subprocess", re.compile(r"\bsubprocess\b")),
    ("os.system", re.compile(r"\bos\.(system|popen)\b")),
    ("socket", re.compile(r"\bsocket\b")),
    ("ağ isteği", re.compile(r"\burllib\b|\brequests\.(get|post)\b|\bhttp\.client\b")),
    ("exec", re.compile(r"\bexec\s*\(")),
    ("eval", re.compile(r"\beval\s*\(")),
    ("base64", re.compile(r"\bbase64\b")),
    ("uzun kodlanmış blob", re.compile(r"[A-Za-z0-9+/=]{200,}")),
)


# ---------------------------------------------------------------- static analysis (no code execution)
def _scan(path: str, text: str) -> List[Tuple[str, str]]:
    return [(path, label) for label, rx in SUSPICIOUS if rx.search(text)]


def _wants_scan(path: str, max_depth: int) -> bool:
    parts = path.split("/")
    return path.endswith(".pth") or parts[-1] == "setup.py" or (parts[-1] == "__init__.py" and len(parts) <= max_depth)


def analyze_wheel(filename: str, data: bytes) -> Dict[str, Any]:
    result: Dict[str, Any] = {"file": filename, "kind": "wheel", "pth": [], "binaries": [], "suspicious": [],
                              "top_level": []}
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            if name.endswith(".pth"):
                result["pth"].append(name)
            if name.lower().endswith(BINARY_EXT):
                result["binaries"].append(name)
            if name.endswith(".dist-info/top_level.txt"):
                result["top_level"] = [t.strip() for t in zf.read(name).decode("utf-8", "replace").splitlines() if t.strip()]
            if _wants_scan(name, max_depth=2):
                result["suspicious"] += _scan(name, zf.read(name).decode("utf-8", "replace"))
    return result


def analyze_sdist(filename: str, data: bytes) -> Dict[str, Any]:
    result: Dict[str, Any] = {"file": filename, "kind": "sdist", "setup_py": False, "cmdclass": False,
                              "binaries": [], "suspicious": []}
    members: List[Tuple[str, bytes]] = []
    if filename.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            members = [(n, zf.read(n)) for n in zf.namelist() if not n.endswith("/")]
    else:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as tf:
            for m in tf.getmembers():
                if m.isfile():
                    f = tf.extractfile(m)
                    members.append((m.name, f.read() if f else b""))
    for name, blob in members:
        if name.lower().endswith(BINARY_EXT):
            result["binaries"].append(name)
        if not _wants_scan(name, max_depth=3):
            continue
        text = blob.decode("utf-8", "replace")
        if name.split("/")[-1] == "setup.py" and name.count("/") <= 1:
            result["setup_py"] = True
            result["cmdclass"] = result["cmdclass"] or bool(re.search(r"\bcmdclass\b", text))
        result["suspicious"] += _scan(name, text)
    return result


def static_findings(analyses: List[Dict[str, Any]]) -> List[str]:
    out: List[str] = []
    if analyses and not any(a["kind"] == "wheel" for a in analyses):
        out.append("Bu sürüm yalnız kaynak paket (sdist) olarak yayınlanmış: yalnız kaynak paket kurulurken `setup.py` çalışır.")
    for a in analyses:
        if a.get("cmdclass"):
            out.append(f"`{a['file']}`: `setup.py` özel kurulum komutu (cmdclass) tanımlıyor; kurulum sırasında kod çalıştırır.")
        for pth in a.get("pth", []):
            out.append(f"`{a['file']}`: `.pth` dosyası `{pth}` — Python her açıldığında kendiliğinden çalışabilir.")
        if a.get("binaries"):
            shown = ", ".join(f"`{b}`" for b in a["binaries"][:5])
            out.append(f"`{a['file']}`: derlenmiş ikili dosya ({shown}); içerik kaynak koddan doğrulanamaz.")
        for path, label in a.get("suspicious", []):
            out.append(f"`{a['file']}`: `{path}` içinde şüpheli kalıp: {label}.")
    return out


def render_trial_report(meta: Dict[str, Any], analyses: List[Dict[str, Any]], findings: List[str],
                        install: Dict[str, Any], osv: List[str], osv_error: str = "") -> str:
    L = [f"# Paket Deneme Raporu — {meta['name']} {meta['version']}", "",
         "> Bu rapor bulguları listeler; paketin güvenli olduğunu kanıtlamaz. Kötü niyetli kod belirli bir "
         "tarihi, ortamı veya CI dışında çalışmayı bekleyebilir. İzin listesi kararı insan incelemesiyle verilir.",
         "", "## Paket", "",
         f"- İlk yükleme: **{meta.get('first_upload') or 'bilinmiyor'}** · Sürüm sayısı: **{meta.get('release_count', '?')}**",
         f"- Yayıncı: {meta.get('author') or 'belirtilmemiş'}"]
    urls = meta.get("project_urls") or {}
    L.append("- Proje bağlantıları: " + (", ".join(f"[{k}]({v})" for k, v in urls.items()) if urls else "yok"))
    L += ["", "## İncelenen Dosyalar (kod çalıştırılmadan)", ""]
    L += [f"- `{a['file']}` ({a['kind']})" for a in analyses] or ["- Dosya bulunamadı."]
    L += ["", "## Statik Bulgular", ""]
    L += [f"- {f}" for f in findings] or ["- Statik incelemede işaretlenen kalıp yok."]
    L += ["", "## İzole Kurulum ve İçe Aktarma", "",
          f"- Kurulum (`pip install --no-deps`): {'başarılı' if install.get('installed') else 'başarısız'}",
          f"- İçe aktarma: {'başarılı' if install.get('imported') else 'başarısız veya denenmedi'}"]
    if install.get("output"):
        L += ["", "```", install["output"][-2000:], "```"]
    L += ["", "## Bilinen Açıklar (OSV)", ""]
    if osv_error:
        L.append(f"**OSV sorgulanamadı** ({osv_error}); açık durumu bilinmiyor, elle kontrol edin.")
    else:
        L.append(", ".join(osv) if osv else "OSV'de bu sürüm için kayıtlı açık yok.")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- network / sandbox steps
def _get_json(url: str, data: Optional[bytes] = None) -> Any:
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "ise-package-trial/1.0",
                                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_meta(package: str, version: Optional[str]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    base = f"https://pypi.org/pypi/{package}/json"
    data = _get_json(base)
    info = data["info"]
    version = version or info["version"]
    files = data.get("releases", {}).get(version) or []
    stamps = sorted(f.get("upload_time_iso_8601", "") for fs in data.get("releases", {}).values() for f in fs)
    meta = {"name": info["name"], "version": version, "first_upload": stamps[0][:10] if stamps else None,
            "release_count": len(data.get("releases", {})), "author": info.get("author") or info.get("maintainer"),
            "project_urls": info.get("project_urls") or {}}
    return meta, files


def download_and_analyze(files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    analyses = []
    for f in files:
        with urllib.request.urlopen(f["url"], timeout=60) as resp:
            blob = resp.read()
        expected = (f.get("digests") or {}).get("sha256")
        if expected and hashlib.sha256(blob).hexdigest() != expected:
            raise ValueError(f"{f['filename']}: sha256 uyuşmuyor")
        if f["filename"].endswith(".whl"):
            analyses.append(analyze_wheel(f["filename"], blob))
        elif f["filename"].endswith((".tar.gz", ".zip", ".tar.bz2")):
            analyses.append(analyze_sdist(f["filename"], blob))
    return analyses


def install_and_import(package: str, version: str, analyses: List[Dict[str, Any]], workdir: str) -> Dict[str, Any]:
    env_dir = os.path.join(workdir, "venv")
    venv.create(env_dir, with_pip=True)
    py = os.path.join(env_dir, "bin", "python")
    proc = subprocess.run([py, "-m", "pip", "install", "--no-deps", "--no-input", f"{package}=={version}"],
                          capture_output=True, text=True, timeout=600)
    result = {"installed": proc.returncode == 0, "imported": False, "output": (proc.stdout + proc.stderr)[-1500:]}
    if not result["installed"]:
        return result
    modules = next((a["top_level"] for a in analyses if a.get("top_level")), None) or [re.sub(r"[-.]", "_", package)]
    imp = subprocess.run([py, "-I", "-c", "import importlib,sys\nfor m in sys.argv[1:]: importlib.import_module(m)", *modules],
                         capture_output=True, text=True, timeout=120)
    result["imported"] = imp.returncode == 0
    result["output"] += f"\nimport {' '.join(modules)} -> rc={imp.returncode}\n{(imp.stdout + imp.stderr)[-500:]}"
    return result


def query_osv(package: str, version: str) -> List[str]:
    body = json.dumps({"package": {"name": package, "ecosystem": "PyPI"}, "version": version}).encode()
    return [v["id"] for v in _get_json("https://api.osv.dev/v1/query", data=body).get("vulns", [])]


def main() -> int:
    parser = argparse.ArgumentParser(description="Package trial sandbox (SPEC-007 D7).")
    parser.add_argument("--package", required=True)
    parser.add_argument("--version", default="")
    parser.add_argument("--out", required=True)
    parser.add_argument("--json-out", required=True)
    args = parser.parse_args()
    if not NAME_RE.match(args.package) or (args.version and not VERSION_RE.match(args.version)):
        print("Geçersiz paket adı veya sürüm.", file=sys.stderr)
        return 2

    try:
        meta, files = fetch_meta(args.package, args.version or None)
    except Exception as exc:  # noqa: BLE001 — a missing package must fail the run (no trial evidence)
        print(f"PyPI'da bulunamadı veya okunamadı: {exc}", file=sys.stderr)
        return 1
    analyses = download_and_analyze(files)
    findings = static_findings(analyses)
    with tempfile.TemporaryDirectory(prefix="ise-trial-") as tmp:
        install = install_and_import(meta["name"], meta["version"], analyses, tmp)
    osv: List[str] = []
    osv_error = ""
    try:
        osv = query_osv(meta["name"], meta["version"])
    except Exception as exc:  # noqa: BLE001 — recorded in the report as unknown, never as "no vulns"
        osv_error = str(exc)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(render_trial_report(meta, analyses, findings, install, osv, osv_error))
    with open(args.json_out, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "analyses": analyses, "findings": findings, "install": install, "osv": osv, "osv_error": osv_error},
                  f, ensure_ascii=False, indent=2)
    print(f"{RUN_NAME_PREFIX}{meta['name']} {meta['version']}: {len(findings)} statik bulgu, "
          f"kurulum {'ok' if install['installed'] else 'başarısız'}, "
          f"OSV {'sorgulanamadı' if osv_error else len(osv)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
