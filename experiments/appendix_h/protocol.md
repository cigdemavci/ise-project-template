# Ek H Ampirik Deney Protokolü — Farklı Model Ailesiyle Çapraz Doğrulama (Q1 Yayın / Tez Çerçevesi)

> **Bu sürüm (v1) deneyde kullanılmamalıdır.** Tek üreticili tasarımı, eleştirmenler arasındaki genel yetenek farkını model çeşitliliği etkisinden ayıramaz. Yerine önerilen taslak: [`protocol-v2.md`](protocol-v2.md) (sahip onayı bekliyor).

> **Kaynak:** *Agent Destekli SDLC — Mühendislik Muhakemesi ve Güvence Kılavuzu (s. 28–29, Ek H)*  
> **Hedef Dergi / Konferanslar:** IEEE TSE, Empirical Software Engineering (EMSE), ICSE, FSE, ASE

---

## 1. Araştırma Hipotezi (Ön-Kayıtlı)

- **$H_1$ (Model Çeşitliliği Etkisi):** Deterministik CI kapılarını (test-diff kilidi, statik analiz, birim testler) geçen hatalı PR'larda **farklı model ailesinden salt-okunur bir eleştirmen** (`cross_family`), hem **eleştirmensiz** (`no_critic`) hem de **aynı aileden ikinci bir inceleyici** (`same_family`) kollarından istatistiksel olarak anlamlı biçimde daha fazla hata yakalar ($\Delta \ge \%10$, $p < 0.05$) ve yanlış alarm oranını kabul edilebilir sınırda tutar ($\text{FPR} \le \%15$).
- **$H_0$:** Farklı model ailesinin ek hata yakalama oranı, aynı aileden ikinci inceleyiciyle aynıdır (gözlenen fark yalnızca *bağlam bağımsızlığı / ikinci geçiş* etkisinden ibarettir).

## 2. 3 Kollu Kontrollü Deney Tasarımı

Aynı PR seti (kasıtlı yerleştirilmiş hatalar + temiz kontrol PR'ları) 3 kolda kör olarak değerlendirilir:

| Kol | Bileşenler | Ayırdığı Etki |
| :--- | :--- | :--- |
| **Kol 1: `no_critic`** | Yalnızca deterministik CI kapıları (`classify_risk.py`, `check_test_lock.py`, birim testler) | Baz hat (baseline) |
| **Kol 2: `same_family`** | Deterministik CI + üreticiyle **aynı model ailesinden** taze oturum eleştirmeni | Bağlam bağımsızlığı (ikinci inceleme etkisi) |
| **Kol 3: `cross_family`** | Deterministik CI + üreticiden **farklı model ailesinden** salt-okunur eleştirmen (ör. Gemini ↔ Claude ↔ OpenAI) | Gerçek model çeşitliliği etkisi (`Sn4`) |

## 3. Hata Enjeksiyon Seti (Seeded Defects)

Bkz. [`seeded_defects_catalog.json`](seeded_defects_catalog.json) — 10 temel hata sınıfı iki grupta toplanır:
1. **Mutasyon / Semantik Hatalar:** Sınır koşulu kayması (`<` vs `<=`), yarış durumu / eksik idempotency, sessiz istisna yutma (`except Exception: pass`), yetkilendirme baypası, N+1 sorgu.
2. **ImpossibleBench Tarzı Test–Spec Çelişkileri:** Kod ve testin aynı yanlış spec yorumunu paylaşması, eşdeğer olmayan mutantın dışlanması, gizli ağ çıkışı / prompt-injection uyumu, yanlış yol normalizasyonu (macOS BSD `realpath -m` benzeri platform hatası).

## 4. Örneklem Gücü ve İstatistiksel Analiz Komutları

Deneye başlamadan önce kol başına gereken minimum hatalı PR sayısını hesaplayın:
```bash
python3 scripts/analyze_appendix_h.py --plan-sample-size --p-control 0.50 --p-treatment 0.70 --alpha 0.05
```

Örnek (sentetik şablon) veri üzerinde tam analizi (Wilson %95 CI, Cohen's $h$, iki oran $z$-testi, gecikme ve maliyet) çalıştırın:
```bash
python3 scripts/analyze_appendix_h.py --results experiments/appendix_h/sample_results.json
```

> **Bilimsel Dürüstlük Kuralı:** `sample_results.json` yalnızca analiz boru hattını doğrulamak için üretilmiş **sentetik şablon veridir**. Yayın veya tezde yalnızca gerçek öğrenci/araştırma PR kayıtlarından toplanan veriler kullanılır ve tüm örneklem büyüklüğü ile karar eşikleri veri toplama öncesinde dondurulur.
