# Q1 Ampirik Deney Protokolü — LLM Üretimi Uydu Telekomut Prosedürlerinin Biçimsel Doğrulaması (EGS-CC / NOS3+cFS+YAMCS)

> **Dr. Çiğdem Avcı Research Lab** · TOBB ETÜ Bilgisayar Mühendisliği Bölümü  
> **Araştırma Boşluğu (2025–2026 Literatürü):** Mevcut uzay operasyon çalışmaları (DLR SpaceOps 2025, ASTREA, LLMSat) LLM'i danışman/gözetim katmanında veya dijital ikiz ön-koşumunda kullanıyor; ancak **LLM'in önerdiği uydu telekomut prosedürleri üzerinde biçimsel ön/son koşul doğrulamasının** hata kaçış oranına etkisini 3 kollu kontrollü deneyle ölçen bir çalışma henüz yok.

---

## 1. Ön-Kayıtlı Hipotez

- **$H_1$:** Uydu telekomut prosedürlerinde **LLM + Simülatör + Biçimsel Ön/Son Koşul Kontrolü** (`formal_verified`) kolu, hem **yalnızca LLM** (`llm_only`) hem de **LLM + Simülatör ön-koşumu** (`llm_plus_sim`) kollarına kıyasla güvensiz/eksik ön koşullu komut kaçış oranını anlamlı biçimde düşürür ($\Delta \ge \%15$, $p < 0.05$, $\text{FPR} \le \%10$).
- **$H_0$:** Biçimsel ön/son koşul kontrolü, simülatör ön-koşumunun yakaladığının ötesinde anlamlı ek güvenlik kazancı sağlamaz.

## 2. 3 Kollu Kontrollü Deney Tasarımı

| Kol | Bileşenler | Ayırdığı Etki |
| :--- | :--- | :--- |
| **Kol 1: `llm_only`** | Yalnızca LLM taslak üretimi + standart sözdizimi kontrolü | Baz hat |
| **Kol 2: `llm_plus_sim`** | LLM + açık kaynak uydu simülatöründe (NOS3 + cFS + YAMCS) ön-koşum (*dry-run*) | Dinamik/çalışma zamanı doğrulama etkisi |
| **Kol 3: `formal_verified`** | LLM + Simülatör + Biçimsel Ön/Son Koşul ve Mod İnvaryantı Kontrolü (`check_egs_cc_gates.py` + biçimsel kontrolcü) | Biçimsel spesifikasyonun gizli köşe/tutulma/güç durumlarındaki ek kazancı |

## 3. Açık Kaynak Öğrenci Lab Ortamı (EGS-CC Lisans Kısıtına Çözüm)

ESA'nın **EGS-CC** ve **MICONYS** yazılımları *ESA Software Community License* ile dağıtıldığı için öğrenciler doğrudan indiremeyebilir. Laboratuvarda aynı mimari kavramları (TM/TC, XTCE/MIB, servis sözleşmeleri, simülatör ön-koşumu) açık kaynakla çalıştırmak için **DLR SpaceOps 2025** yaklaşımıyla uyumlu şu açık zincir kullanılır:

1. **NASA NOS3** (*NASA Operational Simulator for Small Satellites*): Fiziksel uydu dinamiği, güç, tutum ve sensör simülasyonu.
2. **NASA cFS** (*Core Flight System*): Uçuş yazılımı (FSW) uygulaması ve telekomut/telemetri veri yolu.
3. **YAMCS** (*Yet Another Mission Control System*): Açık kaynak yer segmenti görev kontrolü, XTCE uzay sistemi veritabanı ve prosedür yürütme arayüzü.

## 4. Hata Kataloğu ve İstatistiksel Analiz

- 8 kasıtlı uydu prosedür hatası: [`seeded_procedure_faults.json`](seeded_procedure_faults.json)
- Yer segmenti `pass^k` görev şablonu: [`sample_pass_k_tasks.json`](sample_pass_k_tasks.json)
- İstatistiksel analiz ve örneklem gücü: Mevcut [`scripts/analyze_appendix_h.py`](../../scripts/analyze_appendix_h.py) motoru (Wilson %95 CI, Cohen's $h$, iki oran $z$-testi) kol adları eşlenerek doğrudan kullanılır:

```bash
# Deney öncesi örneklem büyüklüğü hesabı (p_sim=0.65 -> p_formal=0.85)
python3 scripts/analyze_appendix_h.py --plan-sample-size --p-control 0.65 --p-treatment 0.85 --alpha 0.05
```

## 5. Kaynaklar
- ECSS-Q-ST-80C Rev.2 & ECSS-E-ST-40C Rev.1 (30 Nisan 2025)
- ECSS-E-HB-40-02A ML Handbook (15 Kasım 2024)
- ECSS-E-ST-80C Space Engineering Security (Temmuz 2024)
- DLR SpaceOps 2025 — LLM Agents in Satellite Operations (ID-118)
- ASTREA (arXiv:2509.13380) & LLMSat (arXiv:2405.01392)
