# Performans ölçüm planı

*Tarih: 2026-12-08 · Hazırlayan: agent (iş kaydı LOG-0005, agentic-pattern-library) · Durum: taslak, lab sorumlusunun kararını bekliyor*

## Ana soru

> **Bu altyapı, kabul edilebilir bir hız ve emek maliyetiyle kaliteyi artırıyor mu?**

Her ölçüm bu sorunun iki yanından birine hizmet eder:

- **Kalite:** yakalanan ve kaçan kusur.
- **Maliyet:** süre, yanlış alarm, emek.

Yalnızca bir yanı raporlamak yanıltır. Çok sıkı kapı kaliteyi artırır ama hızı öldürür; kapıyı kaldırmak hızı artırır ama kusur kaçırır.

İki ilkeye uyulur:

- **Goodhart koruması:** Her öncü ölçüt bir geride kalan ölçütle eşlenir. Ölçütler öğrenci notunda **kullanılmaz**.
- **Ön kayıt:** Eşikler ve karar kuralları veri toplanmadan önce yazılır (Ek H'deki kural bütün plana uygulanır).

## 1. Bugün ne ölçebiliyoruz? (2026-12-08, araçlar gerçekten çalıştırıldı)

| Araç | Ne ölçüyor | Bugünkü gerçek çıktı | Anlamı |
| :-- | :-- | :-- | :-- |
| `run_pass_k_eval.py` + `evals/sample_tasks.json` | Görev başına pass@1, pass@k, pass^k, gecikme, çıktı varyansı | 10/10 görev pass^5 = **1,00** | Görevler deterministik birim testleri, agent değil. **Agent güvenilirliği şu an ölçülmüyor.** Düzenek doğru; görev seti yanlış türden. |
| `collect_sdlc_metrics.py` | Revert oranı, 7 günlük yeniden çalışma (rework), diff boyutu, spec'siz commit, kilitli test teması; köken etiketine göre ayrılmış | 26 commit. **17'si (%65) köken etiketsiz**, spec'siz oran %77, 7 günlük rework %58. Başlangıç ölçümü (baseline) kaydı yok. | Köken etiketi olmadan "agent'lı ve agent'sız" karşılaştırması yapılamıyor. Genç bir depoda 7 günlük rework doğal olarak yüksek; baseline olmadan yorumlanamaz. |
| `analyze_appendix_h.py` | Kol başına kusur yakalama oranı, yanlış alarm (FPR), Wilson GA, Cohen h, örneklem gücü | Yalnızca sentetik `sample_results.json` | Yöntem hazır, veri yok. |
| `docs/metrics/classifier-audit.csv` | Risk sınıflandırıcının yanlış negatifleri | **Yalnızca başlık satırı** | Aylık denetim henüz hiç yapılmamış. |
| Pilot kiti (handbook PR #1) | Kurulum, lab süresi, baypas yakalama, rubrik uyumu, anket (P1–P6) | Henüz uygulanmadı | Labın işleyip işlemediğini ölçüyor; altyapının *fayda* sağlayıp sağlamadığını ölçmüyor (kontrol grubu yok). |
| GitHub Actions API | CI koşuları, sonuçlar, süreler | Son 11 koşunun 4'ü başarısız | Veri var ama toplayan bir araç yok. |

**Özet:** Ölçüm *araçları* büyük ölçüde hazır. Ölçüm *verisi* neredeyse yok. Bazı araçlar da yanlış şeyi ölçüyor (pass^k örnek görevleri).

## 2. Beş ölçüm seviyesi

### S1 — Agent performansı (görev düzeyi)

- **Soru:** Bu agent ve bu ayar (model, AGENTS.md, araçlar) bu görev türünde ne kadar güvenilir?
- **Ölçütler:** pass@1, **pass^k** (k = 5), görev başına maliyet (token / $), gecikme, çıktı varyansı.
- **Gereken:** **Gerçek agent görevleri.** Örnek: "şu spec'e göre fonksiyonu yaz, gizli testler koşsun". Görev komutu bir agent CLI'ını çalıştırır (`claude -p`, `codex exec` vb.). Puanlama, agent'ın göremediği testlerle yapılır.
- **Karar kuralı:** Bir model ya da AGENTS.md değişikliği pass^5'i baseline'ın altına düşürüyorsa birleştirilmez (Bölüm 4 kuralı, zaten tanımlı).
- **Literatür:** τ-bench (`pass^k`). Test değiştirerek geçme davranışı (ImpossibleBench, EvilGenie) nedeniyle puanlama testleri agent'a görünmemeli.

### S2 — Kapı performansı (altyapı düzeyi)

- **Soru:** Her kapı kusurları yakalıyor mu, ve bunun bedeli (yanlış alarm, süre) ne?
- **Ölçütler:**
  - Bilerek yerleştirilmiş kusurlarda **yakalama oranı** (kapı başına): `seeded_defects_catalog.json` zaten var.
  - **Yanlış alarm oranı:** temiz PR'da kırmızı.
  - **CI süresi:** kapı başına ve toplam medyan / p90.
  - Risk sınıflandırıcının **yanlış negatif oranı** (aylık örneklem).
  - Baypas yakalama oranı.
- **Gereken:**
  - Actions API'sinden koşu verisini toplayan küçük bir betik.
  - Ek H'nin kusur setini her kapıya karşı koşan bir "kapı benchmark'ı".
  - Aylık denetimin fiilen yapılması.
- **Karar kuralı (öneri):** Yakalama oranı düşük, yanlış alarmı yüksek bir kapı gözden geçirilir. Kapı eklemek de bir maliyettir.
- **Literatür:** Google mutasyon testi deneyimi. İşe yaramayan bulgu göstermek geliştiriciye zarar verir; yanlış alarm ölçülmeli.

### S3 — Teslimat performansı (SDLC düzeyi, DORA uyarlaması)

- **Soru:** Agent'lı çalışma, teslimat hızını ve kararlılığını nasıl etkiliyor?
- **Ölçütler (köken etiketine göre ayrılmış):**

  | Ölçüt | Tür | Durum |
  | :-- | :-- | :-- |
  | PR açılış → birleşme süresi (lead time) | Hız | Eksik |
  | İlk inceleme süresi | Hız | Eksik |
  | PR boyutu | Öncü | Var |
  | Revert / hotfix oranı (değişiklik başarısızlık oranı yaklaşımı) | Kararlılık | Var, mesaj tabanlı |
  | 7 günlük rework | Kararlılık | Var |
  | Birleşme sonrası bulunan kusur (kaçan kusur) | Kalite | Eksik |
  | Spec'siz commit oranı | Süreç | Var |

- **Gereken:**
  - PR düzeyi verisi için GitHub REST API toplayıcısı.
  - **Köken etiketinin zorunlu hâle gelmesi.** Bugün %65 etiketsiz. Aksiyon listesi B5: etiketi araç üretsin.
  - "Kaçan kusur" için issue etiketi (`escaped-defect`).
  - **Baseline:** agent'lı dönem başlamadan `--save-baseline` ile kaydedilir.
- **Literatür:**
  - DORA 2025: yapay zekâ ekibin var olan güçlü ve zayıf yanlarını büyütüyor; hız artarken kararlılık sorunları sürüyor. Bu yüzden hız ve kararlılık **birlikte** raporlanır.
  - SPACE çerçevesi (Forsgren vd., 2021): tek bir verimlilik ölçütü yoktur.

### S4 — İnsan ve öğrenme performansı

- **Soru:** Öğrenci daha hızlı ve daha doğru mu çalışıyor, ve bunu doğru mu algılıyor?
- **Ölçütler:**
  - Görev süresi: asistan ölçer, öğrenci beyanı değil.
  - Rubrik puanı ve değerlendiriciler arası uyum (ağırlıklı kappa).
  - **Algı farkı:** öğrencinin tahmin ettiği süre ile ölçülen süre arasındaki fark.
  - İnceleyenin kusur yakalama oranı: otomasyon yanlılığı.
  - Anket.
- **Gereken:**
  - Pilot kitine iki soru: "Bu lab sana ne kadar sürdü?" ve "Agent'sız ne kadar sürerdi?". METR'deki algı yanılgısını ölçmek için.
  - **Karşılaştırma koşulu.** Aynı görevin kapılı/kapısız ya da agent'lı/agent'sız yapılması. Görev düzeyinde rastgele atama, METR tasarımında olduğu gibi. Tam dönem çalışması için; pilotta gerekmez.
  - İnceleyen ölçümü: kusur yerleştirilmiş PR'lar inceleyene habersiz verilir (aksiyon listesi C4).
- **Etik:** Etik kurul onayı, gönüllülük, takma ad. Kurallar pilot protokolündekilerle aynı.
- **Literatür:**
  - METR (2025): deneyimli geliştiriciler yapay zekâyla %19 yavaş, ama %20 hızlı olduklarını sanıyor.
  - AB Yapay Zekâ Yasası md. 14: otomasyon yanlılığı.

### S5 — Örüntü performansı (agentic-pattern-library)

- **Soru:** Bir örüntü, iddia ettiği özelliği sağlıyor mu, ve alternatifine göre neye mal oluyor?
- **Ölçütler (örüntünün yükümlülüklerine bağlı):**
  - Görev başarısı ve pass^k.
  - Maliyet (token / $) ve gecikme.
  - Güvenlik örüntüleri için saldırı başarı oranı (AgentDojo tarzı).
  - **Eşleştirilmiş karşılaştırma:** aynı görevde örüntülü ve örüntüsüz (ör. AP-05 Coordinator–Workers ile AP-01 tek agent).
- **Gereken:** Değerlendirme düzeneği kararı (aksiyon listesi A7) ve 3 örüntülük pilot (B3–B4).
- **Literatür:** Kim vd. (Google, 2025): çoklu agent mimarileri sıralı görevlerde %39–70 kötüleşiyor. "Örüntü kullan" tek başına iyileştirme değildir; karşılaştırmalı ölçülmelidir.

## 3. Ölçüm panosu (dönem raporu)

Her dönem sonunda tek sayfa:

| Seviye | Kalite ölçütü | Maliyet ölçütü | Karşılaştırma |
| :-- | :-- | :-- | :-- |
| S1 Agent | pass^5 | $ / görev, gecikme | Önceki ayar (baseline) |
| S2 Kapı | Kapı başına yakalama oranı | Yanlış alarm oranı, CI süresi | Önceki dönem |
| S3 Teslimat | Revert, kaçan kusur | Lead time, inceleme süresi | Baseline; köken segmentleri |
| S4 İnsan | Rubrik, inceleyen yakalama oranı | Görev süresi, algı farkı | Kontrol koşulu (varsa) |
| S5 Örüntü | Yükümlülük sonuçları | Maliyet, gecikme | Örüntüsüz alternatif |

Her oran **güven aralığıyla** (Wilson) raporlanır; küçük örneklemde yalnızca betimsel istatistik.

## 4. Uygulama adımları

| # | Adım | Sahip | Ön koşul |
| :-- | :-- | :-- | :-- |
| M1 | Ölçüm kararları: ana soru, eşikler, ölçütlerin not için kullanılmaması (bu belgenin kabulü) | Lab sorumlusu | — |
| M2 | **Baseline kaydet:** her proje deposunda agent'lı dönem başlamadan `collect_sdlc_metrics.py --save-baseline` | Lab sorumlusu / öğrenci | M1 |
| M3 | Köken etiketini zorunlu ve araç üretimli yap (aksiyon listesi B5) | Agent | — |
| M4 | `collect_ci_metrics.py`: Actions API'den kapı sonuçları ve süreleri; PR lead time ve inceleme süresi | Agent | — |
| M5 | Gerçek agent görev seti (S1): 10 görev, gizli testlerle puanlama | Agent (taslak), Lab sorumlusu (onay) | Agent CLI erişimi, bütçe |
| M6 | Kapı benchmark'ı (S2): `seeded_defects_catalog.json` her kapıya karşı | Agent | — |
| M7 | Pilot kitine algı farkı soruları (S4) | Agent | Handbook PR #1 |
| M8 | Aylık sınıflandırıcı denetimini başlat; ilk satır `classifier-audit.csv`'ye | Lab sorumlusu | — |
| M9 | Dönem sonu panosu (bölüm 3) için rapor betiği | Agent | M4, M5 |

## 5. Sınırlar

- Öğrenci projelerinde "deployment" olmadığı için DORA ölçütleri birebir uygulanamaz; yukarıdaki uyarlama önerilir.
- Commit mesajına dayalı revert tespiti kaba bir yaklaşımdır. Gerçek "değişiklik başarısızlığı" için issue ve PR bağlantısı gerekir.
- 3–8 kişilik pilotta anlamlılık testi yapılmaz. Etki iddiası için tam dönem ve kontrol koşulu gerekir.
- Bu plandaki rakamlar 2026-12-08'de şablon deposu üzerinde çalıştırılan araçlardan alındı. Proje depolarında değerler farklı olacaktır.
