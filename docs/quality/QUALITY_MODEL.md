# ISE Project Template — Kalite modeli

- **Belge sürümü:** 1.0
- **Durum:** Taslak; proje bağlamında kabul ve doğrulama gerekir.
- **Tarih:** 2026-12-24
- **İncelenen temel:** `cigdemavci/ise-project-template`, `main`, commit `34f3c3c1a63a905276391e9f2d6fc64540e8c2aa`.
- **Güncel ölçüm durumu:** `NOT_EVALUATED`. Bu değişiklik belge/model çalışmasıdır; test veya benchmark koşusu üretmez.

## Kapsam ve olgunluk

Kalite nesnesi yeniden kullanılabilir güvence şablonu, doğrulama script'leri, bootstrap/adoption yolları ve bunların belgelenmiş davranışıdır. Tüketici deponun ruleset, yetki, secret ve CI ayarları ayrıca doğrulanır.

Çalıştırılabilir şablon ve gözlenen birim testleri vardır. Bu belge şablonun güncel testlerini çalıştırmış veya her tüketicide merge engelini doğrulamış değildir. SPEC-001 metni önerildi statüsünü taşır; ADR-001 ise kaynakta Kabul Edildi olarak kayıtlıdır.

Bu model [ISO/IEC 25010:2023 ürün kalite modeli](https://www.iso.org/standard/78176.html) boyutlarından esinlenen bir uyarlamadır. [ISO/IEC 25023:2016 ölçüm bağlamı](https://www.iso.org/standard/35747.html) doğrultusunda ölçüm yükü, birim, kapsam ve bağlamsal hedef birlikte kaydedilir. Bu atıflar standart uygunluğu veya sertifikasyon beyanı değildir. Araştırma/doküman kalitesi ve yazılım ürün kalitesi kendi kapsamlarında değerlendirilir; süreç capability/SPICE seviyesi bu tablolardan hesaplanmaz.

## Kaynak temeli ve eşik yetkisi

K1–K10 kaynak kabul kriterleridir. ADR-001 eşiği yeni öneri değildir ve gevşetilmemiştir. Açık PR #8'deki performans ölçüm planı ayrı taslaktır; bu model onu uygulanmış ölçüm sistemi veya onaylanmış yeni eşik yapmaz.

| Kaynak | Sabit revizyonlu belge/kod | Kullanım |
|---|---|---|
| S1 | [README.md](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/README.md) | Kurulumun iki zorunlu adımı ve şablon kapsamı |
| S2 | [AGENTS.md](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/AGENTS.md) | Mevcut değişim/test/politika sınırları |
| S3 | [docs/specs/SPEC-001-assurance-gate-hardening.md](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/docs/specs/SPEC-001-assurance-gate-hardening.md) | K1–K10 kabul kriterleri ve belirtilen sınırlar |
| S4 | [docs/adr/ADR-001-mutation-threshold.md](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/docs/adr/ADR-001-mutation-threshold.md) | Kabul edilmiş 0.80 diff mutation eşiği |
| S5 | [docs/adoption-guide.md](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/docs/adoption-guide.md) | Standalone/reusable benimseme |
| S6 | [tests/unit/test_gate_hardening.py](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/tests/unit/test_gate_hardening.py) | K1–K10 davranış ve negatif testleri |
| S7 | [tests/unit/test_bootstrap_and_adoption.py](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/tests/unit/test_bootstrap_and_adoption.py) | Bootstrap ve adoption testleri |
| S8 | [tests/unit/test_stochastic_eval_and_setup_check.py](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/tests/unit/test_stochastic_eval_and_setup_check.py) | Stokastik eval ve setup testleri |
| S9 | [.github/approval-policy.json](https://github.com/cigdemavci/ise-project-template/blob/34f3c3c1a63a905276391e9f2d6fc64540e8c2aa/.github/approval-policy.json) | Mevcut risk/onay politikası |

`existing` kaynağın mevcut koşulunu ifade eder; kaynağın taslak/onay durumunu değiştirmez. `proposed` bu modelde önerilen ölçülebilir koşuldur. `calibration-required` sayı atanmadan önce görev, ortam, varyans ve karar maliyetinin belirlenmesini gerektirir. Mevcut kaynak eşiği bu belgeyle gevşetilmez. Sıfır ihlal/%100 gibi hedefler yalnız tabloda tanımlanan sonlu yükte yorumlanır.

## QA — Kalite özellikleri

Kritiklik, özelliğin bu ürün/araştırma bağlamındaki önemidir; iş önceliği veya süreç yetenek puanı değildir.

| QA kimliği | Özellik | İlgili kalite boyutu | Kritiklik | Gerekçe |
|---|---|---|---|---|
| QA-ISE-01 | Kapıların davranış doğruluğu | İşlevsel uygunluk | Kritik | Yanlış kabul veya yanlış ret şablonun güvence amacını bozar. |
| QA-ISE-02 | Denetim bütünlüğü ve hassas veri koruması | Güvenlik | Kritik | Test/denetim zayıflatma ve ara commit'teki secret gözden kaçmamalıdır. |
| QA-ISE-03 | Tekrar üretilebilir kanıt | Güvenilirlik | Yüksek | Güncel olmayan bytecode, araç veya revizyon ölçümü yanıltmamalıdır. |
| QA-ISE-04 | Test etkinliği | Güvenilirlik | Yüksek | Yeşil testlerin değişen davranışı gerçekten yakalaması gerekir. |
| QA-ISE-05 | Benimsenebilirlik ve birlikte çalışma | Uyumluluk; esneklik | Yüksek | Standalone ve reusable kurulum farkları açık ve sınanabilir olmalıdır. |
| QA-ISE-06 | Bakım ve köken izlenebilirliği | Bakım yapılabilirlik | Yüksek | K1–K10 davranışı kaynağa ve değişim gerekçesine bağlanmalıdır. |
| QA-ISE-07 | Kurulumun anlaşılabilirliği | Etkileşim yeteneği | Yüksek | Kullanıcı CI çalışmasıyla merge engeli uygulanmasını karıştırmamalıdır. |
| QA-ISE-08 | Maliyet ve stokastik kalite görünürlüğü | Performans verimliliği | Orta | Geçiş süresi ve pass metrikleri aynı görev yüküyle anlamlıdır. |

## QC — Kalite kısıtları ve ölçüm sözleşmesi

| QC kimliği | QA bağı | Kaynak gereksinim/ölçüt/iş | Metrik, birim ve yük | Hedef ve köken |
|---|---|---|---|---|
| QC-ISE-01 | QA-ISE-01 | S3 K1/K2/K9 | Kilitli test altyapısı değişimi, adayın kendi doğrulayıcısını getirmesi veya boş test commit'i olumsuz örneklerinde yanlış geçiş; birim: vaka. | 0 yanlış geçiş; existing kaynak davranışı. K1'in src içi monkeypatch sınırı saklanır. |
| QC-ISE-02 | QA-ISE-02 | S3 K4/K5/K7 | Ara commit'e eklenip silinen secret, hook'ta okunamayan girdi veya korunmuş statik analiz kuralının eksik yakalanması; birim: kaçırılan vaka. | 0 beklenen ihlal kaçışı; existing kaynak davranışı. Gerçek secret kullanılmaz. |
| QC-ISE-03 | QA-ISE-03 | S3 K2/K3/K8 | Yanlış base SHA, stale bytecode veya çelişkili provenance nedeniyle geçersiz kanıt kabulü; birim: vaka. | 0 yanlış kabul; existing. İsteğe bağlı provenance/imza anahtarları açılmış varsayılmaz. |
| QC-ISE-04 | QA-ISE-04 | S4 ADR-001; S3 K3 | Orta/yüksek riskli PR'ın değişen `src/**/*.py` satırları için öldürülen/değerlendirilen mutant oranı; birim: [0,1]. | ≥ 0.80; existing — kaynakta Kabul Edildi. Çalıştırılabilir değişimde kanıtsız 0/0 geçmez; mevcut gerekçeli muafiyet yolu korunur. |
| QC-ISE-05 | QA-ISE-05 | S5 adoption; S1 bootstrap | İzole örnek tüketicide standalone/reusable kurulum çıktısı ve beklenen kontrol yolu uyuşmazlığı; birim: başarısız kurulum senaryosu. | 0 açıklamasız uyuşmazlık; proposed ölçüm, mevcut adoption davranışına dayanır. |
| QC-ISE-06 | QA-ISE-06 | S3 K1–K10; S2 | Değişen denetim davranışının kriter, script/test, kaynak revizyonu ve değişim gerekçesiyle bağ eksikliği; birim: eksik iz. | 0 eksik iz; proposed. Bu belge korunan script/politikayı değiştirme yetkisi vermez. |
| QC-ISE-07 | QA-ISE-07 | S1 iki kurulum adımı; S5 | Kurulum beyanında CODEOWNERS, branch protection/ruleset ve gerekli check etkinliğinin doğrulanmadan etkin denmesi; birim: yanıltıcı beyan. | 0 doğrulanmamış enforcement beyanı; proposed. `NOT_EVALUATED` tüketiciye özgü ayarlar için de kullanılabilir. |
| QC-ISE-08 | QA-ISE-08 | S8 stochastic eval; S3 kapsam dışı ayrımı | Sabit görev/model/prompt/seed ve k altında pass@1/pass@k/pass^k, toplam süre ve maliyet; birimler oran, saniye ve para/token ayrı. | Mevcut baseline non-regression davranışı korunur; p95 CI süresi/maliyet tavanı calibration-required. |
| QC-ISE-09 | QA-ISE-01 | S3 K6; S9 mevcut politika | Yazarın, eski head onayının veya geri çekilmiş onayın geçerli sayılması; risk grup/sayı koşulunun eksik uygulanması; birim: yanlış kabul/vaka. | 0 yanlış kabul; existing — mevcut politika aynen, yeni onay eşiği yok. |
| QC-ISE-10 | QA-ISE-06 | S3 K10 | Zamanlanmış denetimin kaynak tanımıyla gerçek çalıştırma kanıtının karıştırılması; birim: desteksiz etkinlik beyanı. | 0 desteksiz koşu beyanı; proposed. Workflow varlığı execution sonucu değildir. |

## Doğrulama ve kanıt durumu

`OBS` bir yöntem, test veya komutun kaynakta gözlendiğini belirtir; başarılı koşu anlamına gelmez. `PLANNED` henüz gerçekleşmemiş doğrulama işinin kararlı kimliğidir; var olan bir test dosyası gibi gösterilmez. Bir QC'de ikisi birlikteyse mevcut kanıt kapsamı ve kalan boşluk ayrı kaydedilir.

| QC | Doğrulama kaydı | Yöntem ve mevcut sınır | Sorumlu rol | Bu temelde sonuç |
|---|---|---|---|---|
| QC-ISE-01 | OBS-ISE-01 | S6 `TestK1TestInfrastructureLock`, `TestK2TrustedVerifierWorkflow`, `TestK9SubstantiveTestCommit`; mevcut testler yeniden koşulmadan başarılı sayılmaz. | Doğrulama sorumlusu | NOT_EVALUATED |
| QC-ISE-02 | OBS-ISE-02 | S6 `TestK4SecretHistory`, `TestK5ClaudeBashHook`, `TestK7StaticAnalysis`; sentetik fikstürler ve sabitlenmiş araç yapılandırması. | Bakım sorumlusu | NOT_EVALUATED |
| QC-ISE-03 | OBS-ISE-03 | S6 `TestK2TrustedVerifierWorkflow`, `TestK3MutationEvidence`, `TestK8Provenance`; ölçümde base/head ve etkin anahtarlar kaydedilir. | Doğrulama sorumlusu | NOT_EVALUATED |
| QC-ISE-04 | OBS-ISE-04 | S6 `TestK3MutationEvidence`; diff mutation aracı ve ADR kaynağıyla gerçek PR kapsamı. Salt doküman değişimi executable mutation yükü oluşturmaz. | Bakım sorumlusu | NOT_EVALUATED |
| QC-ISE-05 | OBS-ISE-05 | S7 bootstrap/adoption testleri; tüketici CI/ruleset durumunu ayrıca proje bazında gözleme. | Şablon bakım sorumlusu | NOT_EVALUATED |
| QC-ISE-06 | PLANNED-ISE-06 | Kriter→uygulama→negatif örnek→kanıt tablosu; mevcut CODEOWNERS ve risk politikasına göre inceleme. | Şablon bakım sorumlusu | NOT_EVALUATED |
| QC-ISE-07 | OBS-ISE-07 | S7/S8 setup denetimleri + tüketici depo ayarlarının gözlemi; kaynak dosyasının varlığı tek başına zorlamayı kanıtlamaz. | Proje bakım sorumlusu | NOT_EVALUATED |
| QC-ISE-08 | OBS-ISE-08 | S8 eval hesaplama ve regresyon testleri; gerçek model koşusu yapılmadığında yalnız harness davranışı değerlendirilir. | Deney sorumlusu | NOT_EVALUATED |
| QC-ISE-09 | OBS-ISE-09 | S6 `TestK6ApprovalGate`; base politika ve güncel head ile test. Depo branch protection durumu ayrıca doğrulanır. | Bakım sorumlusu | NOT_EVALUATED |
| QC-ISE-10 | OBS-ISE-10 | S6 `TestK10ScheduledAudits` yapı kontrolü; operasyon için ayrıca zaman damgalı run kaydı gerekir. | Şablon bakım sorumlusu | NOT_EVALUATED |

## Kalibrasyon ve sorumluluk

Şablonun süre/maliyet hedefi tüketici iş yükünden ayrı ölçülür: docs-only, küçük Python değişimi ve mutation gerektiren değişim sınıfları sabit koşucuda karşılaştırılır. Şablon bakım/deney sorumlusu ilk p50/p95, yanlış alarm ve insan inceleme süresini kaydeder; bütçe parametresi gerekçeli revizyonla belirlenir. Bu çalışma 0.80 mutation eşiğini değiştirmez.

Tablolardaki roller sorumluluk önerisidir; kişi ataması veya yeni onay yetkisi oluşturmaz. Araştırma/ürün sorumlusu kapsam ve kabul kararını mevcut yetki düzeniyle yönetir; ilgili bakım sorumlusu değişiklik/etki kaydını, doğrulama sorumlusu ölçüm yöntemini ve kanıt yeterliliğini takip eder. Bağımsız değerlendirme gereken kaynak koşulları korunur. Sayısal eşik henüz yoksa ilgili sonuç `NOT_EVALUATED` ya da gerekçeli açık boşluk olarak kalır.

## Ödünleşimler

- Sıkı fail-closed davranış yanlış alarmları artırabilir; yanlış alarm düşürme kararı kanıt eksikliğini başarıya çevirmemelidir.
- Merkezi reusable kontrol düzlemi güncelleme kolaylığı sağlar; sabit revizyon, tüketici ayarları ve geçiş farkı açık tutulur.
- Daha çok mutation veya stokastik tekrar CI maliyetini artırır; kaynak risk/kapsam koşulları korunarak bağlamsal ölçüm yapılır.

## İzlenebilirlik, kabul ve temel güncelleme

Her uygulama/değişiklik kaydı şu zinciri taşır: **kaynak gereksinim veya taslak backlog ID → QA → QC → ilgili ADR/arayüz kararı → uygulama/değişiklik commit'i → test/ölçüm ve kanıt artefaktı → kararın bağlandığı revizyon**. ADR/arayüz kaydı uygulanmıyorsa gerekçesi belirtilir. Kaynakta ID yoksa sabit revizyonlu bölüm kullanılır; mevcut olmayan gereksinim uydurulmaz.

| Kanıt kaydında zorunlu bilgi | İçerik |
|---|---|
| Kapsam | QC, kaynak ID/bölüm, model sürümü, repo/commit, bileşen ve kullanım profili |
| Ölçüm | Metrik/birim, yük/örnek kümesi, N, seed, konfigürasyon, ortam/araç sürümü; gerekiyorsa dağılım/güven aralığı |
| Sonuç | Ham kanıt yolu/URI ve bütünlük özeti, gözlenen değer, threshold sürümü, `NOT_EVALUATED` / `MEASURED_PASS` / `MEASURED_FAIL`; uygulanmıyorsa gerekçe |
| Karar | Mevcut yetkili rolün kararı, kapsadığı kesin revizyon ve açık sınırlamalar; bu taslakta karar sahibi/onayı doldurulmamıştır |

Modelin belgelenmesi ile QC'nin karşılanması ayrı kayıtlardır. Bir uygulama kabulü, gerekli QC'lerin bağlamı ve aynı revizyonlu kanıtı değerlendirildiğinde mevcut proje sürecine göre verilir. Eksik kanıt veya kalibrasyon gerektiren hedef olumlu sonuç olarak işaretlenmez. Düşük riskli belge değişikliğinde anlamlı içerik, bağlantı ve ID kontrolü yeterli olabilir; çalıştırılabilir davranışın kabulünde ilgili birim/entegrasyon/regresyon veya deney kanıtı gerekir. Bu belge tek başına CI/operasyonel zorlama kurmaz.

Gereksinim, arayüz, bağımlılık, dataset/model/prompt, ölçüm aracı, görev yükü, donanım veya hedef değiştiğinde etkilenen QA/QC ve kanıtlar gözden geçirilir. Kaynak SHA değişince eski koşu otomatik güncel sayılmaz. Eşik değişikliği gerekçe, önceki/yeni değer, etki ve mevcut yetkiyle alınan karar revizyonuna bağlanır. QA/QC kimlikleri yeniden kullanılmaz; kaldırılan kayıt yerine geçen kimlikle tarihçede tutulur.

Bakım göstergeleri: QA→QC bağında boşluk sayısı, planlanmış/gözlenmiş/ölçülmüş QC sayısı, eski revizyona bağlı kanıt sayısı, kalibrasyon bekleyen parametreler ve kapanan doğrulama boşlukları. Başlangıç ölçümü olmadan tasarruf, üstünlük veya geçiş oranı raporlanmaz.
