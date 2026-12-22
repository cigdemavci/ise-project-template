# ISE Project Template — Agent-Assisted SDLC & Assurance Infrastructure

**Dr. Çiğdem Avcı Research Lab** · *Intelligent Software Engineering Infrastructure*

Bu şablon depo, laboratuvar altındaki tüm öğrenci ve araştırma projeleri (**Explainable Architecture**, **Quantum Reliability**, **Gossip Protocols**, **Hybrid Quantum-Classical Optimization**) için ortak **Agent Destekli SDLC Güvence Altyapısını** tek tıkla hazır sunar.

> **Temel İlke:** Projeler bilimsel olarak bağımsız, teknolojik ve metodolojik olarak birbirini tamamlayıcıdır. **Yerel kontrol hızlıdır; bağlayıcı karar CI'dadır.**

> ✅ **Canlı CI & Kontrol Düzlemi Aktif:** `.github/workflows/assurance-gates.yml` ve merkezi kontrol düzlemi `.github/workflows/reusable-assurance-gates.yml` (`@v1`) bu şablon deposunda doğrudan etkindir; *"Use this template"* ile açılan yeni projeler CI iş akışını hazır devralır.  
> ⚠️ **Yeni Projede Zorunlu İlk 2 Adım:**
> 1. **CODEOWNERS'ı Güncelle:** `.github/CODEOWNERS` içindeki `@cigdemavci` kullanıcısını kendi deponuzda **yazma/yönetici yetkisine sahip** danışman/sorumlu GitHub kullanıcı ad(lar)ıyla güncelleyin (tek komut: `./scripts/bootstrap.sh --owner "@danisman @lider"`).
> 2. **Ruleset / Branch Protection'ı Aç:** `main` dalı için `docs/ci/org-ruleset-main.json` kural setini uygulayın (`./scripts/bootstrap.sh --apply-ruleset` veya Organization Rulesets); aksi halde CI kırmızı olsa bile merge engellenmez.

---

## İçindekiler

| Bileşen | Dosya / Klasör | Amacı |
| :--- | :--- | :--- |
| **Ortak Agent Bağlamı** | `AGENTS.md` | Tüm agent araçları için tek kaynak kurallar, yasak kalıplar ve durdurma kriterleri |
| **Araç Adaptörleri** | `GEMINI.md` *(Ek E)*, `CLAUDE.md` *(Ek C)*, `.codex/config.toml` *(Ek D)* | Antigravity, Claude Code (`sandbox.enabled: true`) ve OpenAI Codex CLI (`workspace-write`, ağ kapalı) yapılandırmaları |
| **Yerel Güvenlik Hook'ları** | `.agents/hooks.json` (`run_command` dahil), `.claude/settings.json`, `.githooks/prepare-commit-msg` | Kilitli test dizinlerini ve `.env`/`secrets/**` erişimini yerelde engeller (Linux/macOS, fail-closed); isteğe bağlı köken trailer'ı ekler |
| **Bağlayıcı CI Kapıları** | `docs/ci/assurance-gates.yml` → `.github/workflows/assurance-gates.yml` | Dosya & **secret içerik taraması (`scan_secret_content.py`)**, **Risk–Kapı (`classify_risk.py` + JSON artifact)**, **Test-Diff kilidi (`check_test_lock.py`, `D1`)**, **Diff Mutation Testi (`run_diff_mutation.py`, `Sn2/D2`)**, **Anti-Slopsquatting (`check_dependencies.py`)**, **Köken & Farklı Aile (`verify_provenance_trailer.py`, `D4`)**, **Commit Sırası (`check_commit_order.py`, `D3`)** ve **14g Kümülatif Sürüklenme** |
| **Zamanlanmış Denetimler** | `docs/ci/scheduled-audits.yml`, `docs/metrics/classifier-audit.csv` | Haftalık kümülatif sürüklenme + aylık düşük riskli PR sınıflandırıcı yanlış-negatif (FN) örneklem denetimi (v3.4) |
| **Kurulum Kontrolü** | `.github/workflows/setup-check.yml`, `scripts/check_setup.py` | Dal koruması / zorunlu kontrol / CODEOWNERS eksikse **"⚙️ Kurulum Eksik"** issue'su açar ve kırmızıya düşer; düzelince kapatır (ADR-003) |
| **Stokastik `pass^k` Eval** | `scripts/run_pass_k_eval.py`, `evals/` | 10 çekirdek görev × `k` tekrar ile `pass@1`, `pass@k`, `pass^k` ve baseline regresyon kapısı (Bölüm 4) |
| **Ek H Çapraz Doğrulama & Deney** | `docs/ci/cross-family-critic.yml`, `scripts/analyze_appendix_h.py`, `experiments/appendix_h/` | Salt-okunur farklı aile eleştirmen iş akışı + 3 kollu ampirik deney protokolü (Wilson %95 CI, Cohen's $h$, güç hesabı) |
| **EGS-CC / ECSS Uzay Alan Profili** | `profiles/egs-cc-ecss/`, `docs/adr/ADR-002-egs-cc-ecss-alignment.md`, `docs/policy/ecss-tailoring.md`, `scripts/check_egs_cc_gates.py`, `experiments/egs_cc_procedures/` | İsteğe bağlı uydu yer segmenti profili: ECSS Kat. A–D, katmanlı mimari AST kontrolü, servis sözleşmesi uyumluluğu, telekomut ön/son koşul + simülatör kapısı ve NOS3+cFS+YAMCS Q1 deney protokolü |
| **Köken & Baseline Ölçümü** | `scripts/collect_sdlc_metrics.py` | Köken etiketine göre öncü (diff, spec'siz oran) ve geride kalan (revert, 7g rework) dönem metrikleri (Bölüm 6) |
| **Denetim Sahipliği & Politikalar** | `.github/CODEOWNERS`, `.github/allowed-packages.txt`, `docs/policy/excluded-mutants.md` | CI, hook, politika, onaylı paket listesi ve insan onaylı dışlanan mutant kaydını lab sorumlusuna bağlar |
| **PR ve Karar Şablonları** | `.github/PULL_REQUEST_TEMPLATE.md`, `docs/templates/` | Spec, Explainable ADR, Yüksek Risk GSN & Defeater kaydı ve Davranışsal Yetkinlik Rubriği |
| **Tek Komut Kurulum & Benimseme** | `scripts/bootstrap.sh`, `docs/adoption-guide.md`, `docs/ci/org-ruleset-main.json` | Tek seferlik kurulum otomasyonu (`--dry-run`, `--owner`, `--mode reusable`, `--apply-ruleset`) ve GitHub Organization Ruleset şablonu |
| **Kontrol Düzlemi & Mimari** | `docs/ci/reusable-assurance-gates.yml`, `docs/ci/caller-assurance-gates.yml`, `docs/architecture/agent-sdlc-framework.md` | Kopyalama kaymasını önleyen merkezi Reusable Workflow (`workflow_call`, `@v1`) ve 7 katmanlı mimari + dağıtık sistem görünümü |
| **5 Adımlı Kurulum Testi** | `docs/setup-smoke-test.md` | Yerel hook + CI kilidinin gerçekten çalıştığını doğrulayan tekrarlanabilir test |

---

## Yeni Proje Başlatma (İlk 30 Gün Disiplini)

1. GitHub'da **"Use this template"** ile yeni proje deponuzu oluşturun ve klonlayın.
2. **Tek komut kurulum (`scripts/bootstrap.sh`)** ile bağlayıcı CI iş akışını, `CODEOWNERS` sahiplerini ve `.githooks` köken kancasını etkinleştirin (tam detaylar: [`docs/adoption-guide.md`](docs/adoption-guide.md)):
   ```bash
   ./scripts/bootstrap.sh --owner "@cigdemavci @takim-lideri" --with-optional-workflows
   ```
   *(Kontrol düzlemi ayrımı için `--mode reusable` kullanabilirsiniz.)*
3. **GitHub Branch Protection / Ruleset ayarını açın** (`main` dalı için — tek komutla `./scripts/bootstrap.sh --apply-ruleset` veya Organizasyon düzeyinde `docs/ci/org-ruleset-main.json`):
   - *Require a pull request before merging*
   - *Require review from Code Owners* (`CODEOWNERS` tek başına bağlayıcı değildir)
   - *Require status checks to pass* → `Deterministik CI, Risk Sınıflandırma ve Test Kilidi`, `Risk Düzeyine Göre Onay Kapısı`, `Statik Analiz (ruff + semgrep)` (SPEC-001 K6/K7)
   - **Meşru kilitli test güncelleme yolu (Bypass List):** Kilitli test dizini değiştiğinde CI her zaman kırmızıya düşer (etiketle kilit açma bilerek kapalıdır). Gereksinim gerçekten değiştiğinde kilitli testi güncelleyebilmek için GitHub Ruleset **Bypass list** içine yalnızca lab sorumlusunu/danışmanı (asla öğrenciyi veya agent'ı değil) ekleyin; kilitli test PR'ı CODEOWNERS incelemesinden sonra sorumlu tarafından bypass ile birleştirilir.
   - **Güvence kapısı sertleştirmesi ([SPEC-001](docs/specs/SPEC-001-assurance-gate-hardening.md)):** PR'larda kapı script'leri, ADR eşiği, dışlanan mutantlar ve paket izin listesi **base commit'ten** okunur (kapı değişikliği birleştikten sonraki PR'da etkili olur). Kilitli testler ayrıca base sürümleriyle izole koşulur (`scripts/run_locked_tests_isolated.py`). Onay sayısı risk düzeyine göre `scripts/check_approvals.py` + `.github/approval-policy.json` ile zorlanır — **Yüksek risk için ikinci bir onaylayıcıyı (security grubu) politikaya ekleyin.** Köken zorunluluğu ve Yüksek riskte imza kontrolü `assurance-gates.yml` içindeki `ISE_REQUIRE_PROVENANCE` / `ISE_REQUIRE_SIGNED_HIGH` anahtarlarıyla açılır (varsayılan `"false"`).
   - **Not (Beyan, İmza ve Geçiş Süreci — v3.4):** `D1` (`check_test_lock.py`), `D2` (`run_diff_mutation.py` + `docs/adr/ADR-001-mutation-threshold.md` + `docs/policy/excluded-mutants.md`), `D3` (`check_commit_order.py`) ve `D4` (`verify_provenance_trailer.py`) deterministik kontrol edilir. `.githooks/prepare-commit-msg` (ortam değişkenli trailer) ve imzasız CI kontrolü **ilk 30 gün için geçiş çözümüdür** (geliştirici beyanıdır); tam kriptografik köken kanıtı için Sigstore `gitsign` kurup CI'da `--require-signed` etkinleştirin. Ayrıca kriptografik imza **kaydı kimin attığını ve sonradan değişmediğini kanıtlar, içindeki beyanın doğruluğunu kanıtlamaz** (harness güvenilirliği ve insan/CODEOWNERS incelemesi esastır).
4. **Yerel testleri ve kurulum testini çalıştırın:**
   ```bash
   python3 -m unittest discover -s tests -v   # 118/118 OK
   ```
   Ardından `docs/setup-smoke-test.md` içindeki 5 adımlı doğrulamayı yapın.
5. **2–3. Hafta & Araştırma Komutları:**
   ```bash
   # İsteğe bağlı git köken trailer hook'unu etkinleştir
   git config core.hooksPath .githooks

   # Bölüm 2 / 7 (Sn2): Diff tabanlı AST mutation testi (ADR-001 eşiği)
   python3 scripts/run_diff_mutation.py --files src/example_module.py --threshold-adr docs/adr/ADR-001-mutation-threshold.md

   # İsteğe bağlı EGS-CC / ECSS yer segmenti alan kapıları (ADR-002)
   python3 scripts/check_egs_cc_gates.py --base main --head HEAD

   # Bölüm 4: pass^5 stokastik değerlendirme ve baseline regresyon kontrolü
   python3 scripts/run_pass_k_eval.py --suite evals/sample_tasks.json --k 5 --baseline evals/baseline_report.json

   # Bölüm 4 (Lab 4 demo): simüle edilmiş stokastik agent — pass@1 ≈ %84, pass^5 ≈ %51 (API anahtarı gerekmez)
   python3 scripts/run_pass_k_eval.py --suite evals/stochastic_tasks.json --k 5 --model-id sim-demo

   # Bölüm 6: Dönemlik öncü + geride kalan SDLC metrik raporu
   python3 scripts/collect_sdlc_metrics.py --since "90 days ago"

   # Ek H: 3 kollu çapraz doğrulama ampirik analizi & örneklem büyüklüğü hesabı
   python3 scripts/analyze_appendix_h.py --plan-sample-size --p-control 0.50 --p-treatment 0.70
   python3 scripts/analyze_appendix_h.py --results experiments/appendix_h/sample_results.json
   ```

---

## İlgili Kaynaklar
- **Öğrenci Başlangıç ve Kullanım Rehberi + 5 Haftalık Lab Paketi (TR / EN):** https://github.com/cigdemavci/ise-lab-handbook
- **SDLC Güvence Demonstrator'ı:** https://cigdemavci.github.io/agent-sdlc-assurance-demonstrator/
- **Canlı Altyapı Demonstrator'ı:** https://cigdemavci.github.io/ise-infrastructure-demo/
- **Research Lab Flagship Demonstrator:** https://cigdemavci.github.io/research-lab-demo/


## Integrated Engineering Operations — v4.0 proposal (not released)

- [SPEC-OPS-001: Integrated Delivery & Operational Assurance](docs/specs/SPEC-OPS-001-integrated-delivery.md) — requirements, acceptance tests and staged implementation plan; workflow changes not activated.
- [CR-OPS-001 change record](docs/changes/CR-OPS-001-v4.0-proposal.md) — baseline-to-target delta, traceability and open verification.
- [Operations Process Catalogue PR #18](https://github.com/cigdemavci/processes/pull/18) · [Integrated Ops R&D Report v1.0](https://github.com/cigdemavci/intelligent-sdlc/blob/main/docs/research/ISE_Lab_Integrated_Ops_RD_Report_v1.0.md)
