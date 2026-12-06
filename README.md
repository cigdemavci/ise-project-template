# ISE Project Template — Agent-Assisted SDLC & Assurance Infrastructure

**Dr. Çiğdem Avcı Research Lab** · *Intelligent Software Engineering Infrastructure*

Bu şablon depo, laboratuvar altındaki tüm öğrenci ve araştırma projeleri (**Explainable Architecture**, **Quantum Reliability**, **Gossip Protocols**, **Hybrid Quantum-Classical Optimization**) için ortak **Agent Destekli SDLC Güvence Altyapısını** tek tıkla hazır sunar.

> **Temel İlke:** Projeler bilimsel olarak bağımsız, teknolojik ve metodolojik olarak birbirini tamamlayıcıdır. **Yerel kontrol hızlıdır; bağlayıcı karar CI'dadır.**

> ⚠️ **Zorunlu İlk 2 Adım ("Use this template" Sonrası — Bunlar Yapılmazsa CI ve Onay Kilidi Çalışmaz!):**
> 1. **CI Workflow'unu Aktifleştir:** `docs/ci/assurance-gates.yml` dosyasını `.github/workflows/assurance-gates.yml` olarak kopyalayıp `main` dalına ekleyin. Bu kopyalama yapılmadan GitHub Actions üzerinde bağlayıcı CI kapısı çalışmaz ve Branch Protection'da zorunlu kontrol görünmez.
> 2. **CODEOWNERS'ı Güncelle:** `.github/CODEOWNERS` dosyasındaki `@cigdemavci` kullanıcısını kendi deponuzda **yazma/yönetici yetkisine sahip** danışman/sorumlu GitHub kullanıcı ad(lar)ıyla güncelleyin; aksi halde *Require review from Code Owners* kuralı uygulanamaz.

---

## İçindekiler

| Bileşen | Dosya / Klasör | Amacı |
| :--- | :--- | :--- |
| **Ortak Agent Bağlamı** | `AGENTS.md` | Tüm agent araçları için tek kaynak kurallar, yasak kalıplar ve durdurma kriterleri |
| **Araç Adaptörleri** | `GEMINI.md`, `CLAUDE.md` | Google Antigravity ve Claude Code'a özgü ince bağlam katmanı |
| **Yerel Güvenlik Hook'ları** | `.agents/hooks.json`, `.claude/settings.json` | Kilitli test dizinlerini ve `.env`/`secrets/**` okumalarını yerelde anında engeller (fail-closed) |
| **Bağlayıcı CI Kapıları** | `docs/ci/assurance-gates.yml` → `.github/workflows/assurance-gates.yml` | Gizli dosya kontrolü, test koşumu, otomatik **Risk–Kapı + Yüksek Risk Spec/GSN kontrolü** (`scripts/classify_risk.py`) ve **Test-Diff kilidi** (`scripts/check_test_lock.py`, `--no-renames` dahil) |
| **Denetim Sahipliği** | `.github/CODEOWNERS` | CI, hook, politika dosyaları ve kilitli testleri güvenlik/lab sorumlusuna bağlar |
| **PR ve Karar Şablonları** | `.github/PULL_REQUEST_TEMPLATE.md`, `docs/templates/` | Spec, Explainable ADR, Yüksek Risk GSN & Defeater kaydı ve Davranışsal Yetkinlik Rubriği |
| **5 Adımlı Kurulum Testi** | `docs/setup-smoke-test.md` | Yerel hook + CI kilidinin gerçekten çalıştığını doğrulayan tekrarlanabilir test |

---

## Yeni Proje Başlatma (İlk 30 Gün Disiplini)

1. GitHub'da **"Use this template"** ile yeni proje deponuzu oluşturun.
2. `docs/ci/assurance-gates.yml` dosyasını **`.github/workflows/assurance-gates.yml`** konumuna kopyalayın ve `.github/CODEOWNERS` içindeki sorumlu GitHub kullanıcı adlarını kendi deponuza göre güncelleyin.
3. **GitHub Branch Protection / Ruleset ayarını açın** (`main` dalı için):
   - *Require a pull request before merging*
   - *Require review from Code Owners* (`CODEOWNERS` tek başına bağlayıcı değildir)
   - *Require status checks to pass* → `Deterministik CI, Risk Sınıflandırma ve Test Kilidi`
   - **Meşru kilitli test güncelleme yolu (Bypass List):** Kilitli test dizini değiştiğinde CI her zaman kırmızıya düşer (etiketle kilit açma bilerek kapalıdır). Gereksinim gerçekten değiştiğinde kilitli testi güncelleyebilmek için GitHub Ruleset **Bypass list** içine yalnızca lab sorumlusunu/danışmanı (asla öğrenciyi veya agent'ı değil) ekleyin; kilitli test PR'ı CODEOWNERS incelemesinden sonra sorumlu tarafından bypass ile birleştirilir.
   - **Not (Beyan vs. Kanıt):** Yüksek riskli PR gövde kapısı (`--enforce-high-risk`), Spec/ADR referansının ve `D1–D5` kontrol listesinin eksiksiz doldurulmasını zorlar; yalnızca `D1` test-diff kilidiyle deterministik doğrulanır. Kılavuzdaki *"imzasız beyan kanıt değildir"* ilkesi gereği `D2–D5` maddelerinin gerçek kanıtı insan/CODEOWNERS incelemesiyle doğrulanır.
4. **Yerel testleri ve kurulum testini çalıştırın:**
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Ardından `docs/setup-smoke-test.md` içindeki 5 adımlı doğrulamayı yapın.
5. **İlk özelliğe başlamadan önce** `docs/templates/spec-template.md` ile kabul kriterlerini ve sınır koşullarını belirleyin; kilitli sözleşme/negatif testleri koddan önce `tests/contract/` ve `tests/negative/` altına yazın.

---

## İlgili Kaynaklar
- **Öğrenci Başlangıç ve Kullanım Rehberi (TR / EN):** https://github.com/cigdemavci/ise-lab-handbook
- **SDLC Güvence Demonstrator'ı:** https://cigdemavci.github.io/agent-sdlc-assurance-demonstrator/
- **Canlı Altyapı Demonstrator'ı:** https://cigdemavci.github.io/ise-infrastructure-demonstrator/
- **Research Lab Flagship Demonstrator:** https://cigdemavci.github.io/research-lab-demonstrator/
