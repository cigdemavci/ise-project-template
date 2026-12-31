# SPEC-006: Aylık Proje Denetim Raporu

- **Durum:** Önerildi (PR incelemesinde)
- **Risk Düzeyi:** Yüksek (`.github/workflows/`, `docs/ci/`, `scripts/`)
- **Bağımlılık:** SPEC-005 (Denetim Kaydı): `scripts/audit_ledger.py`, `scripts/sample_classifier_fn.py`

## Amaç

Kapı sonuçları, kurulum kontrolü, sürüklenme, sınıflandırıcı örneklemi ve SDLC metrikleri bugün ayrı yerlerde duruyor. Hedef, bunları her ay aynı düzende, önceki aylarla karşılaştırılabilir **tek bir proje denetim raporunda** toplamak. Raporun kaynağı yalnızca depo, git geçmişi ve GitHub API'sidir; beyan değil, kanıt bağlantısı verir.

## Rapor Bölümleri

1. **Özet:** dönem, genel durum (`iyi`, `dikkat`, `kritik`), önem düzeyine göre bulgu sayıları, en önemli bulgular.
2. **Kapıların bağlayıcılığı:** `check_setup.py` bulguları.
3. **Dönemde birleşen PR'lar:** risk düzeyi ve kaynağı (CI artifact'ı veya yeniden hesaplama), üç kapı kontrolünün sonucu, geçerli onay sayısı. Ayrıca dönem sonunda açık olan ve 14 günden eski PR'lar.
4. **Köken ve süreç uyumu:** dönemdeki `main` commit'leri için `collect_sdlc_metrics.py` metrikleri (köken dağılımı, Spec-Ref eksikliği, kilitli test dokunuşu, geri alma, rework).
5. **Mimari sürüklenme:** dönem boyunca `check_cumulative_drift.py` sonucu ve sürüklenme issue'sunun durumu.
6. **Denetim yürütme kaydı:** Denetim Kaydı'ndaki girdiler, beklenen koşu sayısıyla karşılaştırmalı. Beklenen: her pazartesi `drift` ve `setup`, her ayın 1'inde `fn-sample`.
7. **Sınıflandırıcı örneklemi:** `docs/metrics/classifier-audit.csv` içindeki dönem satırları ve bulunan yanlış-negatifler.
8. **Bulgular ve öneriler:** önem sırasına göre, her biri kanıt bağlantısı ve öneriyle.
9. **Yöntem ve sınırlar.**

## Kabul Kriterleri

- **R1 — Kural tabanlı bulgular:** Bulgular yalnızca aşağıdaki deterministik kurallardan türetilir. Agent yorumu, bulgu olarak eklenmez.

  | Kod | Önem | Kural |
  |---|---|---|
  | `SETUP_ERROR` | kritik | kurulum kontrolü hata bulgusu |
  | `SETUP_WARNING` | orta | kurulum kontrolü uyarısı |
  | `MERGED_WITH_RED_GATE` | yüksek | birleşen PR'da bir kapı kontrolü `failure` ile bitmiş |
  | `MERGED_WITHOUT_GATE` | orta | birleşen PR'da kapı kontrolü sonucu bulunamadı |
  | `LOCKED_TEST_TOUCHED` | yüksek | dönemde `main`'de kilitli test dizinine dokunan commit var (kilitli testleri ilk kez oluşturan kök commit hariç) |
  | `MISSING_SPEC_REF` | orta | commit'lerin %25'inden fazlasında `Spec-Ref` yok |
  | `UNTAGGED_PROVENANCE` | orta | köken etiketi olmayan commit var |
  | `DRIFT_FLAGGED` | orta | dönemde eşiği aşan modül var |
  | `DRIFT_REVIEW_OVERDUE` | yüksek | sürüklenme issue'su 14 günden uzun süredir açık |
  | `AUDIT_RUN_MISSING` | yüksek | bir denetimin dönemdeki kayıt sayısı beklenenden az |
  | `AUDIT_RUN_FAILED` | yüksek | Denetim Kaydı'nda `fail` durumu var |
  | `FN_FOUND` | yüksek | CSV'de dönem için `false_negative=true` satırı var |
  | `FN_REVIEW_PENDING` | düşük | dönemde örnek çekildi ama CSV'de o aya ait satır yok |
  | `STALE_PR` | düşük | 14 günden eski açık PR |

- **R2 — Genel durum:** kritik bulgu varsa `kritik`; yüksek veya orta bulgu varsa `dikkat`; yoksa `iyi`.
- **R3 — Dönem:** Varsayılan dönem, raporun üretildiği tarihten önceki takvim ayıdır (UTC). `--since` ve `--until` ile değiştirilebilir.
- **R4 — Yayın:**
  - Aylık iş akışı her ayın 2'sinde raporu `📋 Proje Denetim Raporu — YYYY-MM` başlıklı issue olarak yazar.
  - Denetim Kaydı'na `project-report` girdisi ekler; durum eşlemesi `iyi→ok`, `dikkat→warn`, `kritik→fail`.
  - Markdown ve JSON sürümlerini artifact olarak yükler.
  - `workflow_dispatch` ile herhangi bir dönem için elle üretilebilir.
- **R5 — Eksik veri görünürdür:** Okunamayan bir kaynak raporda "okunamadı" olarak yazılır. O bölüm için bulgu üretilmez ve rapor yine üretilir.

## Sınırlar

- Rapor, kuralların ölçebildiğini raporlar. Kod kalitesi veya mimari uygunluk hakkında insan yargısının yerini tutmaz.
- Artifact'ı silinmiş PR'ların risk düzeyi bugünkü sınıflandırıcıyla yeniden hesaplanır; bu durum raporda belirtilir.
- İssue'da yayımlanan rapor, yazma yetkisi olan biri tarafından düzenlenebilir. Değişmez kopya isteniyorsa ileride bir PR ile `docs/audits/` altına yazılması ayrıca değerlendirilir.
