# AGENTS-egs-cc.md — EGS-CC / ECSS Yer Segmenti Operasyon ve Mimari Kuralları

> Bu dosya, genel [`AGENTS.md`](../../AGENTS.md) kurallarına ek olarak **uydu yer segmenti (EGS-CC / NOS3+cFS+YAMCS)** projelerinde geçerli olan alana özgü kırmızı çizgileri tanımlar.

## 1. ECSS Kritiklik Sınırları (`ecss-tailoring.yml`)
- **Kategori A (`src/flight_safety/`, `src/critical_fdir/`):** Agent yalnızca salt-okunur analiz ve öneri yapabilir; **doğrudan kod değişikliği veya merge yasaktır**.
- **Kategori B (`src/egs_core/`, `data/tmtc/`, `mib/`, `xtce/`, `procedures/`):** Zorunlu Plan modu + `D1–D5` + `mutation >= 0.90` + `pass^8` + 2 CODEOWNERS onayı.
- **Kategori C (`src/egs_adaptation/`, `src/egs_app/`, `src/egs_infra/`):** Onaylı düzenleme + katman uyumu + servis sözleşme uyumluluğu.

## 2. EGS-CC Katmanlı Mimari Kuralı
İzin verilen tek bağımlılık yönü **yukarıdan aşağıya komşu katman**dır:
`egs_app` → `egs_adaptation` *(OPEN)* → `egs_core` *(M&C Model)* → `egs_infra`
- `egs_app` katmanı çekirdeği atlayarak doğrudan `egs_infra`'ya erişemez.
- `egs_core` ortak çekirdeği, göreve özgü `egs_adaptation` veya `egs_app` katmanına bağımlı olamaz.

## 3. Operasyon ve Telekomut Sınırı (DLR SpaceOps 2025 & ASTREA İlkesi)
- **Komut yetkisi insandadır:** Agent canlı uyduya veya simülatöre otonom telekomut gönderemez; yalnızca prosedür taslağı önerir.
- **Zorunlu 3'lü doğrulama:** `procedures/` altındaki her prosedür dosyası şu 4 alanı açıkça içermeden CI'dan geçemez:
  1. `PRECONDITIONS:` (biçimsel ön koşullar — ör. güç/batarya, mod, link durumu)
  2. `POSTCONDITIONS:` (beklenen doğrulanabilir telemetri son durumu + abort/rollback adımı)
  3. `SIMULATOR_DRY_RUN: PASS` (NOS3/cFS/YAMCS veya EGS-CC simülatör ön-koşum kanıtı)
  4. `OPERATOR_APPROVAL:` (insan operatör onay kaydı ve denetim izi)
- **Uzay Sistemi Verisi (TM/TC):** `data/tmtc/`, `mib/` ve `xtce/` dosyalarındaki her değişiklik kod değişikliği kadar kritiktir (Kat. B) ve doğrulama testiyle birlikte gelmelidir.
