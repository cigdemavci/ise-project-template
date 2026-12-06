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

## 5. Açık Doğrulama Maddeleri

- [ ] Q-ST-80C Rev.2 Ek D kategori tablosunun resmi metinden doğrulanması (`TBD-verify-official-ECSS-PDF`)
- [ ] E-ST-80C tedarik zinciri madde numaralarının kesin sürümden eşlenmesi (`TBD-verify-official-ECSS-PDF`)
- [x] `profiles/` koruma öneki (`classify_risk.py` + `CODEOWNERS`) ve makine-okunur uyarlama profili (`profiles/egs-cc-ecss/ecss-tailoring.yml`)
- [x] Mimari uyum, servis sözleşmesi ve telekomut ön/son koşul kapısı betiği (`scripts/check_egs_cc_gates.py`, `tests/unit/test_egs_cc_profile.py`) — projede isteğe bağlı etkinleştirilir
- [ ] `classify_risk.py` için ECSS çekirdek yol öneklerinin (ör. `src/core/`, `data/mcm/`) doğrudan kategori okuma desteği (ayrı PR, Yüksek Risk)
