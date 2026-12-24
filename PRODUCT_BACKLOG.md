# Product Backlog — ise-project-template

**Durum:** Gereksinim bağlantılı iş envanteri · **Tarih:** 24 Aralık 2026 (Europe/Istanbul)

**Kaynak baseline:** [34f3c3c1a63a](https://github.com/cigdemavci/ise-project-template/tree/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa) · **Kapanan işler:** [COMPLETED_WORK.md](COMPLETED_WORK.md)

GitHub issue/PR durumları bu derleme anındaki kayıttır. 15 açık issue, 8 açık PR; 0 kapalı issue, 5 birleştirilmiş ve 3 birleştirilmeden kapatılmış PR tarandı. `state=all`, `per_page=100` koleksiyonları son sayfaya kadar incelendi. Bir issue ve onu gerçekleştiren PR farklı izleme nesneleridir; satır sayıları bağımsız ürün özelliği sayısı değildir.

Öncelikler ve atamalar kaynak kayıttan alınır; belirtilmeyenler atanmış/onaylanmış sayılmaz. Açık PR'lar inceleme işidir; ürünün teslim edildiğini göstermez. Bu belgeler canlı GitHub durumunun yerine geçen onay kaydı değildir.

## Açık işler

| İş | Durum | Öncelik | Atanan | Gereksinim / kaynak ihtiyaç | Kabul veya sonraki kanıt |
|---|---|---|---|---|---|
| [Issue #11 — [Assurance] Resolve independent review findings F-01–F-06 before SCM baseline rollout](https://github.com/cigdemavci/ise-project-template/issues/11) | AÇIK | öncelik: P0 | Atanmamış | [SPEC-002 / S1–S5 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/d873747936cf64468b3b1c304739b440477292fd/docs/specs/SPEC-002-scm-baseline.md#L25) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [Issue #14 — RM-A08 — Bağımsız gizli kabul testlerinin insan yönetimi](https://github.com/cigdemavci/ise-project-template/issues/14) | AÇIK | öncelik: P1 | @cigdemavci | [BREQ-I014 (taslak)](PRODUCT_BACKLOG.md#breq-i014) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [Issue #15 — RM-A03 / aksiyon 2.1: PR #10 düzeltmelerinin bağımsız yeniden incelemesi](https://github.com/cigdemavci/ise-project-template/issues/15) | AÇIK | öncelik: P0 | @cigdemavci | [SPEC-002 / S1–S5 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/d873747936cf64468b3b1c304739b440477292fd/docs/specs/SPEC-002-scm-baseline.md#L25) | Bağımsız inceleme metni PR 10'da; her bulgunun durumu yazılı; sahip kararı kayıtlı. |
| [Issue #16 — Aksiyon 4.1 / RM-A07: Ajan ve deney köken kaydı (yapay zekâ malzeme listesi şeması)](https://github.com/cigdemavci/ise-project-template/issues/16) | AÇIK | öncelik: P1 | Atanmamış | [BREQ-I016 (taslak)](PRODUCT_BACKLOG.md#breq-i016) | Kayıtsız bir ajan commit'i CI'da kırmızı; örnek kayıt şemaya uyuyor. |
| [Issue #17 — RM-A06: Kabul kriteri–test bağlantısı ve bağımsız yazar kaydı](https://github.com/cigdemavci/ise-project-template/issues/17) | AÇIK | öncelik: P1 | Atanmamış | [BREQ-I017 (taslak)](PRODUCT_BACKLOG.md#breq-i017) | Kriteri eksik bir değişiklik CI'da reddediliyor; yazar kaydı her testte var. |
| [Issue #18 — RM-A09: Sözde test edilmiş metotlar ve pass^k değerlendirme pilotu](https://github.com/cigdemavci/ise-project-template/issues/18) | AÇIK | öncelik: P2 | Atanmamış | [BREQ-I018 (taslak)](PRODUCT_BACKLOG.md#breq-i018) | Yerleştirilen hataların yakalanma oranı ve tekrarlı koşu raporu yayımlandı. |
| [Issue #19 — Aksiyon 4.6 / RM-A11 (kısmi): Ajan iş kaydına yalnız sona ekleme denetimi](https://github.com/cigdemavci/ise-project-template/issues/19) | AÇIK | öncelik: P1 | Atanmamış | [SPEC-002 / S2 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/d873747936cf64468b3b1c304739b440477292fd/docs/specs/SPEC-002-scm-baseline.md#L42) | Kayıttaki eski bir girdi değiştirilince CI kırmızı. |
| [Issue #20 — RM-A15: Bağımlılık varlık denetimi (uydurma paket adları)](https://github.com/cigdemavci/ise-project-template/issues/20) | AÇIK | öncelik: P2 | Atanmamış | [BREQ-I020 (taslak)](PRODUCT_BACKLOG.md#breq-i020) | Uydurma bir paket adı CI'da reddediliyor ya da mevcut kontrolün bunu yaptığı kanıtlandı. |
| [Issue #21 — Aksiyon 5.3: Tek insan kipinin bir yıl sonra değerlendirilmesi](https://github.com/cigdemavci/ise-project-template/issues/21) | AÇIK | öncelik: P2 | @cigdemavci | [SPEC-003 / T1–T6 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/c20668318c8aeb772559e6df817419feed573713/docs/specs/SPEC-003-single-human-approval.md#L17) | Ölçüm ve karar bu issue'da yazılı. |
| [Issue #22 — Aksiyon 6.3: İnceleyici dikkati ölçümü (bilerek hata yerleştirilmiş PR'lar)](https://github.com/cigdemavci/ise-project-template/issues/22) | AÇIK | öncelik: P2 | @cigdemavci | [BREQ-I022 (taslak)](PRODUCT_BACKLOG.md#breq-i022) | Bir ölçüm turu tamamlandı ve raporlandı. |
| [Issue #23 — Aksiyon 6.5: Yazılım ve yapay zekâ malzeme listesi, yapı köken belgesi](https://github.com/cigdemavci/ise-project-template/issues/23) | AÇIK | öncelik: P2 | Atanmamış | [BREQ-I023 (taslak)](PRODUCT_BACKLOG.md#breq-i023) | Bir sürümde SBOM ve köken belgesi üretilip doğrulandı. |
| [Issue #24 — Aksiyon 6.6: Kriptografi envanteri ve imza geçiş planı (2030 öncesi)](https://github.com/cigdemavci/ise-project-template/issues/24) | AÇIK | öncelik: P2 | @cigdemavci | [BREQ-I024 (taslak)](PRODUCT_BACKLOG.md#breq-i024) | Onaylı geçiş planı 2030 öncesi hazır. |
| [Issue #25 — Proje planı: ise-project-template (Aralık 2026 → )](https://github.com/cigdemavci/ise-project-template/issues/25) | AÇIK | Belirtilmemiş | @cigdemavci | [BREQ-I025 (taslak)](PRODUCT_BACKLOG.md#breq-i025) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [Issue #27 — ⚠️ Kümülatif AI Sürüklenmesi — Zorunlu Mimari İnceleme](https://github.com/cigdemavci/ise-project-template/issues/27) | AÇIK | Belirtilmemiş | Atanmamış | [BREQ-I027 (taslak)](PRODUCT_BACKLOG.md#breq-i027) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [Issue #29 — Lab-wide CI: require unit, integration and automated regression suites](https://github.com/cigdemavci/ise-project-template/issues/29) | AÇIK | Belirtilmemiş | Atanmamış | [CI-01–CI-07 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/21a1cd9410cd11ad93a3a2f0a5cd338117ea77f5/docs/specs/SPEC-CI-TEST-001.md#L5) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [PR #8 — Performans ölçüm planı (5 seviye, mevcut durum denetimi)](https://github.com/cigdemavci/ise-project-template/pull/8) | AÇIK PR / inceleme | öncelik: P1 | Atanmamış | [BREQ-P008 (taslak)](PRODUCT_BACKLOG.md#breq-p008) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [PR #9 — Provenance gate: accept AI Co-Authored-By line as commit-side AI record](https://github.com/cigdemavci/ise-project-template/pull/9) | AÇIK PR / inceleme | öncelik: P1 | Atanmamış | [SPEC-001 / K8](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/docs/specs/SPEC-001-assurance-gate-hardening.md#L50) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [PR #10 — SCM temel çizgisi: boş geçiş koruması, kayıt bütünlüğü, ajan worktree, Git yapılandırma (SPEC-002)](https://github.com/cigdemavci/ise-project-template/pull/10) | TASLAK PR | öncelik: P0 | @cigdemavci | [SPEC-002 / S1–S5 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/d873747936cf64468b3b1c304739b440477292fd/docs/specs/SPEC-002-scm-baseline.md#L25) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [PR #13 — feat(approvals): SPEC-003 tek insan kipi (varsayılan kapalı)](https://github.com/cigdemavci/ise-project-template/pull/13) | TASLAK PR | öncelik: P0 | Atanmamış | [SPEC-003 / T1–T6 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/c20668318c8aeb772559e6df817419feed573713/docs/specs/SPEC-003-single-human-approval.md#L17) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [PR #26 — feat(spr): native Git & GitHub SPR/Bugfix tracking system (SPEC-004)](https://github.com/cigdemavci/ise-project-template/pull/26) | TASLAK PR | öncelik: P2 | @cigdemavci | [SPEC-004 / kabul kriterleri (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/eeb49a8298c7e15538f22f748e38a5fd75226065/docs/specs/SPEC-004-native-spr-bugfix-tracking.md#L98) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [PR #28 — docs: specify integrated delivery and operational assurance v4.0 proposal](https://github.com/cigdemavci/ise-project-template/pull/28) | TASLAK PR | Belirtilmemiş | Atanmamış | [SPEC-OPS-001 / R01–R11 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/7f3b1beb7eb26d7b510a1579880c4d8ae2f59765/docs/specs/SPEC-OPS-001-integrated-delivery.md#L15) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [PR #30 — CI: reusable mandatory unit, integration and regression test gates](https://github.com/cigdemavci/ise-project-template/pull/30) | TASLAK PR | Belirtilmemiş | Atanmamış | [CI-01–CI-07 (PR taslağı)](https://github.com/cigdemavci/ise-project-template/blob/21a1cd9410cd11ad93a3a2f0a5cd338117ea77f5/docs/specs/SPEC-CI-TEST-001.md#L5) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |
| [PR #31 — docs: project-specific process tailoring](https://github.com/cigdemavci/ise-project-template/pull/31) | TASLAK PR | Belirtilmemiş | Atanmamış | [BREQ-P031 (taslak)](PRODUCT_BACKLOG.md#breq-p031) | Kaynak işin kapsamı ve kabul/inceleme kanıtı tamamlanıp ilgili revision üzerinde kaydedilmeli. |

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
