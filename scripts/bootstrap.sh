#!/usr/bin/env bash
# scripts/bootstrap.sh — Agent-Assisted SDLC proje kurulum otomasyonu
#
# "Use this template" ile açılan yeni bir projede unutulması halinde sistemi
# sessizce korumasız bırakan tek seferlik adımları tek komutta uygular:
#   1. Bağlayıcı CI iş akışını `.github/workflows/` altına kopyalar
#      (standalone veya reusable çağırıcı modu).
#   2. İsteğe bağlı olarak `.github/CODEOWNERS` sorumlu handle'larını günceller.
#   3. İsteğe bağlı `cross-family-critic.yml` ve `scheduled-audits.yml` dosyalarını kopyalar.
#   4. Köken trailer git hook'unu (`git config core.hooksPath .githooks`) etkinleştirir.
#   5. Şablonun birim/güvence testlerini (`python3 -m unittest`) çalıştırır.
#   6. `--apply-ruleset` verildiyse `gh api` ile `docs/ci/org-ruleset-main.json`
#      kural setini GitHub deposuna uygular.
#
# Kullanım:
#   ./scripts/bootstrap.sh --owner "@cigdemavci @takim-lideri"
#   ./scripts/bootstrap.sh --owner "@cigdemavci" --with-optional-workflows --apply-ruleset
#   ./scripts/bootstrap.sh --mode reusable --dry-run

set -euo pipefail

MODE="standalone"
OWNERS=""
WITH_OPTIONAL=0
APPLY_RULESET=0
SKIP_TESTS=0
DRY_RUN=0
REPO_SLUG=""

usage() {
  cat <<'EOF'
Kullanım: scripts/bootstrap.sh [seçenekler]

Seçenekler:
  --owner "<@kullanici ...>"    .github/CODEOWNERS içindeki @cigdemavci varsayılanını günceller
  --mode standalone|reusable    standalone (varsayılan): docs/ci/assurance-gates.yml kopyalar
                                reusable: docs/ci/caller-assurance-gates.yml kopyalar
  --with-optional-workflows     cross-family-critic.yml ve scheduled-audits.yml iş akışlarını da kopyalar
  --apply-ruleset               gh CLI ile docs/ci/org-ruleset-main.json kural setini uygular
  --repo <owner/repo>           --apply-ruleset için hedef repo (boşsa origin URL'sinden çözülür)
  --skip-tests                  unittest doğrulama adımını atlar
  --dry-run                     Hiçbir dosyayı değiştirmeden yapılacak adımları yazar
  -h, --help                    Bu yardımı gösterir
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --owner)
      [[ $# -ge 2 ]] || { echo "HATA: --owner bir değer gerektirir." >&2; exit 2; }
      OWNERS="$2"
      shift 2
      ;;
    --mode)
      [[ $# -ge 2 ]] || { echo "HATA: --mode standalone veya reusable olmalıdır." >&2; exit 2; }
      MODE="$2"
      shift 2
      ;;
    --with-optional-workflows)
      WITH_OPTIONAL=1
      shift
      ;;
    --apply-ruleset)
      APPLY_RULESET=1
      shift
      ;;
    --repo)
      [[ $# -ge 2 ]] || { echo "HATA: --repo owner/repo değeri gerektirir." >&2; exit 2; }
      REPO_SLUG="$2"
      shift 2
      ;;
    --skip-tests)
      SKIP_TESTS=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "HATA: Bilinmeyen seçenek: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ "$MODE" != "standalone" && "$MODE" != "reusable" ]]; then
  echo "HATA: --mode yalnızca 'standalone' veya 'reusable' olabilir (verilen: $MODE)." >&2
  exit 2
fi

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$REPO_ROOT"

if [[ "$MODE" == "standalone" ]]; then
  SRC_WORKFLOW="docs/ci/assurance-gates.yml"
else
  SRC_WORKFLOW="docs/ci/caller-assurance-gates.yml"
fi

if [[ ! -f "$SRC_WORKFLOW" ]]; then
  echo "HATA: Beklenen kaynak iş akışı bulunamadı: $SRC_WORKFLOW" >&2
  exit 1
fi

run_or_echo() {
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DRY-RUN] $*"
  else
    "$@"
  fi
}

echo "=== ISE Agent-Assisted SDLC Bootstrap ==="
echo "Depo kökü : $REPO_ROOT"
echo "CI modu   : $MODE ($SRC_WORKFLOW)"
[[ -n "$OWNERS" ]] && echo "CODEOWNERS: $OWNERS"
[[ "$DRY_RUN" -eq 1 ]] && echo "Mod       : DRY-RUN (değişiklik yapılmayacak)"

# 1) Binding CI workflow
echo ""
echo "[1/5] Bağlayıcı CI iş akışı hazırlanıyor..."
run_or_echo mkdir -p .github/workflows
run_or_echo cp "$SRC_WORKFLOW" .github/workflows/assurance-gates.yml

if [[ "$WITH_OPTIONAL" -eq 1 ]]; then
  for opt_wf in cross-family-critic.yml scheduled-audits.yml; do
    if [[ -f "docs/ci/$opt_wf" ]]; then
      run_or_echo cp "docs/ci/$opt_wf" ".github/workflows/$opt_wf"
    fi
  done
fi

# 2) Update CODEOWNERS if requested
echo ""
echo "[2/5] CODEOWNERS kontrol ediliyor..."
if [[ -n "$OWNERS" ]]; then
  if [[ ! -f ".github/CODEOWNERS" ]]; then
    echo "HATA: .github/CODEOWNERS bulunamadı." >&2
    exit 1
  fi
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DRY-RUN] .github/CODEOWNERS içindeki '@cigdemavci' kayıtları '$OWNERS' ile güncellenecek."
  else
    python3 - "$OWNERS" <<'PY'
import pathlib, sys
owners = sys.argv[1].strip()
p = pathlib.Path(".github/CODEOWNERS")
lines = p.read_text(encoding="utf-8").splitlines()
out = []
for line in lines:
    stripped = line.lstrip()
    if stripped.startswith("#") or not stripped:
        out.append(line)
        continue
    parts = line.split()
    if len(parts) >= 2 and parts[-1].startswith("@"):
        path_col = parts[0]
        out.append(f"{path_col:<30}{owners}")
    else:
        out.append(line)
p.write_text("\n".join(out) + "\n", encoding="utf-8")
PY
    echo "CODEOWNERS güncellendi: $OWNERS"
  fi
else
  echo "Not: --owner verilmedi; .github/CODEOWNERS mevcut haliyle korundu."
fi

# 3) Enable provenance trailer git hook
echo ""
echo "[3/5] Git köken trailer hook'u (.githooks) etkinleştiriliyor..."
if [[ -d ".githooks" ]]; then
  run_or_echo git config core.hooksPath .githooks
  if [[ -f ".githooks/prepare-commit-msg" ]]; then
    run_or_echo chmod +x .githooks/prepare-commit-msg
  fi
else
  echo "UYARI: .githooks dizini bulunamadı; core.hooksPath ayarlanmadı."
fi

# 4) Run local assurance unit tests
echo ""
echo "[4/5] Yerel güvence test süiti doğrulanıyor..."
if [[ "$SKIP_TESTS" -eq 1 ]]; then
  echo "Testler --skip-tests ile atlandı."
elif [[ "$DRY_RUN" -eq 1 ]]; then
  echo "[DRY-RUN] python3 -m unittest discover -s tests -v"
else
  python3 -m unittest discover -s tests -v
fi

# 5) Optional GitHub Ruleset via gh CLI
echo ""
echo "[5/5] GitHub Ruleset / Branch Protection adımı..."
if [[ "$APPLY_RULESET" -eq 1 ]]; then
  if [[ ! -f "docs/ci/org-ruleset-main.json" ]]; then
    echo "HATA: docs/ci/org-ruleset-main.json bulunamadı." >&2
    exit 1
  fi
  if [[ -z "$REPO_SLUG" ]]; then
    ORIGIN_URL="$(git remote get-url origin 2>/dev/null || true)"
    REPO_SLUG="$(python3 - "$ORIGIN_URL" <<'PY'
import re, sys
url = sys.argv[1].strip()
m = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
print(m.group(1) if m else "")
PY
)"
  fi
  if [[ -z "$REPO_SLUG" ]]; then
    echo "HATA: GitHub repo adı çözülemedi. --repo owner/repo ile belirtin." >&2
    exit 1
  fi
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DRY-RUN] gh api -X POST repos/$REPO_SLUG/rulesets --input docs/ci/org-ruleset-main.json"
  else
    if ! command -v gh >/dev/null 2>&1; then
      echo "HATA: --apply-ruleset için GitHub CLI (gh) kurulu olmalıdır." >&2
      exit 1
    fi
    gh api -X POST "repos/$REPO_SLUG/rulesets" --input docs/ci/org-ruleset-main.json
    echo "Ruleset uygulandı: $REPO_SLUG (main)"
  fi
else
  cat <<'EOF'
Son manuel adımlar (CI'ı gerçekten bağlayıcı yapmak için ZORUNLU):
  1. Değişiklikleri gönderin (GitHub token'ında `workflow` izni yoksa önce `gh auth refresh -s workflow` çalıştırın):
       git add .github/workflows/ .github/CODEOWNERS
       git commit -m "chore(ci): enable binding assurance gates and CODEOWNERS"
       git push origin main
  2. GitHub -> Settings -> Rules -> Rulesets (veya Organization Rulesets) altından
     `docs/ci/org-ruleset-main.json` kural setini uygulayın ya da:
       ./scripts/bootstrap.sh --apply-ruleset
  3. 5 adımlı kurulum doğrulamasını çalıştırın: `docs/setup-smoke-test.md`
EOF
fi

echo ""
echo "Bootstrap tamamlandı."
