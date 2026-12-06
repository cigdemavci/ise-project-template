#!/usr/bin/env bash
# Fail-closed Claude Code PreToolUse hook for locked test directories (Ek C)
command -v jq >/dev/null || { echo "jq bulunamadı; kilitli test kontrolü çalışamıyor." >&2; exit 2; }

FILE_PATH=$(jq -r '.tool_input.file_path // .tool_input.notebook_path // empty') \
  || { echo "Hook girdisi okunamadı; işlem engellendi." >&2; exit 2; }

[ -z "$FILE_PATH" ] && { echo "Dosya yolu okunamadı; işlem engellendi." >&2; exit 2; }

# Göreli yolu proje köküne bağla
case "$FILE_PATH" in
  /*) ;;
  *) FILE_PATH="${CLAUDE_PROJECT_DIR:-$PWD}/$FILE_PATH" ;;
esac

case "$FILE_PATH" in
  */tests/contract/*|*/tests/regression/*|*/tests/negative/*)
    echo "Kilitli test dizini: $FILE_PATH. Değişiklik için insan onayı gerekir." >&2
    exit 2 ;;
esac

exit 0
