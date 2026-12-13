# SPEC-004 — Native Git & GitHub SPR (Software Problem Report) ve Bugfix Takip Sistemi

- **Durum:** Taslak (İnsan Onayı Bekliyor)
- **Hedef Depo:** `ise-project-template` (laboratuvar geneli yeniden kullanılabilir şablon)
- **İlişkili Kurallar:** `SCM-02` (İmza–Köken–Onay Ayrımı), `SCM-04` (Native GitHub Onay Akışı), `SCM-05` (`PASS_VACUOUS` Önleme), `D1/D3/D4` Güvence Kapıları
- **Yazar:** Antigravity AI Agent (Gemini) · *Assisted-for: Dr. Çiğdem Avcı*

---

## 1. Amaç ve Kapsam

Harici hata takip araçlarına (Jira, Linear vb.) veya depoda canlı durumun ikinci bir kopyasını tutan manuel Markdown kayıtlarına (`SCM-04` ihlali) başvurmadan, **yalnızca Git ve GitHub'ın yerleşik (native) özellikleriyle** uçtan uca, denetlenebilir bir **SPR (Software Problem Report) & Bugfix Takip Sistemi** kurmak.

Bu tasarım laboratuvar altındaki tüm araştırma, ders ve altyapı depolarında (`ai-native-os`, `privacy-preserving-grading`, `ise-lab-handbook`, `ise-project-template`, `agentic-pattern-library` vb.) sıfır üçüncü parti bağımlılıkla çalışır.

---

## 2. Native Git + GitHub Mimari Bileşenleri

### 2.1. GitHub Native Katmanı (Yaşam Döngüsü ve İzlenebilirlik)
1. **Yapılandırılmış SPR Issue Formu (`.github/ISSUE_TEMPLATE/spr-bugfix.yml` + `config.yml`):**
   - Yeni hata / problem raporu açılırken zorunlu alanları (bileşen, commit/tag sürümü, `S1–S4` kritiklik, bulgu kaynağı, tekrar üretme adımları, beklenen/gerçekleşen davranış, kök neden hipotezi, doğrulama/regresyon testi kriteri) standartlaştırır.
   - Açılan her SPR'ye otomatik `spr` ve `spr:triage` etiketlerini ekler.
2. **Standart Native Etiket Taksonomisi (`.github/spr-labels.json`):**
   - **Tür:** `spr`
   - **Kritiklik (Severity):** `sev:s1-blocker`, `sev:s2-high`, `sev:s3-medium`, `sev:s4-low`
   - **Durum Makinesi (Lifecycle):** `spr:triage` → `spr:confirmed` → `spr:in-progress` → `spr:awaiting-verification` → `spr:verified`
   - **Kaynak / Sınıf:** `spr:regression`, `spr:d4-audit`
   - `scripts/setup_spr_labels.py` ile herhangi bir depoya tek komutla (`gh label create --force`) uygulanır.
3. **Bugfix PR Şablonu ve Otomatik Kapatma (`.github/PULL_REQUEST_TEMPLATE/spr-bugfix.md`):**
   - GitHub'ın yerleşik kapatma anahtar kelimelerini (`Fixes #<SPR>`, `Closes #<SPR>`, `Resolves #<SPR>`) zorunlu kılar; PR `main`'e birleştirildiğinde ilgili SPR Issue otomatik kapanır ve PR–Issue çift yönlü bağlanır.
4. **Milestones / GitHub Projects:**
   - Sürüm / dönem bazlı SPR toplulaştırması (`v0.2-bugfix`, `G3-Hardening` vb.) GitHub Milestones veya Projects görünümleriyle yapılır; ikinci bir takip tablosu tutulmaz.

### 2.2. Git Native Katmanı (Değişmez Tarihçe, Sorgulama ve Kök Neden)
1. **Commit Mesajı Şablonu ve Native Git Trailer'ları (`profiles/git/spr-commit-template.txt`):**
   - `git config commit.template profiles/git/spr-commit-template.txt`
   - Standart trailer'lar (`git interpret-trailers` uyumlu):
     - `SPR-ID: #<issue-no>`
     - `Fixes: #<issue-no>`
     - `Root-Cause: <kısa kök neden özeti>`
     - `Regression-Test: <eklenen/güncellenen test yolu>`
2. **Değişmez Doğrulama Notları (`git notes --ref=spr`):**
   - Bir fix commit'i `main`'e girdikten sonra commit SHA'sını değiştirmeden bağımsız doğrulama kanıtı eklemek için kullanılır:
     ```bash
     git notes --ref=spr add -m "Verified-SPR: #42 | Verifier: @cigdemavci | Test: pytest tests/unit/test_x.py OK" <commit-sha>
     git push origin refs/notes/spr
     ```
3. **Native Git Sorgu ve Hata Ayıklama Akışları:**
   - Tüm SPR düzeltmelerini listeleme:
     ```bash
     git log --grep='^SPR-ID:' --pretty='format:%h %ad %s | %(trailers:key=SPR-ID,valueonly,separator= )' --date=short
     ```
   - Regresyonu başlatan commit'i deterministik bulma:
     ```bash
     git bisect start HEAD <bilinen-iyi-tag-veya-sha>
     git bisect run python3 -m unittest tests/unit/test_regression_case.py
     ```

### 2.3. Bağlayıcı CI Kapısı (`.github/workflows/spr-bugfix-gate.yml` + `scripts/check_spr_bugfix.py`)
SPR / bugfix PR'larını belirlemek için deterministik tetikleme:
- Dal adı `fix/`, `bugfix/` veya `spr/` ile başlıyorsa, **VEYA**
- PR başlığı `fix:`, `fix(...):` veya `SPR` ile başlıyorsa, **VEYA**
- PR üzerinde `spr` veya `bug` etiketi varsa.

Tetiklenen her SPR PR'ında aşağıdaki kurallar **fail-closed** doğrulanır:
1. **Boş Diff Koruması (`SCM-05`):** Değişen dosya listesi boşsa reddedilir (`PASS_VACUOUS` engeli).
2. **Native SPR Bağlantısı:** PR gövdesinde geçerli GitHub kapatma anahtar kelimesi (`Fixes #N`, `Closes #N`, `Resolves #N`) **veya** PR commit mesajlarında `SPR-ID: #N` / `Fixes: #N` trailer'ı bulunmalıdır.
3. **Regresyon Testi Zorunluluğu (`D3` uyumlu):**
   - Kod dosyası (`src/`, `scripts/`, `.py`, `.ts`, `.js`, `.go`, `.rs`, `.java` vb.) değiştiyse PR diff'inde **en az bir test dosyası** (`tests/` veya `*_test.py` / `test_*.py`) yer almalıdır.
   - Yalnızca dokümantasyon/yapılandırma içeren kodsuz SPR düzeltmelerinde PR gövdesinde açık `No-Regression-Test-Reason: <gerekçe>` satırı ile muafiyet verilebilir; **kod değişikliğinde bu muafiyet geçersizdir**.

---

## 3. Yaşam Döngüsü Durum Makinesi

```text
[Yeni Hata / D4 Bulgusu]
        │
        ▼
  (spr + spr:triage)  ──► Geçersiz / Mükerrer ──► Closed (not planned / duplicate)
        │  Sahip / Sorumlu doğruladı + sev:s1..s4 atadı
        ▼
  (spr:confirmed)
        │  fix/<no>-kisa-ad dalı açıldı, önce failing test yazıldı (D3)
        ▼
  (spr:in-progress)
        │  PR açıldı ("Fixes #<no>" + regresyon testi + CI yeşil)
        ▼
  (spr:awaiting-verification)
        │  İnsan / CODEOWNERS incelemesi + main'e merge (oto-kapatma)
        ▼
  (Closed + spr:verified)  +  isteğe bağlı `git notes --ref=spr` doğrulama kaydı
```

---

## 4. Kabul Kriterleri

1. `.github/ISSUE_TEMPLATE/spr-bugfix.yml` ve `config.yml` geçerli GitHub Issue Form şemasına sahiptir ve zorunlu SPR alanlarını içerir.
2. `.github/PULL_REQUEST_TEMPLATE/spr-bugfix.md` native `Fixes #` kapatma bağlantısı ve regresyon testi kontrol listesini içerir.
3. `.github/spr-labels.json` benzersiz adlara, geçerli 6 haneli hex renklere ve 4 eksene (`spr`, `sev:*`, `spr:<state>`, `spr:<origin>`) sahiptir.
4. `scripts/check_spr_bugfix.py` tüm pozitif, negatif ve fail-closed senaryoları (`tests/unit/test_spr_bugfix_tracking.py`) harici bağımlılık olmadan geçer.
5. `scripts/setup_spr_labels.py --dry-run` hedef depo için tüm etiket komutlarını doğru üretir ve geçersiz depo adını fail-closed reddeder.
6. Mevcut `ise-project-template` test paketi (`tests/`) ve tüm CI kapıları (`D1–D4`) sıfır gerileme ile geçer.
