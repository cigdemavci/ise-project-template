# Product Backlog — ise-project-template

**Durum:** Gereksinim bağlantılı iş envanteri · **Tarih:** 24 Aralık 2026 (Europe/Istanbul)

**Kaynak baseline:** [34f3c3c1a63a](https://github.com/cigdemavci/ise-project-template/tree/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa) · **Kapanan işler:** [COMPLETED_WORK.md](COMPLETED_WORK.md)

GitHub issue/PR durumları bu derleme anındaki kayıttır. 15 açık issue, 8 açık PR; 0 kapalı issue, 5 birleştirilmiş ve 3 birleştirilmeden kapatılmış PR tarandı. `state=all`, `per_page=100` koleksiyonları son sayfaya kadar incelendi. Bir issue ve onu gerçekleştiren PR farklı izleme nesneleridir; satır sayıları bağımsız ürün özelliği sayısı değildir.

Kaynak önceliği ve atamalar kaynak kayıttan alınır; belirtilmeyenler atanmış/onaylanmış sayılmaz. Plan önceliği, efor, Major/Minor, kritiklik ve sıra bu güncellemede mevcut kapsama dayanarak atanmış ilk planlama değerleridir. Açık PR'lar inceleme işidir; ürünün teslim edildiğini göstermez. Bu belgeler canlı GitHub durumunun yerine geçen onay kaydı değildir.

## Efor, öncelik ve kritiklik ölçeği

**Planlama güncellemesi:** 24 Aralık 2026. Aşağıdaki değerler mevcut iş/kabul kapsamından çıkarılan ilk mühendislik tahminleridir; ölçülmüş süre, gerçekleşmiş efor veya teslim tarihi taahhüdü değildir. Kullanıcının bu güncelleme talebi doğrultusunda planlama alanlarına atanmıştır; kaynak issue önceliği, atanan kişi, gereksinim onayı ve iş durumu ayrı tutulur.

| Alan | Ölçek / yorum |
| --- | --- |
| Kalan efor (kişi-gün) | 1 kişi-gün = 8 saat etkin çalışma. Aralık; analiz, uygulama veya belge üretimi, ilgili testler ve bir inceleme/düzeltme turunu kapsar. Onay bekleme, donanım kuyruğu ve gözetimsiz deney çalışma süresi hariçtir. Araştırma belirsizliğinde aralık geniş tutulur; ilk teknik inceleme/deney sonrası güncellenir. |
| Plan önceliği | P0: güvenli kullanım, gönderim veya mevcut teslimi engelleyen iş; P1: sonraki çalışma diliminde ele alınacak ana gereksinim veya bağımlılık; P2: planlı normal geliştirme/doğrulama; P3: mevcut teslimin dışında isteğe bağlı iyileştirme. |
| Major / Minor | Major: temel davranış, mimari, arayüz/veri sözleşmesi, deney tasarımı veya ana bilimsel iddiayı değiştiren/genişleten iş. Minor: bu sözleşme ve iddiaları değiştirmeyen yerel düzeltme, belge veya bakım işi. Bu alan sürüm numarası veya hata şiddeti değildir. Küçük eforlu bir iş Major olabilir. |
| Kritiklik | Kritik: güvenli kullanım, veri bütünlüğü veya ana bilimsel sonucun geçerliliği için engelleyici risk. Yüksek: ana işlevi, güvenilirliği veya kabul kanıtını önemli ölçüde etkiler. Orta: etkisi sınırlı, yönetilebilir bağımlılık ya da kalite riski. Düşük: ağırlıkla sunum, bakım veya kolaylık etkisi. |
| Sıra ve gerekçe | Proje içi önerilen ele alma sırası; bağımlılık, teslim değeri ve risk gerekçesiyle birlikte verilir. Önkoşul niteliğindeki P1/P2 iş, bağımlı P0 işin tamamlanmasından önce başlayabilir. |

Kaynak önceliği bulunan kayıtlarda bu değer korunur; **Plan önceliği** bu güncellemenin planlama kararıdır. Kritiklik ile öncelik birbirinin otomatik karşılığı değildir. Açık PR satırlarının eforu kalan inceleme/uyarlama işidir; ilişkili issue'nun toplam kapsamına dahildir ve proje toplamına ikinci kez eklenmemelidir. Tamamlanan kayıtların gerçekleşmiş eforu geriye dönük uydurulmaz; açık iş durumları bu tahmin güncellemesiyle değiştirilmez.

## Açık işler

| İş | Durum | Kaynak önceliği | Atanan | Gereksinim / kaynak ihtiyaç | Kabul veya sonraki kanıt | Kalan efor (kişi-gün) | Plan önceliği | Major / Minor | Kritiklik | Sıra ve gerekçe |
|---|---|---|---|---|---|---|---|---|---|---|
| [Issue #11 — [Assurance] Resolve independent review findings F-01–F-06 before SCM baseline rollout](https://github.com/cigdemavci/ise-project-template/issues/11) | AÇIK | öncelik: P0 | Atanmamış | [SPEC-002 / S1–S5 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/d873747936cf64468b3b1c304739b440477292fd/docs/specs/SPEC-002-scm-baseline.md#L25) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 2–4 | P0 | Major | Kritik | 04 — SCM yayılımını bloke eden F-01–F-06 için mevcut düzeltmeleri ve kalan kanıt/negatif test boşluklarını uzlaştır; PR #10 kodu baştan yazılmaz. Bağımsız son inceleme #15 kapsamındadır. |
| [Issue #14 — RM-A08 — Bağımsız gizli kabul testlerinin insan yönetimi](https://github.com/cigdemavci/ise-project-template/issues/14) | AÇIK | öncelik: P1 | @cigdemavci | [BREQ-I014 (taslak)](PRODUCT_BACKLOG.md#breq-i014) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 1.5–3 | P1 | Major | Kritik | 11 — #17 ve el kitabı #9 sonrasında insan yönetimindeki test beklentisi, erişim sınırı ve negatif kanıtı gözden geçir; gizli test içeriğini ajan kaydına taşıma. |
| [Issue #15 — RM-A03 / aksiyon 2.1: PR #10 düzeltmelerinin bağımsız yeniden incelemesi](https://github.com/cigdemavci/ise-project-template/issues/15) | AÇIK | öncelik: P0 | @cigdemavci | [SPEC-002 / S1–S5 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/d873747936cf64468b3b1c304739b440477292fd/docs/specs/SPEC-002-scm-baseline.md#L25) | Bağımsız inceleme metni PR 10'da; her bulgunun durumu yazılı; sahip kararı kayıtlı. | 1–2 | P0 | Minor | Kritik | 05 — #11 düzeltmelerinden sonra bağımsız inceleyici altı bulguyu güncel revision ile eşler ve sahip kararını hazırlar; #11 teknik düzeltme eforundan ayrı bağımsız güvence turudur. |
| [Issue #16 — Aksiyon 4.1 / RM-A07: Ajan ve deney köken kaydı (yapay zekâ malzeme listesi şeması)](https://github.com/cigdemavci/ise-project-template/issues/16) | AÇIK | öncelik: P1 | Atanmamış | [BREQ-I016 (taslak)](PRODUCT_BACKLOG.md#breq-i016) | Kayıtsız bir ajan commit'i CI'da kırmızı; örnek kayıt şemaya uyuyor. | 2–4 | P1 | Major | Yüksek | 12 — Sürümlü ajan/deney şeması, örnek kayıt ve eksik kayıt reddi doğrulanır; PR #9 ve el kitabı #7 kimlik altyapısından yararlanılır. |
| [Issue #17 — RM-A06: Kabul kriteri–test bağlantısı ve bağımsız yazar kaydı](https://github.com/cigdemavci/ise-project-template/issues/17) | AÇIK | öncelik: P1 | Atanmamış | [BREQ-I017 (taslak)](PRODUCT_BACKLOG.md#breq-i017) | Kriteri eksik bir değişiklik CI'da reddediliyor; yazar kaydı her testte var. | 3–5 | P1 | Major | Yüksek | 10 — #15 sonrasında kriter–test eşlemesi, bağımsız yazar/oturum kaydı ve eksik kriter negatif testini tamamla; #18 pilotunun önkoşuludur. |
| [Issue #18 — RM-A09: Sözde test edilmiş metotlar ve pass^k değerlendirme pilotu](https://github.com/cigdemavci/ise-project-template/issues/18) | AÇIK | öncelik: P2 | Atanmamış | [BREQ-I018 (taslak)](PRODUCT_BACKLOG.md#breq-i018) | Yerleştirilen hataların yakalanma oranı ve tekrarlı koşu raporu yayımlandı. | 3–6 | P2 | Major | Yüksek | 19 — #17, köken kaydı ve ölçüm planı sonrası yerleştirilmiş hata seti, tekrarlı koşu tasarımı ve belirsizlik raporu hazırlanır; gözetimsiz koşu zamanı hariçtir. |
| [Issue #19 — Aksiyon 4.6 / RM-A11 (kısmi): Ajan iş kaydına yalnız sona ekleme denetimi](https://github.com/cigdemavci/ise-project-template/issues/19) | AÇIK | öncelik: P1 | Atanmamış | [SPEC-002 / S2 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/d873747936cf64468b3b1c304739b440477292fd/docs/specs/SPEC-002-scm-baseline.md#L42) | Kayıttaki eski bir girdi değiştirilince CI kırmızı. | 1–2 | P1 | Minor | Yüksek | 13 — PR #10 temelindeki kurcalama/kesme/yeniden sıralama negatif kanıtını tamamla; #11 ile ortak kayıt bütünlüğü düzeltmesi ayrıca toplanmaz. |
| [Issue #20 — RM-A15: Bağımlılık varlık denetimi (uydurma paket adları)](https://github.com/cigdemavci/ise-project-template/issues/20) | AÇIK | öncelik: P2 | Atanmamış | [BREQ-I020 (taslak)](PRODUCT_BACKLOG.md#breq-i020) | Uydurma bir paket adı CI'da reddediliyor ya da mevcut kontrolün bunu yaptığı kanıtlandı. | 1–2 | P2 | Minor | Yüksek | 14 — Önce mevcut bağımlılık kontrolünün varlık doğrulamasını incele, yalnız eksik kısmı ve sahte paket reddi kanıtını tamamla. |
| [Issue #21 — Aksiyon 5.3: Tek insan kipinin bir yıl sonra değerlendirilmesi](https://github.com/cigdemavci/ise-project-template/issues/21) | AÇIK | öncelik: P2 | @cigdemavci | [SPEC-003 / T1–T6 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/c20668318c8aeb772559e6df817419feed573713/docs/specs/SPEC-003-single-human-approval.md#L17) | Ölçüm ve karar bu issue'da yazılı. | 1–2.5 | P3 | Minor | Orta | 23 — PR #13 kipi etkinleştirilmişse bir yıllık gözlemden sonra kullanım/kusur verisini derleyip sürdür–değiştir–kapat kararı hazırla; bir yıllık bekleme efora dahil değildir. |
| [Issue #22 — Aksiyon 6.3: İnceleyici dikkati ölçümü (bilerek hata yerleştirilmiş PR'lar)](https://github.com/cigdemavci/ise-project-template/issues/22) | AÇIK | öncelik: P2 | @cigdemavci | [BREQ-I022 (taslak)](PRODUCT_BACKLOG.md#breq-i022) | Bir ölçüm turu tamamlandı ve raporlandı. | 3–5 | P2 | Major | Orta | 20 — Sahipçe belirlenen etik çerçeve ardından hata ekilmiş PR deneyi, bir ölçüm turu ve analiz yapılır; #18 hata setinden yararlanılır, yeniden üretilmez. |
| [Issue #23 — Aksiyon 6.5: Yazılım ve yapay zekâ malzeme listesi, yapı köken belgesi](https://github.com/cigdemavci/ise-project-template/issues/23) | AÇIK | öncelik: P2 | Atanmamış | [BREQ-I023 (taslak)](PRODUCT_BACKLOG.md#breq-i023) | Bir sürümde SBOM ve köken belgesi üretilip doğrulandı. | 2–4 | P2 | Major | Yüksek | 21 — #16 köken şeması ve çalışan CI sonrası onaylı araçla bir sürümün SBOM/AI envanteri ve yapı kökeni üretim/doğrulamasını tamamla. |
| [Issue #24 — Aksiyon 6.6: Kriptografi envanteri ve imza geçiş planı (2030 öncesi)](https://github.com/cigdemavci/ise-project-template/issues/24) | AÇIK | öncelik: P2 | @cigdemavci | [BREQ-I024 (taslak)](PRODUCT_BACKLOG.md#breq-i024) | Onaylı geçiş planı 2030 öncesi hazır. | 2–4 | P2 | Major | Yüksek | 22 — Mevcut imza/şifreleme bileşenlerinin envanteri ve yerleşik kütüphanelere geçiş planı hazırlanır; geçiş bağımlılıkları, uyumluluk kanıtı ve sahip incelemesi aralığa dahildir. |
| [Issue #25 — Proje planı: ise-project-template (Aralık 2026 → )](https://github.com/cigdemavci/ise-project-template/issues/25) | AÇIK | Belirtilmemiş | @cigdemavci | [BREQ-I025 (taslak)](PRODUCT_BACKLOG.md#breq-i025) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 0.5–1.5 | P1 | Minor | Orta | 01 — Yalnız kalan kilometre taşı, bağımlılık ve kapanış kanıtı koordinasyonu; alt işlerin uygulama/inceleme eforları bu üst plana eklenmez. |
| [Issue #27 — ⚠️ Kümülatif AI Sürüklenmesi — Zorunlu Mimari İnceleme](https://github.com/cigdemavci/ise-project-template/issues/27) | AÇIK | Belirtilmemiş | Atanmamış | [BREQ-I027 (taslak)](PRODUCT_BACKLOG.md#breq-i027) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 2–4 | P0 | Minor | Yüksek | 03 — Sürüklenme raporunun işaretlediği kontrol ve mimari dosyaları mevcut revision üzerinde incele; belge varlığı yerine bulgu/karar üret, düzeltmeleri ilgili işlere yönlendir. |
| [Issue #29 — Lab-wide CI: require unit, integration and automated regression suites](https://github.com/cigdemavci/ise-project-template/issues/29) | AÇIK | Belirtilmemiş | Atanmamış | [CI-01–CI-07 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/21a1cd9410cd11ad93a3a2f0a5cd338117ea77f5/docs/specs/SPEC-CI-TEST-001.md#L5) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 3–6 | P0 | Major | Kritik | 15 — Üç ayrı dolu test kapısının kalan uyarlama, bağımsız inceleme ve negatif merge kanıtı tamamlanır; PR #30 incelemesi dahildir, proje başına test yazımı kendi backlogunda kalır. |
| [PR #8 — Performans ölçüm planı (5 seviye, mevcut durum denetimi)](https://github.com/cigdemavci/ise-project-template/pull/8) | AÇIK PR / inceleme | öncelik: P1 | Atanmamış | [BREQ-P008 (taslak)](PRODUCT_BACKLOG.md#breq-p008) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 1–2 | P1 | Major | Orta | 09 — Kaynak plandaki PR #10 → #13 → #9 → #8 sırasını izleyerek beş ölçüm seviyesinin tanım, veri kaynağı ve pilot uygulanabilirliğini incele; ölçümler henüz yapılmış sayılmaz. |
| [PR #9 — Provenance gate: accept AI Co-Authored-By line as commit-side AI record](https://github.com/cigdemavci/ise-project-template/pull/9) | AÇIK PR / inceleme | öncelik: P1 | Atanmamış | [SPEC-001 / K8](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/docs/specs/SPEC-001-assurance-gate-hardening.md#L50) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 0.5–1 | P1 | Major | Yüksek | 08 — PR #13 sonrasında Co-Authored-By kaydının K8 köken sözleşmesini karşılayıp karşılamadığını ve eksik kayıtta reddi incele; küçük efor, temel kanıt sözleşmesi etkisi. |
| [PR #10 — SCM temel çizgisi: boş geçiş koruması, kayıt bütünlüğü, ajan worktree, Git yapılandırma (SPEC-002)](https://github.com/cigdemavci/ise-project-template/pull/10) | TASLAK PR | öncelik: P0 | @cigdemavci | [SPEC-002 / S1–S5 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/d873747936cf64468b3b1c304739b440477292fd/docs/specs/SPEC-002-scm-baseline.md#L25) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 0.5–1.5 | P0 | Major | Kritik | 06 — #11 ve #15 tamamlanınca SCM revision, kanıt ve kalan uyarlama incelemesi; efor #11/#15 kapsamına dahildir, ikinci kez toplanmaz. |
| [PR #13 — feat(approvals): SPEC-003 tek insan kipi (varsayılan kapalı)](https://github.com/cigdemavci/ise-project-template/pull/13) | TASLAK PR | öncelik: P0 | Atanmamış | [SPEC-003 / T1–T6 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/c20668318c8aeb772559e6df817419feed573713/docs/specs/SPEC-003-single-human-approval.md#L17) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 1–2.5 | P0 | Major | Kritik | 07 — PR #10 sonrasında varsayılan-kapalı tek insan kipinin T1–T6, bağımsız inceleme ve etkinleştirme sınırlarını doğrula; tahmin insan onayı veya kipi açma kararı değildir. |
| [PR #26 — feat(spr): native Git & GitHub SPR/Bugfix tracking system (SPEC-004)](https://github.com/cigdemavci/ise-project-template/pull/26) | TASLAK PR | öncelik: P2 | @cigdemavci | [SPEC-004 / kabul kriterleri (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/eeb49a8298c7e15538f22f748e38a5fd75226065/docs/specs/SPEC-004-native-spr-bugfix-tracking.md#L98) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 1–2 | P1 | Major | Yüksek | 17 — SCM ve CI tabanından sonra yerel SPR/bugfix akışının kabul kriterlerini, gereksinim–kusur–kanıt bağını ve kalan düzeltmeleri incele. |
| [PR #28 — docs: specify integrated delivery and operational assurance v4.0 proposal](https://github.com/cigdemavci/ise-project-template/pull/28) | TASLAK PR | Belirtilmemiş | Atanmamış | [SPEC-OPS-001 / R01–R11 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/7f3b1beb7eb26d7b510a1579880c4d8ae2f59765/docs/specs/SPEC-OPS-001-integrated-delivery.md#L15) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 1–2.5 | P2 | Major | Yüksek | 18 — R01–R11 teslim/operasyon sözleşmesini mevcut CI ve SPR akışıyla uzlaştır; bu aralık belge incelemesi içindir, v4.0 uygulamasını içermez. |
| [PR #30 — CI: reusable mandatory unit, integration and regression test gates](https://github.com/cigdemavci/ise-project-template/pull/30) | TASLAK PR | Belirtilmemiş | Atanmamış | [CI-01–CI-07 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/21a1cd9410cd11ad93a3a2f0a5cd338117ea77f5/docs/specs/SPEC-CI-TEST-001.md#L5) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 1–2 | P0 | Major | Kritik | 16 — #29 kapsamındaki yeniden kullanılabilir unit/integration/regression iş akışını ve zorunlu kontrol adlarını incele; #29 eforuna dahildir. |
| [PR #31 — docs: project-specific process tailoring](https://github.com/cigdemavci/ise-project-template/pull/31) | TASLAK PR | Belirtilmemiş | Atanmamış | [BREQ-P031 (taslak)](PRODUCT_BACKLOG.md#breq-p031) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. | 0.5–1.5 | P1 | Minor | Orta | 02 — Şablonun süreç seçimlerini mevcut kontrol kanıtıyla karşılaştırıp evre istisnalarını belge düzeyinde düzelt; süreç seçimi uygulama kanıtı sayılmaz. |

## Efor sayımı ve bağımlılık notları

Sıra sütunu proje içi önerilen ele alma sırasıdır; mevcut iş tablosunun kaynak sırası korunmuştur. Hazırlık işleri paralel ilerleyebilir; bağlı işlerin kabulü önkoşulları sağlanmadan tamamlanmış sayılmaz.

- Issue #25 yalnız plan/koordinasyon eforudur. Uygulama ve deney işleri ilgili satırlarda tahmin edilmiştir.
- PR #10 kalan teknik uyarlaması Issue #11, bağımsız incelemesi Issue #15 kapsamındadır. Issue #19 ortak kayıt bütünlüğü kapsamı da #11 içinde sayılır. PR #30 incelemesi Issue #29 kapsamındadır; bu satırlar aynı proje toplamına yeniden eklenmez.
- Kaynak proje planının PR #10 → #13 → #9 → #8 sırası korunmuştur. Issue #14 için el kitabı #9, Issue #16 için el kitabı #7 dış önkoşulları ayrıca geçerlidir.
- Issue #21 koşulludur: tek insan kipi kullanılmadıysa bir yıllık değerlendirme henüz başlayamaz. Efor etkin inceleme emeğidir; gözlem yılı takvim süresi ayrıca izlenir.

Kapsam örtüşmeleri ve dış proje bağımlılıkları nedeniyle satırlar körlemesine toplanarak tek bir portföy teslim süresi çıkarılmaz.

## Değişiklik kaydı

| Tarih | Değişiklik | Dayanak / sınır |
| --- | --- | --- |
| 24 Aralık 2026 | 23 açık işe kalan efor aralığı, plan önceliği, Major/Minor, kritiklik ve gerekçeli sıra eklendi; Öncelik sütunu Kaynak önceliği olarak adlandırıldı. | Kullanıcının planlama güncellemesi talebi ve mevcut iş/kabul kapsamı. Kaynak kimlik, durum, atama, bağlantı ve gereksinim/kabul metinleri korundu; gereksinim veya merge onayı verilmedi. |

## Kaynak ve güncelleme kuralı

- İşlerin kanonik durumu GitHub issue/PR kayıtlarıdır. Yeni iş, durum değişikliği veya merge sonrasında ilgili satır ve gereksinim bağlantısı aynı dokümantasyon değişikliğinde güncellenmelidir.
- Kapanış kaydına issue sonucu, birleşen PR/commit, tarih ve kabul/kanıt bağlantısı birlikte yazılır. `not_planned`, duplicate veya birleştirilmeden kapatma, tamamlanmış ürün teslimi olarak sayılmaz.
- Kod veya eski test çıktısının bulunması tek başına gereksinim kabulü sayılmaz. Bu görevde üretim kodu/test değişikliği veya yeni test çalıştırması yapılmadı.
- [Proje kapsamı / README.md](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/README.md)

## Taslak gereksinim eşleme kaydı

Aşağıdaki `BREQ-*` kimlikleri bu belge için oluşturulan **izleme adaylarıdır**; mevcut veya insan tarafından onaylanmış SRS kimliği değildir. Her aday kaynak işin ifade ettiği ihtiyacı gösterir. İlgili ölçülebilir SRS/kabul kriteri onaylandığında bu bağlantı onunla değiştirilmelidir. Bir adayın kapalı PR ile ilişkisi gereksinimin kabul edildiği anlamına gelmez.

### BREQ-I027

- **İhtiyaç:** Kaynak sürüklenme raporunda işaretlenen bileşenler için mimari inceleme ve revizyona bağlı karar kaydı oluşturulmalıdır.
- **Kaynak:** [Issue #27](https://github.com/cigdemavci/ise-project-template/issues/27)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli.

### BREQ-I025

- **İhtiyaç:** Onay düzeni, açık PR bağımlılıkları, ölçüm ve uzun vadeli kararlar kaynak proje planındaki aşamalar ve kapanış kanıtlarıyla izlenmelidir.
- **Kaynak:** [Issue #25](https://github.com/cigdemavci/ise-project-template/issues/25)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli.

### BREQ-I024

- **İhtiyaç:** Kullanımdaki imza/şifreleme bileşenlerinin envanteri ve yerleşik kütüphanelere dayalı kuantum sonrası geçiş planı hazırlanıp sahip kararına bağlanmalıdır.
- **Kaynak:** [Issue #24](https://github.com/cigdemavci/ise-project-template/issues/24)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Onaylı geçiş planı 2030 öncesi hazır.

### BREQ-I023

- **İhtiyaç:** Bir sürüm için yazılım/AI malzeme listesi ve yapı köken belgesi üretilip doğrulanmalıdır.
- **Kaynak:** [Issue #23](https://github.com/cigdemavci/ise-project-template/issues/23)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Bir sürümde SBOM ve köken belgesi üretilip doğrulandı.

### BREQ-I022

- **İhtiyaç:** İnsan inceleyicilerin ajan değişikliklerindeki hataları yakalama başarısı, önceden kararlaştırılan etik çerçeve ve kayıtlı deneyle ölçülmelidir.
- **Kaynak:** [Issue #22](https://github.com/cigdemavci/ise-project-template/issues/22)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Bir ölçüm turu tamamlandı ve raporlandı.

### BREQ-I020

- **İhtiyaç:** Önerilen bağımlılığın gerçekten var olduğu mevcut veya yeni kontrolle doğrulanmalı; uydurma paket adının reddi kanıtlanmalıdır.
- **Kaynak:** [Issue #20](https://github.com/cigdemavci/ise-project-template/issues/20)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Uydurma bir paket adı CI'da reddediliyor ya da mevcut kontrolün bunu yaptığı kanıtlandı.

### BREQ-I018

- **İhtiyaç:** Testlerin yerleştirilmiş hataları yakalama oranı ve agent tekrar koşularının kararlılığı, tekrarlanabilir koşu ve belirsizlik raporuyla gösterilmelidir.
- **Kaynak:** [Issue #18](https://github.com/cigdemavci/ise-project-template/issues/18)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Yerleştirilen hataların yakalanma oranı ve tekrarlı koşu raporu yayımlandı.

### BREQ-I017

- **İhtiyaç:** Her kabul kriteri ilgili teste ve test yazarının bağımsızlık/köken kaydına bağlanmalı; eksik kriterli değişiklik kabul edilmemelidir.
- **Kaynak:** [Issue #17](https://github.com/cigdemavci/ise-project-template/issues/17)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kriteri eksik bir değişiklik CI'da reddediliyor; yazar kaydı her testte var.

### BREQ-I016

- **İhtiyaç:** Her ajan commit’i ve deney koşusu için model/sürüm, tarih, araç ve kurallar kaydı üretilmeli; kayıt eksikliği kontrol tarafından görünür kılınmalıdır.
- **Kaynak:** [Issue #16](https://github.com/cigdemavci/ise-project-template/issues/16)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kayıtsız bir ajan commit'i CI'da kırmızı; örnek kayıt şemaya uyuyor.

### BREQ-I014

- **İhtiyaç:** Gizli kabul testlerinin beklentileri, bağımsız yazarı, saklama ve erişim sınırı insan yönetiminde tanımlanmalı; olumsuz kontrol kanıtı korunmalıdır.
- **Kaynak:** [Issue #14](https://github.com/cigdemavci/ise-project-template/issues/14)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli.

### BREQ-P031

- **İhtiyaç:** Projenin kapsam ve olgunluğuna uygun süreç seçimi, koşullu uygulama, evre kapıları ve inceleme düzeni belgelenmeli; seçilen süreç ile uygulanmış kanıt ayrı gösterilmelidir.
- **Kaynak:** [PR #31](https://github.com/cigdemavci/ise-project-template/pull/31)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli.

### BREQ-P008

- **İhtiyaç:** Agent, kapı, teslimat, insan ve örüntü ölçümleri mevcut araçların sınırları, kalite/maliyet eşlemesi ve uygulanabilir pilot sırasıyla planlanmalıdır.
- **Kaynak:** [PR #8](https://github.com/cigdemavci/ise-project-template/pull/8)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli.

### BREQ-P006

- **İhtiyaç:** README’deki demo bağlantıları kaynak PR’da belirtilen yayın adreslerine yönlenmelidir.
- **Kaynak:** [PR #6](https://github.com/cigdemavci/ise-project-template/pull/6)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli.

### BREQ-P003

- **İhtiyaç:** Kilitli test değişikliği ve eksik güvence alanlarının bağlayıcı CI tarafından reddedildiği kontrollü negatif denemeyle kaydedilmelidir; deneme ürün değişikliği olarak birleştirilmemelidir.
- **Kaynak:** [PR #3](https://github.com/cigdemavci/ise-project-template/pull/3)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli.

### BREQ-P001

- **İhtiyaç:** Agent destekli SDLC çerçevesinin mimari katmanları, servis/olay ilişkileri ve literatür dayanakları izlenebilir bir belge olarak sunulmalıdır.
- **Kaynak:** [PR #1](https://github.com/cigdemavci/ise-project-template/pull/1)
- **Durum:** Taslak/onaysız; kaynak iş kapsamından türetilmiştir.
- **Kabul/karar:** Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli.

<!-- task-board-plan-20261224:start -->
## Görev panosu ve proje planı

[TASK_BOARD.md](TASK_BOARD.md) günlük durum ve issue bağlantılarını; [PROJECT_PLAN.md](PROJECT_PLAN.md) kapsam, kilometre taşları, bağımlılıklar ve kabul kanıtını gösterir.

### Issue eşleme güncellemesi — 24 Aralık 2026

Bu bağlantı güncellemesi kaynak satırları kapatmaz veya kaynak tahminleri değiştirmez. Aynı iş kapsamındaki birden çok satır tek issue altında tutulabilir.
<!-- task-board-plan-20261224:end -->
