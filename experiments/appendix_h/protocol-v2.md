# Ek H Deney Protokolü v2: Farklı Model Ailesinden Eleştirmen

- **Durum:** TASLAK. Sahip onayı bekliyor; ön kayıt yapılmadı, veri toplanmadı.
- **Yerine geçtiği belge:** [`protocol.md`](protocol.md) (v1)
- **İş kaydı:** agentic-pattern-library#57, TB-D103
- **Analiz kodu:** [`paired_analysis.py`](paired_analysis.py)

## 1. Araştırma sorusu

Bir kod değişikliğini üreten modelle **aynı aileden** bir eleştirmen, üreticinin hatalarını **farklı aileden** bir eleştirmene göre daha mı az yakalar?

Birincil büyüklük **aile eşleşme etkisi (Δ)**: farklı aile eleştirmeninin yakalama oranı eksi aynı aile eleştirmeninin yakalama oranı; iki üretici ailesi eşit ağırlıkla ortalanır.

- **H0:** Δ = 0
- **H1:** Δ ≠ 0. Beklenen yön Δ > 0.

## 2. v1'de neden değişiklik gerekti?

| v1'deki sorun | Sonucu | v2'deki çözüm |
| :-- | :-- | :-- |
| Üretici aile sabit, iki eleştirmen karşılaştırılıyor | Farklı aile eleştirmeni yalnızca daha yetenekliyse fark "çeşitlilik" sanılır | İki üretici × iki eleştirmen, tam çapraz |
| Hatalar katalogdan elle yerleştiriliyor | Hatayı üretici model yapmadığı için "aynı aile" kavramı anlamını yitirir | Ana analizde modelin kendi yaptığı hatalar |
| Hipotez CI'dan geçen hatalarla sınırlı, ama `no_critic` kolu da test ediliyor | Bu kolun yakalama oranı tanım gereği sıfırdır; üstünlük testi bilgi vermez | `no_critic` test kolu olmaktan çıktı; CI bir ön eleme |
| Aynı PR'lar bağımsız örneklem gibi test ediliyor | Standart hata yanlış hesaplanır | PR içi fark, görev düzeyinde kümelenmiş standart hata |
| Karar kuralı p < 0,05 **ve** gözlenen fark ≥ 10 puan | Gerçek fark tam 10 puansa olumlu karar olasılığı, örneklem ne kadar büyük olursa olsun yaklaşık %50'de kalır | Etki testi ile benimseme kararı ayrıldı (§7) |
| "Yakalandı" tanımı yok | Her PR'ı işaretleyen eleştirmen başarılı görünür | Çalıştırılabilir kanıt şartı (§5) |

### Simülasyon kanıtı

2.000 sanal çalışma, 150 görev, 300 hatalı PR, tohum 20261231. Hücreler "farklı aile daha iyi" sonucunun oranıdır.

| Gerçek durum | v1 (z-testi) | v1 + McNemar | v2, 3 tekrar |
| :-- | --: | --: | --: |
| Fark yok | %2,0 | %2,4 | %2,9 |
| **Yalnızca yetenek farkı 15 puan, eşleşme etkisi yok** | **%96,7** | **%97,6** | **%3,0** |
| Eşleşme etkisi 10 puan, yetenek farkı yok | %69,7 | %73,6 | %99,6 |

İlk iki satırda doğru sonuç "etki yok"tur; tek yönde beklenen hata oranı %2,5'tir. Asıl sorun test seçimi değil, tasarımdır: McNemar'a geçmek yanlış sonucu düzeltmez.

v2'nin iki yönlü hata oranı 150 görevde %5,4–5,6, 30 görevde %6,6 bulundu. Eşleşme etkisi 10 puanken v2'de tek tekrarla güç %75,8'dir. v1'in karar kuralındaki "gözlenen fark ≥ 10 puan" şartı v2'ye eklenseydi, 3 tekrarda olumlu karar oranı %99,6'dan %46,9'a düşerdi.

Bu sayılar bir modele dayanır: PR ve görev zorluğu normal dağılır (her biri için standart sapma 0,15), aynı PR'daki tekrarlar bağımsızdır. Gerçek güç pilot verisine bağlıdır. Yeniden üretmek için:

```bash
python3 -m experiments.appendix_h.paired_analysis simulate
python3 -m experiments.appendix_h.paired_analysis simulate --capability 0.15
python3 -m experiments.appendix_h.paired_analysis simulate --match 0.10
python3 -m experiments.appendix_h.paired_analysis simulate --match 0.10 --reps 1
python3 -m experiments.appendix_h.paired_analysis simulate --capability 0.15 --n-tasks 30
```

## 3. Tasarım

A = Claude, B = OpenAI (sahip kararı, 2026-12-31). Sürümler henüz seçilmedi.

| | Eleştirmen A | Eleştirmen B |
| :-- | :-- | :-- |
| **Üretici A** | aynı aile | farklı aile |
| **Üretici B** | farklı aile | aynı aile |

- Her PR'ı iki eleştirmen de inceler; her hücrede **3 bağımsız tekrar** yapılır.
- Eleştirmen, üreticiyle aynı aileden olduğunda **aynı model sürümü** kullanılır.
- Model sürümleri, araç sürümü, istem metni ve örnekleme ayarları veri toplamadan önce sabitlenir ve özetleri (SHA-256) kaydedilir.
- İki eleştirmen aynı istemi, aynı salt okunur dosyaları ve aynı süre/token sınırını alır.
- Köken satırları, dal adları ve üreticiyi ele veren yorumlar çıkarılır. İnceleme sırası rastgeledir.

## 4. Görevler ve PR'lar

**Ana küme (doğrulayıcı).**
1. Lab için yeni yazılmış, davranışı tam tanımlı küçük Python görevleri kullanılır. Bilinen kıyaslama kümeleri, modellerin eğitim verisinde olabileceği için kullanılmaz.
2. Her görevde görünür testler, gizli testler ve insan tarafından incelenmiş bir referans çözüm bulunur.
3. Her üretici aile, her görevi birbirinden bağımsız oturumlarda çözer.
4. Görünür testlerden veya CI kapılarından geçemeyen çözümler elenir; sayıları raporlanır.
5. Kalanlardan gizli testte düşenler **hatalı**, hepsini geçenler **temiz** sayılır.

Hatalı/temiz etiketi eleştirmenler çalışmadan önce dondurulur.

**Yan küme (keşifsel).** [`seeded_defects_catalog.json`](seeded_defects_catalog.json) içindeki 10 sınıf ayrı raporlanır. Bunlar Δ hesabına girmez.

**Gizlilik.** Bu depo herkese açık. Gizli testler, referans çözümler ve etiketler deney bitene kadar buraya konmaz; yalnızca SHA-256 özetleri yazılır.

**Kapsam dışı.** Öğrenci PR'ları ve insan inceleyiciler bu deneyde yoktur. İnsan inceleyici dikkati ayrı bir iştir (ise-project-template#22) ve etik değerlendirme gerektirir.

## 5. Ölçümler

- **Yakalama (`detected`, birincil):** Eleştirmen, **PR'da düşen ve referans çözümde geçen** bir test yazdı. Test üç kez aynı sonucu vermelidir. Karar çalıştırmayla verilir; hakem yorumu gerekmez.
- **Yanlış alarm (`blocked`, temiz PR'da):** Eleştirmen temiz bir PR için "birleştirme" dedi.
- **İkincil:** kanıtsız uyarı oranı, süre, maliyet ve her üretici ailesi için ayrı Δ.

Temiz bir PR'da geçerli görünen bir test, görev tanımındaki bir boşluğa işaret edebilir. Bu durumları kolu bilmeyen iki kişi inceler. Uyum Cohen kappa ile raporlanır; ana analiz dondurulan etiketlerle yapılır, düzeltilmiş etiketler duyarlılık analizinde kullanılır.

Geçersiz çıktı ve zaman aşımı veri dışı bırakılmaz; `detected=false`, `blocked=false` yazılır ve ayrıca sayılır. Yalnızca eleştirmene hiç ulaşmayan altyapı hataları yeniden çalıştırılır.

## 6. Örneklem

Aşağıdaki sayılar %80 güç ve α = 0,05 içindir; iki üreticinin hatalı PR **toplamıdır** ve üreticilere eşit bölünmelidir. "Uyuşmazlık", PR başına farkın karesinin ortalamasıdır; tek tekrarda iki eleştirmenin ayrıştığı PR oranına eşittir.

| Gerçek Δ | Uyuşmazlık 0,20 | 0,30 | 0,40 |
| :-- | --: | --: | --: |
| 10 puan | 150 | 228 | 307 |
| 10 puan, tasarım etkisi 1,3 | 194 | 296 | 398 |
| 15 puan | 62 | 97 | 132 |
| 15 puan, tasarım etkisi 1,3 | 81 | 126 | 172 |

Aynı görevden gelen PR'lar birbirine benzediği için tasarım etkisi 1'den büyük alınır. 1,3 bir varsayımdır.

**Temiz PR:** Yanlış alarmın %15'in altında olduğunu %95 Wilson üst sınırıyla göstermek için, gerçek oran %8 ise eleştirmen başına yaklaşık 200 temiz PR gerekir (güç %88). Gerçek oran %10 ise 250 PR bile yalnızca %63 güç verir.

### Pilot

- 20 görev × 2 üretici × 3 çözüm = 120 PR. Eleştirmen aşaması en çok 120 × 2 × 3 = 720 inceleme eder.
- Amaç: işlem hattını sınamak, hatalı PR verimini ve uyuşmazlığı tahmin etmek.
- Pilotta yalnızca `pilot` komutu çalıştırılır. Bu komut Δ'yı ve yönünü göstermez; böylece örneklem kararı sonuca göre verilmez.
- Pilot verisi ana analize **katılmaz**.
- Hatalı PR oranı %10'un altındaysa görevler zorlaştırılır ve pilot yinelenir.

```bash
python3 -m experiments.appendix_h.paired_analysis pilot --results <pilot.json>
python3 -m experiments.appendix_h.paired_analysis plan --delta 0.10 --discordance 0.30 --design-effect 1.3
```

## 7. Analiz ve karar

1. Her PR için tekrarların ortalaması alınır; fark = farklı aile − aynı aile.
2. Farklar her üretici içinde ortalanır, sonra iki üretici eşit ağırlıkla birleştirilir. Eleştirmenlerin genel yetenek farkı bu adımda sadeleşir.
3. Standart hata görev düzeyinde kümelenir; α = 0,05, iki yönlü.
4. 30'dan az görev varsa araç `inference_ok: false` yazar ve sonuç karar için kullanılmaz.

```bash
python3 -m experiments.appendix_h.paired_analysis analyze --results <sonuc.json>
```

**Bilimsel sonuç:** Yalnızca Δ'nın %95 güven aralığına dayanır.

**Benimseme kararı (sahibin):** Öneri, şu üç koşulun birlikte aranmasıdır: Δ'nın güven aralığı sıfırın üstünde; yanlış alarmın %95 Wilson üst sınırı %15'in altında; maliyet kabul edilebilir. 10 puanlık fark artık bir eşik değil, örneklemi belirleyen en küçük önemli farktır.

Ara analiz yapılmaz. Protokolden her sapma tarih ve gerekçeyle kaydedilir. Olumsuz sonuç da raporlanır.

### Veri biçimi

`{"trials": [...]}` içinde her satır bir incelemedir:

| Alan | Değer |
| :-- | :-- |
| `pr_id`, `task_id` | Metin |
| `producer`, `critic` | Aile adı; ikisinde de aynı iki değer |
| `rep` | Tekrar numarası |
| `label` | `defective` veya `clean` |
| `detected`, `blocked` | `true` veya `false` |

Eksik hücre, yinelenen satır veya eşit olmayan tekrar sayısı varsa araç hata verir.

## 8. Geçerlik tehditleri

- **Genelleme:** Sonuç yalnızca seçilen iki aile ve sürüm için geçerlidir; tüm model ailelerine genellenmez.
- **Ortak eğitim verisi:** Farklı aileler benzer verilerle eğitilmiş olabilir. Δ'nın sıfıra yakın çıkması bununla da açıklanabilir.
- **Görev türü:** Küçük Python görevleri büyük depoları temsil etmez. Eşzamanlılık, performans ve platform hataları yalnızca yan kümededir.
- **Etiket hatası:** Gizli testlerin kaçırdığı bir hata, PR'ı yanlışlıkla temiz gösterir.
- **Çıkar çatışması:** Bu protokolü ve analiz kodunu, deneydeki iki aileden biri olan Claude hazırladı. Ön kayıttan önce ikisini de bir insan incelemeli. Görevleri, gizli testleri ve referans çözümleri deneydeki iki aile de yazmamalı.
- **Üslup sızıntısı:** Eleştirmen, köken satırları silinse de kendi ailesinin kod üslubunu tanıyabilir. Bu, ölçülen etkinin bir parçası sayılır.
- **Ölçüt darlığı:** Test yazamayan ama hatayı doğru anlatan eleştirmen başarısız sayılır. Kanıtsız uyarı oranı bu yüzden ayrıca raporlanır.

## 9. Ön kayıttan önce sahibin kararları

- [ ] **K1:** İki model ailesi ve sabitlenecek sürümler. *Aileler seçildi (sahip, 2026-12-31): Claude ve OpenAI. Sürümler bekliyor.*
- [ ] **K2:** Bütçe üst sınırı
- [ ] **K3:** En küçük önemli fark: 10 puan mı, 15 puan mı?
- [ ] **K4:** Görevleri ve gizli testleri kim yazacak ve kim inceleyecek? (Claude ve OpenAI modelleri yazmamalı.)
- [ ] **K5:** Gizli materyalin duracağı özel depo
- [ ] **K6:** Yanlış alarm sınırı %15 kalsın mı?
- [ ] **K7:** Ön kayıt yeri (ör. OSF) ve zamanı

Kutuları yalnızca sahip işaretler. Portföy planında ölçüm işleri Aşama 4'tedir; pilotun daha erken başlaması da sahibin kararıdır.
