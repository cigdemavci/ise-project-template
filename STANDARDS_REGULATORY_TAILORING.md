# Standards & Regulatory Tailoring — ise-project-template

**Baseline:** v0.1 · 2026-12-24 · **Durum:** önerilen araştırma tailoring'i, PI/PA incelemesi bekliyor.

**Kapsam:** Agent-assisted SDLC template; CI, reusable workflows ve project bootstrap çalıştırma altyapısı.

## 1. Uygulanabilirlik kararı

Template inheriting project domain obligations, certification veya otomatik human approval sağlamaz.

Bu belge sertifikasyon/uygunluk beyanı, hukuki görüş veya test sonucu değildir. Standartlar sözleşme veya mevzuatla zorunlu kılınmadıkça mühendislik referansıdır. Yasal yükümlülükler tailoring kararıyla kaldırılamaz; yürürlük, ülke, veri, intended purpose ve rol bazında yetkili inceleme gerekir.

- **A:** seçilen araştırma/tasarım hedefi; kanıt doğrulanmadı.
- **T:** seçili süreç/kontrol ile sınırlı; tam standart uygunluğu aranmaz.
- **K:** kapsam tetiklenince değerlendirme/uygulama; bu iterasyonda açık.
- **N:** mevcut kapsamda uygulanmaz, kapsam değişirse yeniden değerlendir.

## 2. Tailored standards applicability matrix

| ID | Referans | Karar | Projeye özgü uygulama / gerekçe | Beklenen doğrulama kanıtı |
|---|---|---|---|---|
| ST-ISEPROJECTTE-01 | [NIST SP 800-218 SSDF v1.1](https://csrc.nist.gov/Pubs/sp/800/218/Final) | A — hedef | Binding CI gate, dependency/policy changes ve security review. | CI workflow tests, dependency scan |
| ST-ISEPROJECTTE-02 | [ISO/IEC/IEEE 15026-2:2022](https://www.iso.org/standard/80625.html) | A — hedef | Risk classification, human approvals ve GSN evidence template. | Gate logs, seeded negative tests, reviewer evidence |
| ST-ISEPROJECTTE-03 | [ISO/IEC 33004:2015](https://www.iso.org/standard/54178.html) | T — seçili | Süreç outcome ve evidence artefact template ilişkisi. | Template-to-process mapping |
| ST-ISEPROJECTTE-04 | [ISO/IEC 23894:2023](https://www.iso.org/standard/77304.html) | T — seçili | Agent agent-generated changes ve risk-based routing. | Risk classification/approval bypass tests |
| ST-ISEPROJECTTE-05 | [ISO/IEC/IEEE 12207:2026](https://www.iso.org/standard/90219.html) | T — seçili | Prototip için gereksinim, tasarım, geliştirme, sürüm, V&V ve hata yönetimi; satın alma/üretim işletme/bertaraf henüz kapsam dışı. | Versioned baseline, PR, test/issue kayıtları |
| ST-ISEPROJECTTE-06 | [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html) | A — hedef | İşlev ve kalite kısıtları için benzersiz gereksinim ve acceptance criterion. | Requirement→design→test eşlemesi |
| ST-ISEPROJECTTE-07 | [ISO/IEC/IEEE 42010:2022](https://www.iso.org/standard/74393.html) | T — seçili | Context, interface, concern, deployment ve trade-off'ları mimari kapsamına uygula. | Mimari/ADR ve interface review |
| ST-ISEPROJECTTE-08 | [ISO/IEC 25010:2023](https://www.iso.org/standard/25010) | T — seçili | İşlevsel uygunluk, güvenilirlik, güvenlik, performans ve bakım yapılabilirlik kriterlerini projeye göre seç. | Quality model, ölçüm yöntemi ve regression |

## 3. Regulatory applicability register

| ID | Düzenleme | Durum ve tetikleyici | Gerekli değerlendirme / kanıt |
|---|---|---|---|
| REG-ISEPROJECTTE-01 | [TR 6698 KVKK](https://www.kvkk.gov.tr/Icerik/6649/Personal-Data-Protection-Law) | K — Türkiye'de kişisel veri işlenirse (depo/CI logları ve kullanıcı verileri dahil). | Veri envanteri, amaç/hukuki sebep, minimizasyon, erişim, imha ve aktarım değerlendirmesi. |
| REG-ISEPROJECTTE-02 | [AB GDPR (2016/679)](https://eur-lex.europa.eu/eli/reg/2016/679) | K — AB kapsam koşulları sağlanıp kişisel veri işlenirse; araştırma tek başına muafiyet değildir. | Art. 3 kapsam, controller/processor, hukuki dayanak, gerekiyorsa DPIA ve transfer kararı. |
| REG-ISEPROJECTTE-03 | [AB AI Act (2024/1689)](https://eur-lex.europa.eu/eli/reg/2024/1689) | K — AB AI Act coğrafi/işlevsel kapsamı; yalnız bilimsel AR-GE için özel geliştirme/kullanım ve piyasaya sunum öncesi AR-GE istisnaları ayrı incelenir; gerçek dünya testinde otomatik istisna varsayılmaz. | Intended purpose, Art. 2 kapsamı, Art. 5/6 ve Annex III risk/yasak kontrolü; risk, data, oversight, kayıt ve teknik dosya planı. |
| REG-ISEPROJECTTE-04 | [AB Cyber Resilience Act (2024/2847)](https://eur-lex.europa.eu/eli/reg/2024/2847) | K — AB pazarına ticari faaliyet kapsamında dijital unsurlu ürün sunulursa. | Ürün/operatör sınıflandırması, secure-by-design, vulnerability handling, SBOM, teknik dosya ve geçiş hükümleri. |

Bilimsel AR-GE niteliğini ve gerçek pilot öncesi kullanım sınıflandırmasını belgeleyin; AI Act kapsam dışılığı diğer hukuk yükümlülüklerini kaldırmaz. Sektör, ülke, sözleşme ve dağıtım değiştiğinde lisans/IP, veri kullanım sözleşmesi, etik kurul, bilgi güvenliği ve gerektiğinde ürün/kurum mevzuatı ayrıca taranır.

## 4. Traceability ve doğrulama

**Mevcut depo referansları (başlangıç noktaları, doğrulanmış uygunluk kanıtı değildir):**

- [README.md](README.md)
- [docs/policy/ecss-tailoring.md](docs/policy/ecss-tailoring.md)
- [docs/architecture/agent-sdlc-framework.md](docs/architecture/agent-sdlc-framework.md)
- [docs/specs/SPEC-001-assurance-gate-hardening.md](docs/specs/SPEC-001-assurance-gate-hardening.md)
- [docs/templates/spec-template.md](docs/templates/spec-template.md)

**İncelenecek mevcut test adayları (çalıştırılmadı):**

- [scripts/verify_provenance_trailer.py](scripts/verify_provenance_trailer.py)
- [tests/contract/test_contract_example.py](tests/contract/test_contract_example.py)
- [tests/negative/test_negative_example.py](tests/negative/test_negative_example.py)
- [tests/unit/test_assurance_scripts.py](tests/unit/test_assurance_scripts.py)

Her ST/REG ID için takip: **ID → requirement/quality constraint → ADR/ICD veya process → test/review ID → immutable evidence/CI run → karar**. Mevcut requirement/test ID'si henüz eşlenmemişse OPEN olarak kalır; uydurma eşleme yapılmaz. Matris satırları backlog kabul kriterlerine dönüştürülebilir; değişiklik kontrolüyle güncellenir.

## 5. Review ve gate

| Kapı | Sorumlu rol | Çıkış koşulu |
|---|---|---|
| G0 — applicability | PI / Project Lead; gerektiğinde hukuk/etik | Scope, jurisdiction, data class, intended purpose, A/T/K/N gerekçeleri onaylı |
| G1 — design | Architecture/Engineering Lead + PA | ST/REG→requirements/quality constraints ve ADR/ICD; risk kontrolleri ve test yöntemi |
| G2 — verification | V&V / bağımsız reviewer | Test/inceleme kanıtı, negatif/regression senaryoları; eksik/başarısız kanıt için nonconformance, owner ve düzeltme |
| G3 — release/pilot | PI + PA + yetkili kurum/domain/hukuk gerektiğinde | Koşullu REG tetikleyicileri tekrar incelendi; geçerli sürüm ve gerçek veri/dağıtım izinleri doğrulandı |

Repo CI kullanılıyorsa değişiklikler PR ve zorunlu test/approval gate'leriyle alınır. Regulatory değerlendirme tamamlanmadan ilgili gerçek kişisel/hassas veri, saha/klinik/operasyonel pilot veya piyasaya sunum yapılmaz. Satır kapatılmadan resmi standardın geçerli edisyonu, uygulanacak maddesi ve kanıtı tam metin üzerinden doğrulanır. Resmi açık katalog/rehber/kanunlar kaynak alınmıştır; lisanslı standartların tam madde metinleri incelenmemiştir.

**Change trigger:** yeni mimari/ICD, AI model veya veri seti, cloud/dağıtık dağıtım, yeni ülke, kullanıcı grubu, amaç, dış tedarikçi, regülasyon/edisyon değişimi veya pilot. Tailoring kararı configuration management kapsamında sürümlenir.
