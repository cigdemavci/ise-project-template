# Project Plan — ise-project-template

**Sürüm:** 1.0 · **Tarih:** 24 Aralık 2026 (Europe/Istanbul) · **Durum:** yürütme ve kabul planı taslağı.

[Görev panosu](TASK_BOARD.md) · [Product backlog](PRODUCT_BACKLOG.md) · [Geçmiş kapanış kayıtları](COMPLETED_WORK.md)

## 1. Amaç ve kapsam

Lab projeleri için açıklanabilir, izlenebilir ve insan incelemesine bağlı SDLC/güvence şablonunu geliştirmek.

Mevcut SCM, bağımsız test, köken, SPR, ölçüm ve CI işlerinin kalan kabul ve yayılım sırası.

## 2. Mevcut temel çizgi

Kaynak: [cigdemavci/ise-project-template @ 634cd4b09e22](https://github.com/cigdemavci/ise-project-template/tree/634cd4b09e22a72a886e4249157d1e519aa6f2bb). Güncel backlog ve açık issue/PR kayıtları planın dayanağıdır. Yeni bir plan dosyasının eklenmesi mevcut araştırma, test, deployment veya insan onayının tamamlandığını göstermez.

Mevcut proje planı issue’su [#25](https://github.com/cigdemavci/ise-project-template/issues/25) ana koordinasyon kaydıdır. Oradaki tarihler açıkça taslaktır; geçmiş 20 Aralık 2026 hedefi tamamlanmış kabul edilmez. Aşağıdaki sıra o planı Markdown belgeye taşır ve güncel kanıt ihtiyacını açıklar.

## 3. Çıktılar ve kabul

Kabul edilmiş SCM/CI revisionları, gereksinim–test–kanıt bağlantıları, pilot ölçüm kayıtları ve açık kararlar.

- Her işin requirement/backlog kaydı ve takip issue’su bağlantılıdır.
- Sonuç, girdi/ortam ve commit/revision ile birlikte kaydedilir; başarısız sonuç veya eksik kanıt açık tutulur.
- Riskli politika, test kilidi veya runtime değişikliği gerekiyorsa kendi yetki ve inceleme sürecinden geçer.
- Bir iş ancak kabul ölçütü karşılanıp gerekli inceleme/kapanış kanıtı kaydedildiğinde Done olur.

## 4. Kilometre taşları ve bağımlılıklar

| Kapı | İş paketi | Hedef / zamanlama | Önkoşul | Takip | Çıkış kanıtı |
| --- | --- | --- | --- | --- | --- |
| M1 | Onay ve inceleme temelini hazırla | Kaynak taslak hedef 2026-12-20; geçmiş hedef, yeniden planlama gerekli | Hesap/Ruleset, bağımsız inceleme ve mimari sürüklenme bulguları | [#11](https://github.com/cigdemavci/ise-project-template/issues/11), [#15](https://github.com/cigdemavci/ise-project-template/issues/15), [#27](https://github.com/cigdemavci/ise-project-template/issues/27) | Sürüm bağlantılı bulgu/karar paketi ve uygun inceleme yetkisi |
| M2 | SCM ve onay PR sırasını sonuçlandır | Kaynak taslak hedef 2027-01-10 | M1; PR #10 → #13 → #9 → #8 | [#10](https://github.com/cigdemavci/ise-project-template/pull/10), [#13](https://github.com/cigdemavci/ise-project-template/pull/13), [#9](https://github.com/cigdemavci/ise-project-template/pull/9), [#8](https://github.com/cigdemavci/ise-project-template/pull/8) | Her PR için merge, gerekçeli kapanış veya tarihli bekletme kararı |
| M3 | Test, köken, CI ve SPR kanıtını tamamla | M2 sonrası; takvim kapasiteyle netleştirilecek | M2 ve kabul–test sözleşmesi | [#16](https://github.com/cigdemavci/ise-project-template/issues/16), [#17](https://github.com/cigdemavci/ise-project-template/issues/17), [#19](https://github.com/cigdemavci/ise-project-template/issues/19), [#20](https://github.com/cigdemavci/ise-project-template/issues/20), [#29](https://github.com/cigdemavci/ise-project-template/issues/29) | Dolu test süitleri, negatif kontrol kanıtı, gereksinim eşlemesi |
| M4 | Ölçüm pilotu ve uzun vadeli kararlar | Kaynak plan: 2027-06-30; 2027-12-31; 2030-12-31 | M2/M3; tek insan kipi için etkinleştirme+gözlem koşulu | [#18](https://github.com/cigdemavci/ise-project-template/issues/18), [#21](https://github.com/cigdemavci/ise-project-template/issues/21), [#22](https://github.com/cigdemavci/ise-project-template/issues/22), [#23](https://github.com/cigdemavci/ise-project-template/issues/23), [#24](https://github.com/cigdemavci/ise-project-template/issues/24) | Ölçüm raporu; yerleşik kütüphanelerle geçiş envanteri/uyumluluk planı |

## 5. Sorumluluk, kapasite ve efor

Mevcut GitHub assignee kayıtları panoya taşınır. Atanmamış işler atanmamış bırakılmıştır; belge yeni bir kişiye iş yükü atamaz. İş sahibi uygulama ve kanıtı, bağımsız inceleyici kabul incelemesini, proje/lab sorumlusu kapsam ve kaynak kararını üstlenir; isimler mevcut atama veya ayrı kayıtla teyit edilir.

Backlogdaki kişi-gün aralıkları ilk planlama tahminidir. Takvim süresiyle aynı değildir; veri/donanım erişimi, inceleme ve onay beklemesi ayrıca değerlendirilir. Birbiriyle örtüşen issue–PR, üst plan–alt iş ve aynı bulgu kayıtlarının eforu iki kez toplanmaz. Kaynakta olmayan efor, bütçe, son tarih ve kapasite TBD bırakılır.

## 6. Risk ve karar kaydı

| Risk / belirsizlik | Plan içindeki karşılığı |
| --- | --- |
| Taslak kontrol veya başarılı test kaydının etkin dal koruması ve geçerli insan onayı yerine kullanılması. | Kabul kanıtı ve iddia sınırı kaynak revisionı ile birlikte incelenir. |
| Sorumlu veya kapasite teyit edilmemiş iş | Ready’ye alınmadan sahibi ve uygulanabilir zaman dilimi belirlenir. |
| Üst/alt proje, veri veya dış kaynak bağımlılığı | Engel issue’da kaydedilir; plan kaydı çalışmayı tamamlandı saymaz. |
| Önceki dokümanın değişmesi veya PR’ın kapanması | Güncel branch/issue durumu okunur; kaynak ve linkler aynı değişiklikte güncellenir. |

## 7. Yürütme ve bakım

Her çalışma diliminin başında Ready işleri ve engeller gözden geçirilir. Bir iş başlatılınca issue kaydı ve pano; kapsam/öncelik değişince backlog ve plan; teslimde ise ilgili PR/kanıt bağlantısı güncellenir. İnceleme ve kapanış gereklilikleri mevcut depo kurallarıyla yürütülür. Bu Markdown panosu için otomatik GitHub Projects veya otomatik senkronizasyon kurulmuş değildir.

## Değişiklik kaydı

| Tarih | Değişiklik | Kanıt sınırı |
| --- | --- | --- |
| 2026-12-24 | Projeye özel plan, görev panosu ve ilgili issue eşlemeleri eklendi. | Kaynak iş durumları, gereksinimler ve önceki ayrıntılı planlar korundu; yeni ürün/test/onay sonucu üretilmedi. |
