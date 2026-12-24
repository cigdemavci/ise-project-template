# PROJECT PLAN — ise-project-template

**Belge:** PP-001 / v0.1 · **Tarih:** 2026-12-24 · **Durum:** Öneri / proje sorumlusu onayı bekliyor  
**İnceleme baseline:** `d6db407e7a05d10513f938453187df9cc34e8a90` (review branch; merge/approval anlamına gelmez)  
**Yaşam döngüsü profili:** infra

## 1. Amaç ve kapsam

Reusable agent-assisted SDLC and assurance control plane.

Odak: Risk classification, locked tests, provenance, independent review, branch controls, non-vacuous CI.

Başarı ölçütü: No weakened tests, no self-approval; required checks and independent approval verified per downstream repository.

Mevcut kapsam korunur. Yeni araştırma sorusu, gerçek veri, üretim dağıtımı veya fon/ekip taahhüdü ayrı onay olmadan bu planın parçası değildir.

## 2. Planın kaynakları ve yönetişim

- [README.md](README.md)
- [PROCESS_TAILORING.md](PROCESS_TAILORING.md)
- [docs/process/PROCESS_IMPLEMENTATION.md](docs/process/PROCESS_IMPLEMENTATION.md)
- [.github/workflows/assurance-gates.yml](.github/workflows/assurance-gates.yml)
- [docs/specs/SPEC-001-assurance-gate-hardening.md](docs/specs/SPEC-001-assurance-gate-hardening.md)
- [docs/adoption-guide.md](docs/adoption-guide.md)
- [AGENTS.md](AGENTS.md)
- [GitHub açık işler ve canlı durum](https://github.com/cigdemavci/ise-project-template/issues?q=is%3Aissue+is%3Aopen)
- [Mevcut tailoring ve süreç kontrolü inceleme PR'ı](https://github.com/cigdemavci/ise-project-template/pull/32)
- Mevcut plan kaydı: [#25](https://github.com/cigdemavci/ise-project-template/issues/25) — Proje planı: ise-project-template (Aralık 2026 → )

Bu belge mevcut teknik/alt proje planlarının yerine geçmez; onları proje düzeyinde WBS, bağımlılık, risk ve kabul ile bağlar. Mevcut #25 hedefleri: 20 Aralık 2026 (Aşama 1), 10 Ocak 2027 (Aşama 2), 30 Haziran 2027 (Aşama 4), 31 Aralık 2027 (Aşama 5), 31 Aralık 2030 (Aşama 6). 20 Aralık hedefinin kapanışı doğrulanmadığından yeniden planlama gerekir.

## 3. WBS ve kilometre taşları

| Work package | Çıktı / iş | Hedef faz | Öncelik (öneri) | Issue bağlantıları | Kabul / exit gate |
|---|---|---|---|---|---|
| WP-01 | Governance ve bağımsız inceleme | Aşama 1–2 (mevcut #25) | P0 | [#25](https://github.com/cigdemavci/ise-project-template/issues/25), [#11](https://github.com/cigdemavci/ise-project-template/issues/11), [#15](https://github.com/cigdemavci/ise-project-template/issues/15), [#29](https://github.com/cigdemavci/ise-project-template/issues/29), [#27](https://github.com/cigdemavci/ise-project-template/issues/27) | Risk sınıflandırma, onay ve kilitli testler korunmuş; gerçek ruleset kontrolü. |
| WP-02 | Test/kanıt kontrolü | Aşama 2–4 | P1 | [#14](https://github.com/cigdemavci/ise-project-template/issues/14), [#17](https://github.com/cigdemavci/ise-project-template/issues/17), [#18](https://github.com/cigdemavci/ise-project-template/issues/18), [#19](https://github.com/cigdemavci/ise-project-template/issues/19), [#20](https://github.com/cigdemavci/ise-project-template/issues/20), [#16](https://github.com/cigdemavci/ise-project-template/issues/16) | Non-vacuous test, provenance, bağımlılık kontrolü ve ölçüm. |
| WP-03 | Operasyon ve uzun vade | Aşama 4–6 | P2 | [#21](https://github.com/cigdemavci/ise-project-template/issues/21), [#22](https://github.com/cigdemavci/ise-project-template/issues/22), [#23](https://github.com/cigdemavci/ise-project-template/issues/23), [#24](https://github.com/cigdemavci/ise-project-template/issues/24) | SBOM, review ölçümü ve kriptografi geçiş araştırması; değişiklikler ayrı onaylı. |

**Kritik yol:** WP-01 → WP-02 → WP-03. Bu sıra plan önerisidir; paralel iş/iş bağımlılıkları ilgili issue ve mevcut planla teyit edilir. CI/SCM, risk ve dokümantasyon her fazda yürür; blokaj kapatılmadan sonraki faz kabul edilmez.

## 4. İş izlenebilirliği ve sorumluluklar

24 Aralık 2026 GitHub arama anlık görüntüsü: 15 açık issue. Atama bilgisi canlı issue'dan alınmıştır; bu belge kişi ataması yapmaz. Mevcut açık işlerde atama görülen GitHub hesapları: @cigdemavci.

| WBS | Açık iş | Mevcut assignee | Durum |
|---|---|---|---|
| WP-01 | [#25](https://github.com/cigdemavci/ise-project-template/issues/25) Proje planı: ise-project-template (Aralık 2026 → ) | @cigdemavci | Açık |
| WP-01 | [#11](https://github.com/cigdemavci/ise-project-template/issues/11) [Assurance] Resolve independent review findings F-01–F-06 before SCM baseline rollout | Atanmamış | Açık |
| WP-01 | [#15](https://github.com/cigdemavci/ise-project-template/issues/15) RM-A03 / aksiyon 2.1: PR #10 düzeltmelerinin bağımsız yeniden incelemesi | @cigdemavci | Açık |
| WP-01 | [#29](https://github.com/cigdemavci/ise-project-template/issues/29) Lab-wide CI: require unit, integration and automated regression suites | Atanmamış | Açık |
| WP-01 | [#27](https://github.com/cigdemavci/ise-project-template/issues/27) ⚠️ Kümülatif AI Sürüklenmesi — Zorunlu Mimari İnceleme | Atanmamış | Açık |
| WP-02 | [#14](https://github.com/cigdemavci/ise-project-template/issues/14) RM-A08 — Bağımsız gizli kabul testlerinin insan yönetimi | @cigdemavci | Açık |
| WP-02 | [#17](https://github.com/cigdemavci/ise-project-template/issues/17) RM-A06: Kabul kriteri–test bağlantısı ve bağımsız yazar kaydı | Atanmamış | Açık |
| WP-02 | [#18](https://github.com/cigdemavci/ise-project-template/issues/18) RM-A09: Sözde test edilmiş metotlar ve pass^k değerlendirme pilotu | Atanmamış | Açık |
| WP-02 | [#19](https://github.com/cigdemavci/ise-project-template/issues/19) Aksiyon 4.6 / RM-A11 (kısmi): Ajan iş kaydına yalnız sona ekleme denetimi | Atanmamış | Açık |
| WP-02 | [#20](https://github.com/cigdemavci/ise-project-template/issues/20) RM-A15: Bağımlılık varlık denetimi (uydurma paket adları) | Atanmamış | Açık |
| WP-02 | [#16](https://github.com/cigdemavci/ise-project-template/issues/16) Aksiyon 4.1 / RM-A07: Ajan ve deney köken kaydı (yapay zekâ malzeme listesi şeması) | Atanmamış | Açık |
| WP-03 | [#21](https://github.com/cigdemavci/ise-project-template/issues/21) Aksiyon 5.3: Tek insan kipinin bir yıl sonra değerlendirilmesi | @cigdemavci | Açık |
| WP-03 | [#22](https://github.com/cigdemavci/ise-project-template/issues/22) Aksiyon 6.3: İnceleyici dikkati ölçümü (bilerek hata yerleştirilmiş PR'lar) | @cigdemavci | Açık |
| WP-03 | [#23](https://github.com/cigdemavci/ise-project-template/issues/23) Aksiyon 6.5: Yazılım ve yapay zekâ malzeme listesi, yapı köken belgesi | Atanmamış | Açık |
| WP-03 | [#24](https://github.com/cigdemavci/ise-project-template/issues/24) Aksiyon 6.6: Kriptografi envanteri ve imza geçiş planı (2030 öncesi) | @cigdemavci | Açık |

- Proje yürütücüsü: kapsam, kaynak, risk, milestone ve kabul kararlarını onaylar.
- İş sahibi: issue kriterini, tahmini eforu, branch/PR ve teslim kanıtını günceller; mevcut GitHub ataması esas alınır.
- Bağımsız reviewer: risk seviyesine uygun değerlendirme yapar; yazarın kendi onayı yeterli değildir.
- GitHub issue, PR ve commit referansları değişiklik/SPR/kanıt kaydıdır; issue kapanışı tamamlanma iddiası değildir, kabul kanıtı gerekir.

## 5. Kaynak, risk, varsayım ve bağımlılık

Kapasite, bütçe, kesin bitiş ve yeni personel ataması: mevcut onaylı kaynak varsa o geçerli; bu planla yeni taahhüt verilmez. İlk review'da efor/availability teyidi ve kaynak çakışmaları kontrol edilir.

| Risk/bağımlılık | Aksiyon | Owner (rol) |
|---|---|---|
| CI değişiklikleri onaysız veya eski kontrolü zayıflatır; HIGH-risk bağımsız review, additive ruleset ve negatif PR. | İlgili WBS çıkış kriterini kanıtla, açık SPR/issue kapanana kadar kabul verme. | Proje sorumlusu / bağımsız doğrulayıcı |
| Eksik veya eskimiş kaynak/kanıt | Yalnız yetkili kaynak, revision ve eksik kayıt; sonuç uydurma yok. | İş sahibi |
| CI/merge kontrolü ve insan onayı | Mevcut workflow başarısı ile native required check enforcement ayrı doğrulanır; risk kapısı geçilmeden merge yok. | Repo yöneticisi / reviewer |
| Kaynak ve takvim belirsizliği | İlk plan review'da tarihler, bağımlılık ve efor onaylanır; sapma RAID kaydına girer. | Proje yürütücüsü |

## 6. İzleme, kontrol ve kapanış

- Haftalık kontrol: issue durumları, milestone sapması, block/RAID, test ve bağımsız review sonucu. Kritik risk veya scope değişiminde yeniden planla.
- Ölçüm: planlanan/kabul edilen iş paketi sayısı, açık SPR, risk yaşlandırması, requirement→test→evidence bağları ve mevcut aşamaya uygun CI koşumları. Açık iş sayısından tamamlanma yüzdesi türetilmez.
- Çıkış: ilgili kabul kriterleri, exact SHA/rapor ve onay kaydı; eksik veya doğrulanmamış işler açık kalır. Araştırma teslimi, yayın veya dağıtım ayrı karardır.
- Sonraki review: WP-01 / Governance ve bağımsız inceleme; proje sahibi başlangıç ve kapasiteyi teyit eder.

**Onay:** bekliyor. Belge değişiklikleri PR ile; milestone/issue tarihleri ve atamaları canlı sistemde yetkili kişi tarafından güncellenir.

## Organizasyon ve rol dağılımı

[ORGANIZATION.md](ORGANIZATION.md) — proje organizasyon şeması, mevcut atamalar, ortak fonksiyonlar, RACI ve bağımsız onay sınırları. Görev ve rol onayı canlı kayıtlarda ayrı yürütülür.
