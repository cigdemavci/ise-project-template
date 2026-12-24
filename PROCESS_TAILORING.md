# Process Tailoring — ise-project-template

**Durum:** Öneri / insan incelemesi bekliyor  
**Tarih:** 2026-12-24  
**İncelenen sürüm:** `34f3c3c1a63a905276391e9f2d6fc64540e8c2aa`  
**Profil:** infra

## Kapsam ve uyarlama

Reusable agent-assisted SDLC and assurance control plane.

Risk classification, locked tests, provenance, independent review, branch controls, non-vacuous CI.

Bu belgede süreç seçimi ile uygulandığının kanıtı ayrı tutulur. Bir sürecin seçilmesi, tamamlanmış olması veya onaylanmış uygunluk anlamına gelmez. Güvenlik, veri, yetki ve insan onayı kuralları kapsam dışı olarak gösterilemez; ilgili risk ortaya çıktığında tekrar değerlendirilir.

## Süreç seçimi

- **A:** Uygulanır — mevcut faz için seçildi.
- **C:** Koşullu — belirtilen tetikleyici oluştuğunda uygulanır.
- **D:** Sonraki faz — başlamadan önce etkinleştirilir.
- **N:** Kapsam dışı — bu fazda gerekçeli olarak seçilmedi.

This public repository documents only its own process categories and evidence. The internal tailoring register is maintained separately.

| Process category | Selection | Rationale / trigger |
|---|---|---|
| Project governance, scope, planning and review | A | Review scope and changes with an accountable human |
| Version control, pull requests and provenance | A | Track changes and review before acceptance |
| Risk, security and privacy | A | Review data handling and public release safety |
| Requirements and design | A | Document the intended behavior and design decisions |
| Testing and verification | A | Run applicable automated tests, including regression and integration tests |
| Deployment and release | C | When publishing a revision, verify the released artifact |
| Incident and defect handling | C | When a defect or failed release is observed |
| Agent and model assurance | C | Only if real agents or models are introduced; demonstrations are not evidence of real assurance |
| Research experiments and operational monitoring | C | When a downstream adopter uses these functions |

Observed repository sources (not proof of completed processes): [.github/workflows/assurance-gates.yml](.github/workflows/assurance-gates.yml), [docs/specs/SPEC-001-assurance-gate-hardening.md](docs/specs/SPEC-001-assurance-gate-hardening.md), [docs/adoption-guide.md](docs/adoption-guide.md), [AGENTS.md](AGENTS.md).

## Uygulama ve doğrulama kapıları

- Kapsam, gereksinim/belge sürümü, risk ve sorumluluk kaydı → insan incelemesi.
- Değişiklikler → issue, sürüm kontrolü, PR ve izlenebilir inceleme; açık risk/kusur kaydı kapatılmadan kabul verilmez.
- Kod değişiklikleri için unit, integration ve regression testleri PR'dan önce otomatik çalıştırılır; başarısız veya sıfır test sonucu kabul edilmez. Belgelerde bağlantı, içerik ve yapı doğrulaması yapılır. Test gereksizse yazılı gerekçe ve onay gerekir.
- No weakened tests, no self-approval; required checks and independent approval verified per downstream repository.
- Sürüm/dağıtım ancak ilgili kapsam, geçerli test kanıtı, risk ve insan onayıyla; production veya staging varlığı varsayılmaz.

### CI ve kanıt durumu (incelenen sürüm)

- [Setup Check (Kapılar Bağlayıcı mı?)](https://github.com/cigdemavci/ise-project-template/actions/runs/48234685884): completed / success
- [Assurance Gates (Agent-Assisted SDLC)](https://github.com/cigdemavci/ise-project-template/actions/runs/48234685897): completed / success

Başarılı workflow koşumu tüm test türlerinin çalıştığını, kapsam hedefini veya zorunlu merge kontrolünü tek başına kanıtlamaz. Eksik kanıtlar issue / SPR ile takip edilir.

## Onay ve yeniden değerlendirme

Proje sorumlusu: süreç seçimlerini, kanıtları ve kapsam dışı gerekçelerini inceleyecek. Laboratuvar sorumlusu: farkları ve riskleri kabul edecek. Onay kaydı: bekliyor. Faz geçişi, kapsam, risk, personel veya kaynak süreç revizyonunda bu belge güncellenir; önceki kararlar Git geçmişinde korunur.
