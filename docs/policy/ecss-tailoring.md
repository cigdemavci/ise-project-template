# ECSS Kritiklik Uyarlama Tablosu (EGS-CC Profili) — TASLAK

- **Durum:** Taslak — `ADR-002` ile önerildi; henüz hiçbir CI betiği bu dosyayı okumaz (bağlayıcı değildir).
- **Kaynak karar:** `docs/adr/ADR-002-egs-cc-ecss-alignment.md`
- **Koruma:** `docs/policy/` → Yüksek Risk + CODEOWNERS

> Kategori tanımları için yetkili kaynak ECSS-Q-ST-80C Rev.2'dir. Bu tablo, şablonun mevcut kapılarını kategorilere **eşler**; ECSS gereksinimlerinin yerini tutmaz.

## 1. Bileşen Kritiklik Beyanı

Her EGS-CC projesi aşağıdaki tabloyu kendi bileşenleriyle doldurur:

| Bileşen / Yol | Katman | ECSS Kategorisi | Gerekçe (en kritik işlev) | Sorumlu |
| :--- | :--- | :---: | :--- | :--- |
| `src/core/...` | Ortak çekirdek | B | *ör. telekomut yetkilendirme zinciri* | ... |
| `src/adaptation/...` | Görev uyarlaması (OPEN) | C | *ör. göreve özgü görüntüleme* | ... |
| `data/mcm/...` | Uzay sistemi verisi (TM/TC tanımları) | B | *ör. telekomut parametre sınırları* | ... |
| `tools/...` | İç araç | D | *operasyonel etkisi yok* | ... |

Beyan edilmemiş bir yol varsayılan olarak **Kat. B** kabul edilir.

## 2. Kategoriye Göre Zorunlu Kapılar

| Kapı | Kat. A | Kat. B | Kat. C | Kat. D |
| :--- | :---: | :---: | :---: | :---: |
| Agent yazma yetkisi | **Yalnızca öneri** | Onaylı yazma + plan | Onaylı yazma | Otonom |
| Şablon risk düzeyi | Yüksek | Yüksek | Orta | Düşük |
| CODEOWNERS onayı | Zorunlu (2 kişi) | Zorunlu | Çekirdekte zorunlu | — |
| GSN + Defeater (`D1–D4`) | Zorunlu | Zorunlu | `D1`, `D3` | — |
| Mutation eşiği (ADR-001 tabanı `0.80`) | Agent kodu yok | `0.90` | `0.85` | `0.80` |
| `pass^k` | — | `k=8` | `k=5` | `k=3` |
| Farklı model ailesi ile çapraz inceleme | Zorunlu | Zorunlu | Önerilir | — |
| Servis sözleşme testi (`tests/contract/`) | Zorunlu | Zorunlu | Arayüz değişirse | — |
| Mimari katman ihlali kontrolü | Zorunlu | Zorunlu | Zorunlu | Önerilir |
| SBOM + bağımlılık sabitleme + imzalı build (E-ST-80C) | Zorunlu | Zorunlu | Zorunlu | SBOM |
| Tehdit modeli ADR'si | Zorunlu | Zorunlu | Çekirdekte | — |

*Eşikler başlangıç önerisidir; ekip aylık FN denetimi sonuçlarına göre yeni bir ADR ile kalibre eder.*

## 3. Operasyon (Telekomut) Kuralları

1. Agent telekomut göndermez ve operasyon prosedürü **yürütmez**; yalnızca taslak üretir.
2. Her prosedür taslağı canlı kullanım öncesi simülatörde koşturulur (laboratuvarda: NOS3 + cFS + YAMCS).
3. İnsan onayı; onaylayan, zaman, taslak özeti ve simülasyon sonucu ile denetim kaydına yazılır.
4. Uzay sistemi verisinde (TM/TC tanımları, sınır değerleri) değişiklik kod değişikliği gibi ele alınır ve Bölüm 2'deki kategorisinin kapılarından geçer.

## 4. Çekirdek / Uyarlama Sınırı

- Ortak çekirdek yollarına dokunan her PR → otomatik **Yüksek Risk** (bu yollar projede `scripts/classify_risk.py` korumalı önek listesine eklenmelidir).
- Uyarlama katmanından çekirdeğe doğrudan (servis arayüzünü atlayan) erişim → mimari uyum kapısında **ret**.

## 5. Açık ve Doğrulanmış Maddeler

- [x] **Resmi PDF Doğrulaması (`ECSS-Q-ST-80C Rev.2`, 30 Nisan 2025, s. 101–102):** *Annex D (normative)* → **D.1 `Table D-1` (Software criticality categories A–D; `ECSS-Q-ST-30` clause 5.4, `ECSS-Q-ST-40` clause 6.5.6.3, `ECSS-Q-ST-80` clause 6.2.2)** ve **D.2 `Table D-2` (Applicability matrix)** doğrulandı. Resmi not: *"Security is a transversal activity that might be applied independently of software criticality."*
- [x] **Resmi PDF Doğrulaması (`ECSS-E-ST-80C`, 1 Temmuz 2024, s. 37–38, 53):** **Clause 5.3.3 (Supply Chain requirements)** — `ECSS-E-ST-80_0600084` (tedarik zinciri boyunca özgünlük doğrulaması), `ECSS-E-ST-80_0600086` (`ECSS-Q-ST-80` ve `ECSS-E-ST-40` yazılım akışı), `ECSS-E-ST-80_0600087` (izlenebilir malzeme listesi / BOM-SBOM) ve **Annex B.10 (Supply Chain Threats)** doğrulandı.
- [x] **Tek Doğruluk Kaynağı (SSOT) ve Otomatik Tutarlılık:** Makine-okunur eşikler `profiles/egs-cc-ecss/ecss-tailoring.yml` dosyasında tutulur; bu belge ile eşik senkronizasyonu `tests/unit/test_d5_mcp_and_ecss_ssot.py` ile otomatik doğrulanır.
- [x] `profiles/` koruma öneki (`classify_risk.py` + `CODEOWNERS`) ve mimari uyum / telekomut kapısı (`scripts/check_egs_cc_gates.py`, `tests/unit/test_egs_cc_profile.py`) — reusable workflow'da `enable_egs_cc_profile: true` ile bağlayıcı kılınır.
- [ ] `classify_risk.py` için ECSS çekirdek yol öneklerinin (ör. `src/core/`, `data/mcm/`) doğrudan kategori okuma desteği (ayrı PR, Yüksek Risk)
