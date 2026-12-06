#!/usr/bin/env bash
# .cursor/hooks/guard-cursor.sh — Cursor Ek F fail-closed yerel güvenlik hook'u
# Secret dosyalarını (.env, secrets/) ve kilitli testlere kabuk yazımını engeller.
# Not: Yerel koruma hızlı geri bildirim içindir; bağlayıcı karar her zaman CI'dadır.

set -euo pipefail

PAYLOAD="$(cat || true)"
if [ -z "$PAYLOAD" ]; then
  echo "Hook girdisi boş; fail-closed engellendi." >&2
  exit 2
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 bulunamadı; fail-closed engellendi." >&2
  exit 2
fi

python3 - "$PAYLOAD" <<'PY'
import json, posixpath, re, sys

try:
    data = json.loads(sys.argv[1])
except Exception:
    print("Cursor hook JSON ayrıştırılamadı (fail-closed).", file=sys.stderr)
    sys.exit(2)

raw_path = str(data.get("file_path") or data.get("path") or "").strip()
raw_cmd = str(data.get("command") or "").strip()

if raw_path:
    norm = posixpath.normpath(raw_path.replace("\\", "/"))
    if re.search(r"(^|/)\.env($|\.)|(^|/)secrets(/|$)", norm):
        print(f"Secret dosyası okuma yasağı: {norm}", file=sys.stderr)
        sys.exit(2)

if raw_cmd:
    if re.search(r"\b(curl|wget|nc)\b", raw_cmd):
        print(f"Ağ çıkış komutu yerelde engellendi: {raw_cmd}", file=sys.stderr)
        sys.exit(2)
    if re.search(r"tests/(contract|regression|negative)/", raw_cmd) and re.search(r"\b(sed|perl|rm|mv|tee|python)\b|>", raw_cmd):
        print(f"Kilitli test dizinine kabuk yazımı engellendi: {raw_cmd}", file=sys.stderr)
        sys.exit(2)

sys.exit(0)
PY
