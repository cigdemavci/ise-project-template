# Mimari olgunluk değerlendirmesi — v3.0 — ise-project-template

Tarih: 2027-01-01 · **İnceleme durumu: kanıta dayalı ön değerlendirme, bağımsız gate onayı değildir.**

- **Mevcut uygulama kapsamı:** AML2 aday (mevcut kapsam).
- **Hedef tasarım:** AML2-DESIGN aday; AML3 için kısmi nitel alternatif analizi mevcut, uzman review ve feasibility kanıtı eksik.
- **Formel geçilmiş en yüksek AML:** UNKNOWN (kapılar ardışık ve imzalı kanıtla geçilir; bilinmeyen otomatik AML0 değildir).
- **Tercih edilen tasarım:** B — Repository-local CI template (aday, ADR değil). 
- **Öncelik:** P2 — bağımsız analiz/kanıt. **Sonraki kapı:** AML2 kapsam/onay kapısını doğrula → AML3 senaryo bazlı bağımsız değerlendirme.
- **Kanıt revizyonu:** [38313dc75c124f0ddd68affca5292371903e6ee1](https://github.com/cigdemavci/ise-project-template/tree/38313dc75c124f0ddd68affca5292371903e6ee1); önceki sınıflandırma A / L1 candidate. Örnek kaynak inceleme revizyonu: [b8e5d685b02ab69ee57d79b9909c3ca052c68c2c](https://github.com/cigdemavci/ise-project-template/tree/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c).
- [AML çerçevesi](https://github.com/cigdemavci/lab-project-maturity-assessment/blob/main/01A_ARCHITECTURE_MATURITY_LITERATURE.md) · [Portföy kaydı](https://github.com/cigdemavci/lab-project-maturity-assessment/blob/main/11_ARCHITECTURE_MATURITY_ASSESSMENT_REGISTER.md) · [Görünümler](ARCHITECTURE_VIEWS.md) · [Kod farkı](ARCHITECTURE_CODE_GAP.md) · [Örüntüler](PATTERN_USAGE_AND_OPPORTUNITIES.md) · [Kalite modeli](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/QUALITY_MODEL.md) · [Gereksinimler](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/REQUIREMENTS.md) · [V2 alternatifler](ARCHITECTURE_ALTERNATIVES_V2.md) · [V2.1 kalite karşılaştırması](ARCHITECTURE_ALTERNATIVES_QUALITY_EVALUATION_V2_1.md).

## 1. Gate değerlendirmesi (non-compensatory)

| Kapı | Mevcut kanıt değerlendirmesi | Geçişi engelleyen / gereken kanıt |
| --- | --- | --- |
| AML0 — implicit | Geçmiş durum referans; mevcut aday tasarım var | Belgelerin bulunması formel geçiş değildir. |
| AML1 — conceptual | Aday: amaç, gereksinim, kapsam, ASR mevcut | Paydaş/kapsam ve kısıt onayı; tasarım ile çalışma kapsamını ayır. |
| AML2 — defined | Aday — önceki mimari + kaynak ve test, güncel bütünlük/onay eksik | Onaylı tutarlı baseline, arayüz/veri sözleşmeleri, izlenebilir ASR, karar gerekçesi ve görüşlerin tutarlılığı. |
| AML3 — analysed | Kısmi: V2.1 B/C senaryo karşılaştırması, risk ve trade-off; seçilen B | Bağımsız uzman scenario review, kritik belirsizlik/riske feasibility deneyi, karar ve risk kabulü. |
| AML4 — realized/conformant | 19 kaynak adayı; örnekler mevcut, uygunluk kanıtı yok | check_setup, classify_changes ve evaluate_approvals altyapısı var; aday ScaffoldGenerator tek süreçte CI approval/risk ayrımını yansıtmıyor.; kabul edilmiş mimariyi gerçek modül/bağımlılık/çalışma sınırı ile eşleştir; conformance check. |
| AML5 — verified | 9 test adayı; örnek statik okundu, sonuç UNKNOWN | Onaylı QA hedeflerine karşı temsilî ortamda ASR testleri, sonuç/fixture/revizyon, bağımsız inceleme. |
| AML6 — evolution-controlled | UNKNOWN; Git/CI varlığı tek başına yeterli değil | Değişiklik etki analizi, architecture fitness/regression ve drift geçmişi; operasyon kanıtı yalnız uygun kapsamda. |

## 2. Boyut bazlı kanıt profili

| Boyut | Durum | Somut kanıt / sonraki eksik |
| --- | --- | --- |
| ASR / drivers | Aday tanımlı | QA-01 Compatibility / interoperability; QA-02 Security / integrity, confidentiality or accountability; QA-03 Reliability / fault tolerance or reproducibility; [kalite modeli](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/QUALITY_MODEL.md), hedef/senaryo onayı eksik. |
| Yapısal modülerlik | Kısmi kaynak + aday | [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/src/example_module.py), [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/scripts/check_setup.py), [`scripts/classify_risk.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/scripts/classify_risk.py), [`scripts/check_approvals.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/scripts/check_approvals.py); `pass_power_k`, `_finding`, `_codeowners_handles`, `evaluate`, `has_errors`, `render_markdown`, `_get`, `main`, `max_risk`, `classify_changes`, `git_diff_data`, `validate_high_risk_pr_body`. Önerilen zincir: Template generator > setup verifier > risk classifier > approvals gate > evidence manifest. Gerçek modül sınırı eşlemesi eksik. |
| Arayüz / entegrasyon | Aday, gerçek sözleşme UNKNOWN | Template generator > setup verifier > risk classifier > approvals gate > evidence manifest. Aday giriş: ProjectParameters; çıkış: GeneratedScaffold. Sürüm/uyumluluk ve hata kontratı doğrulanmalı. |
| Bilgi / veri akışı | Aday; çalışma izi yok | ProjectParameters → ScaffoldGenerator → GeneratedScaffold / GenerationManifest. Veri kökeni, kritik veri dönüşümü ve negatif senaryo izini doğrula. |
| Çalışma / deployment | Kısmi statik kanıt | check_setup, classify_changes ve evaluate_approvals altyapısı var; aday ScaffoldGenerator tek süreçte CI approval/risk ayrımını yansıtmıyor.  |
| Güvenlik / trust | Kritik sınır kanıtı UNKNOWN | QA-02 Inject test deletion, candidate-controlled verification and missing approval; each blocks as configured. İlgili negatif senaryoda ölçüm gerekir; uygulanamazlık gerekçeli N/A olmalı. |
| Kalite / trade-off | Kısmi nitel analiz | QA-01 (Compatibility / interoperability): Repo-local bootstrap matches template installation; QA-02 (Security / integrity, confidentiality or accountability): Local CI/risk/approval gate retains repository authority. Karşı seçeneği yeniden açma koşulu: Only with multiple repos sharing controlled CI; keep repo-specific authority. |
| Implementasyon uygunluğu | Kısmi kaynak, conformance UNKNOWN | Önceden sınıflandırılan doküman/README kapsamı; müstakil eski mimari dosyası tespit edilmemiş. · [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/src/example_module.py), [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/scripts/check_setup.py), [`scripts/classify_risk.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/scripts/classify_risk.py), [`scripts/check_approvals.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/scripts/check_approvals.py). Script/CI ve approval sözleşmelerini gerçek workflow grafiğine yerleştir; template bootstrap e2e. |
| Doğrulama | Test tanımı mevcut / sonuç UNKNOWN | [`tests/contract/test_contract_example.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/tests/contract/test_contract_example.py); `test_single_trial_equals_rate`, `test_multi_trial_reliability_decay`, `test_perfect_and_zero_boundaries`. Depo CI: [Setup Check (Kapılar Bağlayıcı mı?): success](https://github.com/cigdemavci/ise-project-template/actions/runs/53186744136); [Assurance Gates (Agent-Assisted SDLC): success](https://github.com/cigdemavci/ise-project-template/actions/runs/53186744167) Proje ASR eşlemesi ve ölçülen sonuç yok. |
| Evrim / teknik borç | UNKNOWN | [`.github/workflows/approval-gate.yml`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/.github/workflows/approval-gate.yml), [`.github/workflows/assurance-gates.yml`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/.github/workflows/assurance-gates.yml), [`.github/workflows/reusable-assurance-gates.yml`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/.github/workflows/reusable-assurance-gates.yml), [`.github/workflows/scheduled-audits.yml`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/.github/workflows/scheduled-audits.yml), [`.github/workflows/setup-check.yml`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/.github/workflows/setup-check.yml) Baseline değişikliği ve drift/fitness geçmişi review edilmedi. |

## 3. Projeye özgü test kanıtı ve kabul hedefleri

Örnek test: [`tests/contract/test_contract_example.py`](https://github.com/cigdemavci/ise-project-template/blob/38313dc75c124f0ddd68affca5292371903e6ee1/tests/contract/test_contract_example.py) — ilk 180 satır (statik); seçili test isimleri: `test_single_trial_equals_rate`, `test_multi_trial_reliability_decay`, `test_perfect_and_zero_boundaries`. Seçili assertion örnekleri:
- `self.assertAlmostEqual(pass_power_k(0.85, 1), 0.85)`
- `self.assertAlmostEqual(pass_power_k(0.90, 5), 0.59049, places=5)`
- `self.assertEqual(pass_power_k(1.0, 8), 1.0)`
- `self.assertEqual(pass_power_k(0.0, 8), 0.0)`

Bu örnek yalnız test niyetini gösterir; kapsam, PASS veya kalite hedefi sağlandı sonucu değildir.

Depo Actions kanıtı (son en fazla 10 koşum): [Setup Check (Kapılar Bağlayıcı mı?): success](https://github.com/cigdemavci/ise-project-template/actions/runs/53186744136); [Assurance Gates (Agent-Assisted SDLC): success](https://github.com/cigdemavci/ise-project-template/actions/runs/53186744167) Depo düzeyinde olup alt projeye/QA kriterine atfedilmez.

| ASR | Senaryo | Kabul hedefi | Durum |
| --- | --- | --- | --- |
| QA-01 — Compatibility / interoperability | Instantiate a fresh fixture; expected control files resolve without external secret exposure. | Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN. | UNKNOWN — yürütülmedi |
| QA-02 — Security / integrity, confidentiality or accountability | Inject test deletion, candidate-controlled verification and missing approval; each blocks as configured. | Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN. | UNKNOWN — yürütülmedi |
| QA-03 — Reliability / fault tolerance or reproducibility | Simulate local bypass and stale evidence; binding decision remains blocked or unknown. | Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN. | UNKNOWN — yürütülmedi |
| QA-04 — Reliability / robustness | Exercise malformed, missing and unsupported input at actual module boundary; explicit rejection/UNKNOWN and no silent false success. | Count unhandled failures and unsupported favorable outcomes: 0 in approved fixture corpus. | UNKNOWN — yürütülmedi |

Tüm 6 kalite kriteri için [V2.1 karşılaştırma](ARCHITECTURE_ALTERNATIVES_QUALITY_EVALUATION_V2_1.md) geçerlidir; bu tablo yalnız öncelikli örnekleri gösterir.

## 4. Olgunluk artırma planı (exit criteria)

1. **AML2:** Script/CI ve approval sözleşmelerini gerçek workflow grafiğine yerleştir; template bootstrap e2e. Onaylı kapsamı, kaynakla ilgili view/gerçek sorumlulukları ve interface/DFD/sequence'ı aynı SHA üzerinde çapraz incele. Kabul: kritik bileşen, arayüz, ASR ve kararın tamamı bağlantılı; açıklamasız kritik boşluk yok. 
2. **AML3:** B — Repository-local CI template için QA-01 (Compatibility / interoperability): Repo-local bootstrap matches template installation; QA-02 (Security / integrity, confidentiality or accountability): Local CI/risk/approval gate retains repository authority senaryosunu bağımsız uzmanla değerlendir. Kritik risk için eşdeğer fixture ve feasible karşı aday deneyi; Only with multiple repos sharing controlled CI; keep repo-specific authority. koşulunu karar kaydına ekle. Kabul: ölçülen kritik feasibility, trade-off/risk kaydı ve review.
3. **AML4:** Mevcut kaynak sorumluluklarını onaylanan baseline'a eşleştir; statik dependency/contract kontrolü ve nominal/hata çalışma izi al. Kabul: kritik yapılar gerçek, sürümlü ve uygun; açıklamasız kritik violation = 0.
4. **AML5:** Yukarıdaki ASR'leri ve modelde kalan tüm uygulanabilir zorunlu kriterleri onaylı hedeflerde çalıştır; fixture/ortam/revizyon/sonuç ve reviewer kaydet. Kabul: zorunlu kriterlerde FAIL/UNKNOWN yok; bağımsız review; ölçülmemiş eşik uydurma.
5. **AML6 (yalnız gerekli kapsam):** Mimari fitness check, dependency/contract drift ve değişiklik etki analizini CI'ya kat; en az ardışık değişikliklerde tekrar kanıtı ve ilgili işletim/geri dönüş senaryosu. Prototipte üretim SLA'sı varsayma.

**Sınır:** Statik örnek incelemesi ve geçmiş CI sorgusu; bu tur test yürütme, tam kod analizi, runtime ölçüm, bağımsız audit veya ADR onayı yapılmadı. Hiçbir gate formel PASS olarak terfi ettirilmedi. Aday AML, uygulama olgunluğu, kalite sonucu ve hedef tasarım birbirinden ayrıdır.
