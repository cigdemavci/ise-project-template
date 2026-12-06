# Agent Destekli SDLC için Açıklanabilirlik Grafı

**Referans kesiti:** 6 Aralık 2026 · `main` `49dd9c6` · PR #4 `78966ab` · PR #5 `7c8de8e`

Bu graf, bir PR için **hangi gereksinimin hangi kuralı tetiklediğini, kuralın hangi bileşenle uygulandığını ve sonucu hangi kanıtın desteklediğini** gösterir. İnceleme kapsamı sekiz karar yoludur. PR #4 ve #5’e ait kanıtlar ilgili dal ve commit için geçerlidir. [Güncel doğrulama raporu](https://docs.google.com/document/d/1cQPFAVzJdOmysRw3SPmR9odHkCbIkONi8JcakOhlcOw/edit) · [Kılavuz v3.4](https://drive.google.com/file/d/1-tVBwdIpNAMaJzYRoSQqidUC8D6lRiN8/view)

## Karar grafı

Arşivdeki XAI Yöntem 01’in altı katmanı kullanılır. Her satır gereksinimden kanıta doğru okunur. Denetimde ters yönde ilerlenerek bir logun veya test sonucunun hangi iddiayı desteklediği kontrol edilir. Kesik ok, son kanıtın yerel, kısmi veya açık olduğunu gösterir. [XAI Yöntem 01](https://docs.google.com/document/d/1XA3sCpSE7XkyuHHxhopnStgfGhkhCf-NapXHTb8sJp8/edit)

```mermaid
flowchart LR
  subgraph R["1 Gereksinim"]
    direction TB
    R1["D1 Test bütünlüğü"]
    R2["D2 Ölçülebilir test gücü"]
    R3["D3 Bağımsız test tasarımı"]
    R4["D4 Bağımsız karşı inceleme"]
    R5["D5 MCP araç güveni"]
    R6["Yetkili birleştirme"]
    R7["Doğrulayıcı bağımsızlığı"]
    R8["Statik hata tespiti"]
  end
  subgraph F["2 Özellik"]
    direction TB
    F1["Kilitli testler"]
    F2["Diff mutation"]
    F3["Önce test"]
    F4["Farklı model ailesi"]
    F5["Onaylı MCP yapılandırması"]
    F6["Risk bazlı onay"]
    F7["Reusable workflow"]
    F8["SAST"]
  end
  subgraph Q["3 Tasarım kuralı"]
    direction TB
    Q1["Kilit ihlali CI'ı durdurur"]
    Q2["ADR-001 eşiği 0,80"]
    Q3["Test commit'i koddan önce gelir"]
    Q4["Eleştirmen ailesini karşılaştır"]
    Q5["Onaylı kayıt ve sabit hash"]
    Q6["HIGH için iki geçerli onay"]
    Q7["Çağırıcı ve doğrulayıcı v1 kullanır"]
    Q8["Sabit sürüm ve denetlenen kurallar"]
  end
  subgraph T["4 Mimari taktik"]
    direction TB
    T1["Diff denetimi ve dal koruması"]
    T2["Mutantları testlerle ölç"]
    T3["Topolojik sıra ve kırmızı-yeşil"]
    T4["Köken kaydı ve aile kontrolü"]
    T5["Yapılandırma parmak izi"]
    T6["Yetkileri ayır"]
    T7["Kontrol düzlemini ayır"]
    T8["Otomatik kaynak taraması"]
  end
  subgraph C["5 Bileşen"]
    direction TB
    C1["check_test_lock.py + ruleset"]
    C2["run_diff_mutation.py"]
    C3["check_commit_order.py + Git"]
    C4["verify_provenance_trailer.py"]
    C5["check_mcp_schema_lock.py"]
    C6["check_approvals.py + politika"]
    C7["caller + reusable workflow"]
    C8["Ruff + Semgrep işi"]
  end
  subgraph E["6 Doğrulama kanıtı"]
    direction TB
    E1["CANLI · PR 3 kırmızı"]
    E2["KISMİ · yerel testler, canlı src diff'i açık"]
    E3["YEREL · 37 kırmızı, sonra 97 yeşil"]
    E4["KISMİ · trailer kontrolü, API kanıtı açık"]
    E5["YEREL · 1 kayıt, canlı CI 0 sunucu"]
    E6["KISMİ · gerçek PR verisiyle 0/2 ret"]
    E7["AÇIK · ikinci depodan canlı çağrı"]
    E8["CANLI · PR 5 taraması, zorunluluk açık"]
  end
  R1 --> F1 --> Q1 --> T1 --> C1 --> E1
  R2 --> F2 --> Q2 --> T2 --> C2 -.-> E2
  R3 --> F3 --> Q3 --> T3 --> C3 -.-> E3
  R4 --> F4 --> Q4 --> T4 --> C4 -.-> E4
  R5 --> F5 --> Q5 --> T5 --> C5 -.-> E5
  R6 --> F6 --> Q6 --> T6 --> C6 -.-> E6
  R7 --> F7 --> Q7 --> T7 --> C7 -.-> E7
  R8 --> F8 --> Q8 --> T8 --> C8 --> E8
```

## Kanıtı okuma tablosu

| Yol | Kararın gerekçesi ve kanıt sınırı | Kaynak |
| --- | --- | --- |
| D1 | Kilitli test değişince PR #3 kırmızıya düştü. `main` ruleset’i deterministik kontrolü zorunlu tutuyor ve bir depo rolüne atlama yetkisi tanıyor. PR #5’te base sürümündeki yedi kilitli test yerelde izole koşuda geçti. | [Negatif koşu](https://github.com/cigdemavci/ise-project-template/actions/runs/47603557207) · [Ruleset](https://github.com/cigdemavci/ise-project-template/rules/28847935) |
| D2 | Eşik ADR-001’de gerekçelendirilir. PR #5, çalıştırılabilir değişiklikte muafiyet yoksa 0/0 sonucu başarısız kabul eder. PR #4’ün canlı koşusunda değişen `src/*.py` bulunmadı. Gerçek diff üzerinde canlı mutant ölçümü açık. | [ADR-001](https://github.com/cigdemavci/ise-project-template/blob/main/docs/adr/ADR-001-mutation-threshold.md) · [PR #5](https://github.com/cigdemavci/ise-project-template/pull/5) |
| D3 | PR #5’te spec → test → uygulama sırası ve uygulama öncesi 37 kırmızı, uygulama sonrası 97 yeşil sonuç yeniden görüldü. Bu sonuç, her PR’da CI’ın kırmızı-yeşil kanıtını otomatik ürettiği anlamına gelmez. | [PR #5 commit’leri](https://github.com/cigdemavci/ise-project-template/pull/5/commits) |
| D4 | Trailer kontrolü, beyan edilen model ailelerini inceleyebilir. Gerçek eleştirmen çağrısı ve o çağrıdan üretilen bağımsız artifact açık. GitHub imza durumu, eleştirmenin çalıştığını doğrulama kapsamına girmez. | [PR #4 CI](https://github.com/cigdemavci/ise-project-template/actions/runs/47604876337) |
| D5 | PR #4 betiği bir yerel MCP sunucu yapılandırmasının sabit hash’ini doğruladı. Araç listesi ve araç çağrısı MCP istemcisiyle ayrı deneyde çalıştı. Betiğin denetim kapsamı depo yapılandırmasıdır. Canlı CI kaydında sıfır sunucu kontrol edildi. | [PR #4 CI](https://github.com/cigdemavci/ise-project-template/actions/runs/47604876337) · [Doğrulama raporu](https://docs.google.com/document/d/1cQPFAVzJdOmysRw3SPmR9odHkCbIkONi8JcakOhlcOw/edit) |
| Onay | PR #5’in gerçek GitHub inceleme verisi yerel doğrulayıcıya girildiğinde HIGH için 0/2 onay ile ret geldi. İlk canlı koşuda base’de betik olmadığı için değerlendirme atlandı. Geçerli iki onayla başarılı koşu ve zorunlu ruleset kontrolü açık. | [Onay koşusu](https://github.com/cigdemavci/ise-project-template/actions/runs/47607136762) · [Politika](https://github.com/cigdemavci/ise-project-template/blob/7c8de8e/.github/approval-policy.json) |
| Reusable | Sürüm etiketi ve çağırıcı tanımlı. İkinci depodan gerçek PR çağrısı, beklenen ref’in checkout edilmesi ve sonuç logu birlikte görülmeli. | [Çağırıcı şablonu](https://github.com/cigdemavci/ise-project-template/blob/main/docs/ci/caller-assurance-gates.yml) |
| SAST | Ruff ve Semgrep, PR #5’te GitHub Actions üzerinde çalıştı. Ölçülen iddia taramanın çalışmasıdır. `main` ruleset’inde statik analiz için ayrı zorunlu kontrol açık. | [PR #5 CI](https://github.com/cigdemavci/ise-project-template/actions/runs/47607136691) · [Ruleset](https://github.com/cigdemavci/ise-project-template/rules/28847935) |

## Bir PR incelemesinde kullanımı

1. PR başındaki ve tabanındaki commit SHA’larını, risk sınıfını ve tetiklenen tasarım kurallarını yaz.
2. İlgili yolu gereksinimden bileşene kadar takip et. Değişen bir kural için Spec veya ADR bağlantısını ve seçimin ödünleşimini ekle.
3. CI job’unu, test çıktısını ya da insan onayını **aynı commit ve aynı iddia** ile bağla. Sonucu `geçti`, `reddetti`, `atlandı` veya `kanıt eksik` olarak kaydet.
4. Otomatik kontrol sonucunu ve insanın birleştirme kararını ayrı kaydet. Onay, ret veya istisna için yetkili rolü, gerekçeyi ve PR kaydını ilişkilendir.
5. Agent çalışması için gözlenebilir eylem izini tut. Görev referansı, araç olayı, gözlenen sonuç, karar özeti ve artifact kimliği denetim için yeterli örnektir. Gizli veriyi veya modelin özel düşünce zincirini kayda alma.

Bu kullanım, arşivdeki insan yetkisi ve izlenebilir müdahale yöntemini PR akışına, eylem izlenebilirliği ilkesini gözlenebilir araç olaylarına uyarlar. [XAI Yöntem 03](https://docs.google.com/document/d/1d7i3Xuoc6xQkWbaHWZG_lcVp_cd4b1Na1Z_Ydi12ubU/edit) · [XAI Yöntem 05](https://docs.google.com/document/d/1F65zmWeKARZjcCNt90G-bnqRRBZItg9S4yTYtd0aCpA/edit)

## Grafın kendisini denetleme

| Kontrol | Beklenen sonuç |
| --- | --- |
| D1 yolundan gereksinim bağlantısını kaldır | Bileşen için gerekçe eksikliği görünür. CI logu tek başına tam yolu tamamlamaz. |
| D5 yolundan tasarım kuralını kaldır | Yol NEP, yani açıklanamayan yol, olarak işaretlenir. |
| Reusable workflow için iki farklı sürüm öner | Karar kaydında sürüm güncelleme maliyeti, tekrarlanabilirlik ve seçim gerekçesi görünür. |
| CI süresi hedefiyle denetim kapsamı çatışsın | Kayıt iki kısıtı ve yetkili karar sahibini gösterir. |
| Gereksinim bağlantısı olmayan bir bileşen ekle | Bileşen yetim karar olarak görünür ve ECC payına girmez. |
| Bağımsız inceleyiciye aynı PR kaydını ver | İnceleyici kararı, sınırlarını ve kanıt kapsamını yeniden kurabilmeli. Bu deney koşulursa süre ve yanlış yorum sayısı kaydedilebilir. |

Bunlar önerilen kabul kontrolleridir. Bu belge üzerinden kontrollü bozma deneyi veya bağımsız denetçi çalışması yürütülmedi. [XAI Yöntem 07](https://docs.google.com/document/d/1otaGAD6rY_-a7iYPsh3LX_1mVkZR9mQfU1rPUNOQ-I4/edit)

**ECov** = kapsamda tam ve geçerli gereksinim–kanıt yolu sayısı / kapsamda tanımlı toplam yol sayısı × 100. Buradaki yol paydası sekizdir. Kanıt sözleşmesi her yol için önceden sabitlenmelidir. Örneğin SAST’ın çalışması ile birleştirmeyi bağlayıcı şekilde durdurması ayrı iddialardır. **ECC** = en az bir geçerli yola bağlı bileşen sayısı / denetlenen toplam bileşen sayısı × 100. Bileşen envanteri ve kabul ölçütleri bu kılavuzdan bağımsız olarak doğrulanmadığı için altyapının geneline ECov veya ECC puanı verilmedi. [XAI Yöntem 02](https://docs.google.com/document/d/14asLSCwf_Y5_5eIkZYgK53PySn5aJYPVZILKas1cutU/edit)

Graf, tanımlanan kararların izini ve eldeki kanıtı gösterir. Kurumsal izolasyon, üretim güvenliği, gerçek model deneyleri ve operasyonel geri alma güvencesi için ayrı doğrulama gerekir.
