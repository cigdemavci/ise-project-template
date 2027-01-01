# Örüntü kullanım ve uygunluk analizi — ise-project-template

Tarih: 2027-01-01 · [Örüntü ağacı (arşiv)](https://github.com/cigdemavci/processes/blob/main/wiki/PATTERN_TREE.md) · [Mimari beş görünüm](ARCHITECTURE_VIEWS.md) · [Mimari–kod gap](ARCHITECTURE_CODE_GAP.md) · [Kalite modeli](QUALITY_MODEL.md) · [Kalite odaklı tasarım](QUALITY_DRIVEN_ARCHITECTURE.md)

**Mevcut fark kararı:** Kod önde — as-built eksik. **Kaynak revizyonu:** [`b8e5d685b02a`](https://github.com/cigdemavci/ise-project-template/tree/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c).

## 1. Kaynakta gözlenen örüntü/mekanizma işaretleri

Aşağıdaki eşleştirme örüntünün tam implementasyonu, onayı veya deployment doğrulaması değildir. Özellikle bir veri sınıfı veya validator tek başına tam sözleşme, yerel simülasyon gerçek dağıtık mimari ya da fonksiyonel modül gerçek ajan değildir.

| Arşiv örüntüsü / taktiği | Tip | Somut gözlem | Durum | İncelenen kaynak seti |
|---|---|---|---|---|
| [DT23 Modular Boundaries / Değişimi kapsülleme](https://docs.google.com/document/d/1hAjnrkXDN83bqnRV-EYSn1MT95XjR_e4tEUNcM3WIrQ/edit#heading=h.5dg4mhrrdb8d) | Tasarım taktiği | check_setup/classify_risk/check_approvals ayrı script | Kaynakta mekanizma işareti | [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/src/example_module.py), [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/check_setup.py), [`scripts/classify_risk.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/classify_risk.py), [`scripts/check_approvals.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/check_approvals.py) |
| [DT18 Policy Enforcement / Politikayı uygulatma](https://docs.google.com/document/d/1hAjnrkXDN83bqnRV-EYSn1MT95XjR_e4tEUNcM3WIrQ/edit#heading=h.jt3o8z2k5dvc) | Tasarım taktiği | evaluate_approvals | Kaynakta mekanizma işareti | [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/src/example_module.py), [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/check_setup.py), [`scripts/classify_risk.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/classify_risk.py), [`scripts/check_approvals.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/check_approvals.py) |

## 2. Önceki mimari belgelerindeki örüntü iddiaları

Kaynak: Önceki açık mimari belgesi tespit edilmedi.. Bunlar eski dokümanın bildirdiği durumdur, bu tur bağımsız test sonucu değildir.

Örüntü kimliği ve açık durum içeren satır bulunamadı; yeni kaynak işaretleriyle karıştırılmadı.

## 3. Uygulanabilir / güçlendirilebilir örüntüler

**Proje özelindeki gerekçe:** CI onayı, risk ve artifact manifest; agent workflow ancak agent rolü varsa.

| Arşiv örüntüsü / taktiği | Tip | Karar önerisi | Trade-off / sınırlama |
|---|---|---|---|
| [AP-15 Human-Governed Engineering Workflow](https://github.com/cigdemavci/agentic-pattern-library/blob/main/patterns/architecture/AP-15-human-governed-engineering-workflow/README.md) | Mimari | Aday — değerlendirmeye al | Ek bileşen ve koordinasyon maliyeti; önce mevcut süreç/modül sınırında doğrula. |
| [DP-23 Evidence-Based Acceptance](https://github.com/cigdemavci/agentic-pattern-library/blob/main/patterns/design/DP-23-evidence-based-acceptance/README.md) | Ajan tasarım | Aday — değerlendirmeye al | Ek karmaşıklık ve bakım gideri; kalite senaryosunda fayda gösterilmedikçe zorunlu kılma. |
| [DT29 Append-Only Provenance / Karar kökenini koruma](https://docs.google.com/document/d/1hAjnrkXDN83bqnRV-EYSn1MT95XjR_e4tEUNcM3WIrQ/edit#heading=h.vh5d6b3detbt) | Tasarım taktiği | Aday — değerlendirmeye al | Kayıt hacmi ve veri gizliliği; yalnız gerekli kimlik/revizyon. |

**Gap:** check_setup, classify_changes ve evaluate_approvals altyapısı var; aday ScaffoldGenerator tek süreçte CI approval/risk ayrımını yansıtmıyor.

**Aksiyon:** Script/CI ve approval sözleşmelerini gerçek workflow grafiğine yerleştir; template bootstrap e2e.

### Kalite senaryosu ile doğrulama

| Hedef kalite | Önceki kalite modelindeki doğrulama senaryosu |
|---|---|
| compatibility | Instantiate a fresh fixture; expected control files resolve without external secret exposure. |
| security | Inject test deletion, candidate-controlled verification and missing approval; each blocks as configured. |
| reliability | Simulate local bypass and stale evidence; binding decision remains blocked or unknown. |

Örüntü seçimi ancak kalite senaryosu için ölçülebilir fayda ve gözden geçirilmiş ADR ile kabul edilir. Katalogdaki L0, aday veya tasarım statüsü değiştirilmez. Aşırı tasarımdan kaçın: yerel prototip için agent, microservice, dağıtık koordinasyon ve ayrı DB ancak gerçek gereksinim doğurursa seçilir.

## 4. Klasik tasarım örüntüleri — önceki kalite odaklı tasarımdan adaylar

Aşağıdaki mekanizma–klasik örüntü eşlemesi ayrı bir öneri katmanıdır. Birleşik arşiv ağacında doğrudan ID bulunmayan GoF/mimari terimleri arşiv örüntüsü sayılmaz; kodda kullanıldığı iddia edilmez.

| Mekanizma | Aday örüntü (önceki tasarım) |
|---|---|
| versioned bootstrap and configuration templates | Template Method |
| separate candidate/verification contexts plus approval policy | Protection Proxy / Policy Enforcement Point |
| revision-bound evidence artifact and immutable gate | Guarded Command |

## 5. Kabul ve kanıt

- Kaynak sınıf/fonksiyon, arayüz, dependency ve runtime davranışı ile pattern katılımcılarını eşleştir.
- Gözlenen yerel mekanizmayı tam örüntü kabul etme; eski belge statüsünü de ayrı tut.
- Hedef mimari seçimi, test, hata/unknown senaryosu, kalite ölçümü ve ADR ile doğrula. Bu tur test veya deploy çalıştırılmadı, AML yükseltilmedi.
- Kısıtlı/patent adaylarında yalnız daha önce kataloglanan ID ve genel yaklaşım kullanılmıştır; yayımlanmamış tasarım ayrıntısı aktarılmamıştır.
