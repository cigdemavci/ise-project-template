# Yüksek Riskli Değişiklik Güvence Argümanı (GSN & Defeaters)

*(Notasyon: GSN v3 · Defeater yaklaşımı: Assurance 2.0 — Kılavuz Bölüm 7)*

## 1. Üst İddia ve Bağlam
- **G0 (Üst İddia):** Bu değişiklik belirtilen spec sınırları içinde güvenle birleştirilebilir.
- **C0 (Bağlam):** Risk: Yüksek · Köken: `<ai-generated / ai-assisted / human-authored>` · Spec: `<SPEC-XXX>` · Onaylı MCP/Araç listesi: güncel.
- **S0 (Ayrıştırma Stratejisi):** Her tehlike / kalite niteliği için ayrı argüman.

## 2. Alt İddialar ve Kanıt Eşlemesi
| Alt İddia | Kanıt Kimliği | Kanıt Türü (Asıl / Yardımcı) | Kanıt Bağlantısı |
| :--- | :--- | :--- | :--- |
| **G1:** `<Tehlike 1 gerçekleşmez>` | `Sn1` | Asıl — İnsan yazımı / kilitli test | `<CI log / test dosyası>` |
| **G1:** `<Tehlike 1 gerçekleşmez>` | `Sn2` | Asıl — Deterministik araç / diff mutation ≥ eşik | `<rapor>` |
| **G2:** `<Tehlike 2 gerçekleşmez>` | `Sn3` | Asıl — Negatif / yetki sınır testleri | `<commit sırası / CI log>` |
| **G2:** `<Tehlike 2 gerçekleşmez>` | `Sn4` | **Yardımcı** — Farklı model ailesi eleştirmeni | `<özet / trailer>` |

## 3. Defeater Kaydı (Tümü Çürütülmeden Merge Yapılmaz)
| Defeater | Sorguladığı | Çürütme Kanıtı veya Açık Risk Kaydı | Durum |
| :--- | :--- | :--- | :--- |
| **D1:** Test dosyası agent tarafından değiştirildi | `Sn1` | CI test-diff kilidi logu: değişiklik yok | [ ] Çürütüldü |
| **D2:** Öldürülebilir mutantlar yanlışlıkla dışlandı, skor şişti | `Sn2` | Dışlanan mutant listesi ve operatör raporu | [ ] Çürütüldü |
| **D3:** Testler koddan türedi, aynı spec yorumunu taşıyor | `Sn3` | Test commit'i koddan önce; spec ikinci kişi onaylı | [ ] Çürütüldü |
| **D4:** Eleştirmen model aynı aileden | `Sn4` | İmzalı trailer'daki `Model-ID` farklı model ailesi | [ ] Çürütüldü |
| **D5:** Agent onaysız veya eski bir MCP şemasıyla çalıştı | `C0` | `Context-Ref` onaylı MCP listesiyle eşleşiyor | [ ] Çürütüldü |

## 4. Operasyonel Güvence Argümanı (Merge Sonrası — Ayrıdır)
*(Bu bölüm merge kararını değil, kademeli dağıtım ve rollback'i yönetir.)*
- **İddia:** Değişiklik üretimde hata oranını tanımlı eşiğin (`%...`) üzerine çıkarmaz.
- **Kanıt:** Canary hata oranı, telemetri, gerçekleşen rollback süresi.
- **Defeater:** İzlemenin kapsamadığı kod yolları; canary trafiğinin gerçek trafiği temsil etmemesi.
