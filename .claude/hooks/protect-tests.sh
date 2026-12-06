#!/usr/bin/env bash
# Fail-closed Claude Code PreToolUse hook for locked test directories (Ek C)
# Uses jq when available, falls back to python3 so machines without jq still work cleanly.

extract_file_path() {
  if command -v jq >/dev/null 2>&1; then
    jq -r '.tool_input.file_path // .tool_input.notebook_path // empty'
    return $?
  elif command -v python3 >/dev/null 2>&1; then
    python3 -c '
import json, sys
data = json.load(sys.stdin)
ti = data.get("tool_input") or {}
path = ti.get("file_path") or ti.get("notebook_path") or ""
if not isinstance(path, str):
    sys.exit(1)
sys.stdout.write(path)
'
    return $?
  else
    echo "jq ve python3 bulunamadı; kilitli test kontrolü çalışamıyor." >&2
    return 127
  fi
}

FILE_PATH=$(extract_file_path) \
  || { echo "Hook girdisi okunamadı; işlem engellendi (fail-closed)." >&2; exit 2; }

[ -z "$FILE_PATH" ] && { echo "Dosya yolu okunamadı; işlem engellendi (fail-closed)." >&2; exit 2; }

# Göreli yolu proje köküne bağla ve '..' geçişlerini normalize et
case "$FILE_PATH" in
  /*) ;;
  *) FILE_PATH="${CLAUDE_PROJECT_DIR:-$PWD}/$FILE_PATH" ;;
esac

if command -v python3 >/dev/null 2>&1; then
  FILE_PATH=$(python3 -c 'import posixpath, sys; print(posixpath.normpath(sys.argv[1].replace("\\", "/")))' "$FILE_PATH") \
    || { echo "Yol normalize edilemedi; işlem engellendi (fail-closed)." >&2; exit 2; }
elif command -v realpath >/dev/null 2>&1 && realpath -m / >/dev/null 2>&1; then
  FILE_PATH=$(realpath -m "$FILE_PATH") \
    || { echo "Yol normalize edilemedi; işlem engellendi (fail-closed)." >&2; exit 2; }
else
  echo "python3 veya GNU realpath -m bulunamadı; yol normalize edilemedi (fail-closed)." >&2
  exit 2
fi

case "$FILE_PATH" in
  */tests/contract/*|*/tests/regression/*|*/tests/negative/*)
    echo "Kilitli test dizini: $FILE_PATH. Değişiklik için insan onayı gerekir." >&2
    exit 2 ;;
esac

exit 0
