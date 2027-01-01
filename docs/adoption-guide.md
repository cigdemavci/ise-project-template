# Proje Benimseme ve Operasyon Kılavuzu (`Adoption Guide`)

Bu belge, `cigdemavci/ise-project-template` güvence altyapısının yeni bir öğrenci veya araştırma projesinde **sıfır sessiz açık** bırakmadan nasıl kurulacağını, günlük geliştirmede nasıl kullanılacağını ve çoklu proje / laboratuvar ölçeğinde **kontrol düzlemi ayrımı (Reusable Workflow + Organization Ruleset)** ile nasıl yönetileceğini özetler.

> **Birleştirme kararı** · Yerel kontroller erken uyarı verir. GitHub yalnızca etkin korumanın zorunlu kıldığı kontrolleri birleştirme koşulu olarak uygular. [Kontrol tablosunu](#zorunlu-kontroller) kurulumdan önce gözden geçirin.

---

## 1. Tek Seferlik Kurulum (Proje Sorumlusu — 2 Dakika)

### Seçenek A (Önerilen): `scripts/bootstrap.sh` ile Tek Komut Kurulum

```bash
# 1) Tarayıcıda "Use this template" ile yeni deponuzu açın ve klonlayın:
#    https://github.com/cigdemavci/ise-project-template/generate
git clone https://github.com/<org-veya-kullanici>/<proje-adi>.git
cd <proje-adi>

# 2) Önce kuru çalıştırma (dry-run) ile yapılacak adımları görün:
./scripts/bootstrap.sh --owner "@cigdemavci @takim-lideri" --with-optional-workflows --dry-run

# 3) Kurulumu uygulayın (workflow kopyalama + CODEOWNERS + .githooks + unittest):
./scripts/bootstrap.sh --owner "@cigdemavci @takim-lideri" --with-optional-workflows

# 4) Main dalına gönderin (token'da workflow izni yoksa önce: gh auth refresh -s workflow):
git add .github/workflows/ .github/CODEOWNERS
git commit -m "chore(ci): enable binding assurance gates and CODEOWNERS"
git push origin main

# 5) GitHub Ruleset'i otomatik uygulayın (veya Organization Ruleset kullanın — bkz. Bölüm 6):
./scripts/bootstrap.sh --apply-ruleset --skip-tests
```

### Seçenek B: Elle Kurulum Kontrol Tablosu

Örnek JSON dosyasının kapsadığı ilk kontrolü kurduktan sonra [üç hedefi ayrı ayrı doğrulayın](#zorunlu-kontroller).

| Adım | Ne Yapılır | Yapılmazsa Ne Olur? |
| :---: | :--- | :--- |
| **1** | **"Use this template"** ile yeni depo açılır | — |
| **2** | `docs/ci/assurance-gates.yml` (veya kontrol düzlemi için `docs/ci/caller-assurance-gates.yml`) `.github/workflows/assurance-gates.yml` olarak kopyalanır | **Hiçbir CI kapısı çalışmaz.** Şablonda workflow'lar bilerek `docs/ci/` altında tutulur. |
| **3** | `.github/CODEOWNERS` içindeki kullanıcı adları bu repoda yazma yetkisi olan sorumlu/danışmanla güncellenir | Kritik dosyalara (`scripts/`, `tests/contract/`, `.github/`, `profiles/`) onay verecek Code Owner bulunmaz. |
| **4** | `main` için **Ruleset / Branch Protection** açılır (`docs/ci/org-ruleset-main.json`): PR zorunlu, Code Owners onayı zorunlu, `Deterministik CI, Risk Sınıflandırma ve Test Kilidi` zorunlu | CI kırmızı olsa bile merge yapılabilir. **CI'ı bağlayıcı yapan adım budur.** |
| **5** | Ruleset **bypass** listesine **yalnızca danışman / depo sorumlusu** eklenir | Gereksinim değiştiğinde kilitli testi meşru yoldan güncellemenin kontrollü yolu kalmaz. |
| **6** | *(İsteğe bağlı)* `cross-family-critic.yml` ve `scheduled-audits.yml` dosyaları da `.github/workflows/` altına kopyalanır | Farklı model ailesi eleştirmeni (`Sn4`) ve haftalık/aylık sürüklenme/sınıflandırıcı denetimleri çalışmaz. |
| **7** | `python3 -m unittest discover -s tests -v` ve `docs/setup-smoke-test.md` içindeki 5 adımlı doğrulama çalıştırılır | Yerel hook'ların ve CI kilidinin bu makinede gerçekten çalıştığı doğrulanmamış olur. |

---

## 2. Her Geliştiricinin Bilgisayarında Tek Seferlik Kurulum

1. Köken trailer git hook'unu etkinleştirin:
   ```bash
   git config core.hooksPath .githooks
   ```
2. Kullandığınız AI coding aracı repodaki kuralları otomatik okur:

| Araç | Okuduğu Dosyalar | Yerel Koruma (Hızlı Geri Bildirim) |
| :--- | :--- | :--- |
| **Claude Code** *(Ek C)* | `CLAUDE.md` → `AGENTS.md`, `.claude/settings.json` | Kilitli testlere yazmayı engelleyen `protect-tests.sh` (Linux/macOS, fail-closed), `.env` okuma ve `curl` yasağı, sandbox |
| **OpenAI Codex** *(Ek D)* | `AGENTS.md`, `.codex/config.toml` | `workspace-write` sandbox (ağ kapalı), onay modu (*klasör "trusted" işaretlendikten sonra yüklenir*) |
| **Google Antigravity** *(Ek E)* | `GEMINI.md` → `AGENTS.md`, `.agents/hooks.json` | `guard_pre_tool.py` (`write`/`read`/kabuk zincirleme ve `sed -i` engeli, Python 3.9+ uyumlu) |
| **Cursor / GitHub Copilot** *(Ek F–G)* | `AGENTS.md` | Yalnızca talimat katmanı; yerel engel yoktur, bağlayıcı koruma tamamen CI'dadır. |

---

## 3. Günlük İş Akışı: Bir Değişikliğin Yolculuğu

1. **Spec:** İş önce `docs/templates/spec-template.md` yapısıyla kabul kriterleriyle tanımlanır. Spec yoksa agent durur (`AGENTS.md` Durdurma Kriteri 1).
2. **Dal ve Temiz Oturum:** Her görev için yeni dal (`git checkout -b feat/...`) ve yeni/temiz agent oturumu açılır.
3. **Yüksek Riskli İşler (`src/auth/`, `src/payments/`, `migrations/`, CI, hook, politika, `profiles/`):**
   - Önce **Plan Modu** + insan onayı.
   - **Testler koddan önce ayrı bir commit'te yazılır** — CI bunu topolojik sırayla (`--topo-order`) doğrular (`D3`).
4. **Köken Trailer'lı Commit (Bölüm 6):**
   ```bash
   ISE_PROVENANCE=ai-assisted \
   ISE_AGENT_HARNESS="claude-code@2.x" \
   ISE_MODEL_ID="anthropic/claude" \
   ISE_SPEC_REF="SPEC-003" \
   ISE_VERIFICATION="human-negative-tests; critic=google/gemini" \
   git commit -m "feat: implement ..."
   ```
5. **PR Açma:** `.github/PULL_REQUEST_TEMPLATE.md` otomatik yüklenir. Risk beklentisi, köken etiketi, kullanılan araç/model, anlama borcu onayları ve yüksek riskte GSN + `D1–D5` doldurulur. PR açıklaması sonradan güncellenirse CI `edited` olayıyla otomatik yeniden koşar.

---

## 4. CI Kapılarında Ne Çalışır? (`assurance-gates.yml`)

PR açıldığında, yeni commit geldiğinde ve PR gövdesi düzenlendiğinde tek bir zorunlu kontrol (`Deterministik CI, Risk Sınıflandırma ve Test Kilidi`) tüm kapıları sırayla çalıştırır ve toplayıcı adım bir tek ihlalde bile CI'ı kırmızı yapar:

1. **Risk Sınıflandırması (`classify_risk.py`):** Dosya yolları + anlamsal yükselticiler (ağ/PII/lockfile/yönetişim dosyaları) → `LOW` / `MEDIUM` / `HIGH`.
2. **Gizli Anahtar Taraması (`scan_secret_content.py` + `git ls-files`):** `.env`, `secrets/` ve koda gömülü API anahtarı/token desenleri.
3. **Test-Diff Kilidi (`check_test_lock.py` · `D1`):** `tests/contract/`, `tests/regression/`, `tests/negative/` değişikliği (`--no-renames` dahil) ve `tests/unit/` içinden `assert` silme / `skip` ekleme girişimleri.
4. **Bağımlılık ve Anti-Slopsquatting (`check_dependencies.py`):** Yeni paketler `.github/allowed-packages.txt` ve PyPI varlık kontrolünden geçer.
5. **Köken & Farklı Model Ailesi (`verify_provenance_trailer.py` · `D4`):** AI-destekli PR'larda `Model-ID` trailer'ı ve farklı aile eleştirmen doğrulaması.
6. **Diff Tabanlı Mutation Testi (`run_diff_mutation.py` · `Sn2`/`D2`):** Orta ve yüksek riskte ADR-001 eşiği (`>= %80`); eşdeğer mutantlar yalnızca `CODEOWNERS` korumalı `docs/policy/excluded-mutants.md` ile dışlanabilir.
7. **Commit Sırası (`check_commit_order.py` · `D3`):** Yüksek riskte `--topo-order` ile önce test, sonra kaynak kodu zorunluluğu.
8. **Kümülatif Sürüklenme (`check_cumulative_drift.py`):** 14 günde `>%35` AI sürüklenme telemetrisi (haftalık zamanlanmış denetimde otomatik issue açar).
9. *(İsteğe bağlı — EGS-CC/ECSS profili)* **`check_egs_cc_gates.py` (ADR-002):** Kat. A agent engeli, katmanlı mimari AST uyumu, servis sözleşmesi geriye uyumluluğu ve telekomut ön/son koşul + simülatör doğrulaması.

---

## 5. Kopyalama Kaymasını Önleme: Kontrol Düzlemini Ayırma (`Reusable Workflow`)

GitHub'daki *"Use this template"* işlemi **tek seferlik kopyadır**: şablonda bir kapı veya güvenlik açığı düzeltildiğinde daha önce kopyalanmış öğrenci projeleri bu yamayı otomatik almaz.

Bunu önlemek ve *"doğrulayıcı, doğruladığı değişiklikten gelmez"* mimari ilkesini uygulamak için **Kontrol Düzlemi Ayrımı** kullanılır:

1. Merkezi bir kontrol düzlemi reposu (`cigdemavci/ise-gates` veya doğrudan `cigdemavci/ise-project-template`) içine [`docs/ci/reusable-assurance-gates.yml`](ci/reusable-assurance-gates.yml) dosyası `.github/workflows/reusable-assurance-gates.yml` olarak yerleştirilir ve sürüm etiketiyle (`git tag v1 && git push origin v1`) kilitlenir.
2. Her öğrenci/araştırma projesi bootstrap'i `--mode reusable` ile çalıştırır:
   ```bash
   ./scripts/bootstrap.sh --mode reusable --owner "@cigdemavci @ogrenci"
   ```
3. Proje deposundaki `.github/workflows/assurance-gates.yml` yalnızca ~12 satırlık [`caller-assurance-gates.yml`](ci/caller-assurance-gates.yml) çağırıcısını içerir. CI koştuğunda hedef PR kodunu çalışma dizinine, **güvenilir doğrulayıcı betikleri ise ayrı olarak `.ise-control-plane/` altına** çeker. Böylece bir PR kendi `scripts/` dosyalarını değiştirse bile doğrulama kapılarını atlatamaz.

---

## Zorunlu kontroller

[SPEC-001](specs/SPEC-001-assurance-gate-hardening.md) için amaç, standart kurulumda (standalone) üç kontrolün de birleşmeyi korumasıdır. Aşağıdaki karşılaştırma 1 Ocak 2027 tarihinde şablonun `34f3c3c` sürümüne ve [etkin kural kaydına](https://github.com/cigdemavci/ise-project-template/rules/28847935) göre yapılmıştır. Yeni projenin kuralları farklı olabilir.

| Standalone kontrol adı | Hedef | [Paketli kural dosyası](ci/org-ruleset-main.json) | Şablonun etkin `main` kuralı |
|---|---|---|---|
| `Deterministik CI, Risk Sınıflandırma ve Test Kilidi` | Zorunlu | Zorunlu | Zorunlu |
| `Risk Düzeyine Göre Onay Kapısı` | Zorunlu | Listelenmiyor | Listelenmiyor |
| `Statik Analiz (ruff + semgrep)` | Zorunlu | Listelenmiyor | Listelenmiyor |

**Kontrol adımları**

1. Bir deneme PR'ında çalışan kontrollerin tam adlarını kaydedin. [Onay kapısını](../.github/workflows/approval-gate.yml) ve statik analizi ayrı ayrı kontrol edin. Reusable modda çağıran işin ön eki veya farklı bir iş listesi olabilir.
2. Depo sorumlusu, hedef dal için etkin Rulesets ve klasik Branch Protection kayıtlarını birlikte inceler. PR ve CODEOWNERS onayını ayrıca doğrular. [Kurulum betiğinin](../scripts/check_setup.py) kontrol adı uyarısı bu sürümde yalnızca ilk adı denetler.
3. Tarihi, proje sürümünü, PR'ı, her kontrolün zorunluluk durumunu ve inceleyeni kaydedin. Erişilemeyen ayara “doğrulanamadı” yazın. Yetkili bir deneme projesinde eksik veya başarısız bir zorunlu kontrolün birleştirmeyi engellediğini gözlemleyin. Deneme PR'ını birleştirmeyin.

**Sonuç** · [PR #46’nın incelenen sürümünde](https://github.com/cigdemavci/ise-project-template/commit/6939b447d25b68f2e179f1a288e6b4a9c96cdd87/checks) üç ad da görülüyor. Etkin kural yalnızca ilkini listeliyor. Bu incelemede kural değişmedi ve olumsuz birleştirme deneyi yapılmadı. Eksik iki kontrol, depo sahibinin kararı ve tekrar doğrulama bekliyor.

**English** · The standalone target requires all three checks above. The sample JSON and the template’s observed main ruleset required only the first on 1 January 2027. Match the actual PR check names to the effective protections on your branch, especially in reusable mode. Record unverifiable settings separately. A repository owner must review any gap and verify blocking behaviour in a disposable project.

---

## 6. Öğrenci Repolarında Kural Kapatmayı Önleme: GitHub Organization Ruleset

Öğrenci kendi kişisel hesabında açtığı repoda **Admin** olduğu için Branch Protection / Ruleset'i tek tıkla kapatabilir. Ders ve araştırma projelerinde kesin bağlayıcılık için:

1. Projeleri kişisel hesaplar yerine bir **GitHub Organization** (ör. `tobb-etu-ise-lab`) altında açın.
2. Öğrencilere `Write` (veya `Maintain`) rolü verin; `Admin` / `Organization Owner` yetkisi yalnızca ders/lab sorumlusunda kalsın.
3. [Kural dosyasını](ci/org-ruleset-main.json) başlangıç örneği olarak inceleyin. Kuruluş yöneticisi hedef depoları, dal desenlerini, istisna yetkilerini ve zorunlu kontrol adlarını doğrulayıp onaylı kuralları uygular. Her projenin `main` dalını ayrıca kontrol edin.

---

## 7. Şablon Deposunun Kendisinde Canlı CI & Kontrol Düzlemi (`@v1`)

Şablonda [standalone iş akışı](../.github/workflows/assurance-gates.yml) ve [yeniden kullanılabilen iş akışı](../.github/workflows/reusable-assurance-gates.yml) bulunur. Hedef projede çalışan sürümü ve geçerli kuralları ayrıca doğrulayın.

Yeni bir kontrol düzlemi sürümü (ör. `v2`) yayımlarken veya farklı bir `ise-gates` kontrol düzlemi reposuna taşırken aynı iş akışını etkinleştirmek için:

```bash
# Terminalde (token'da workflow izni yoksa bir kez):
gh auth refresh -s workflow
mkdir -p .github/workflows
cp docs/ci/assurance-gates.yml .github/workflows/assurance-gates.yml
cp docs/ci/reusable-assurance-gates.yml .github/workflows/reusable-assurance-gates.yml
git add .github/workflows/
git commit -m "chore(ci): update self-assurance and reusable control-plane workflows"
git push origin main
git tag -a v1 -m "Release control-plane assurance gates v1"
git push origin v1
```
