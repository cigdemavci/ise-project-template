# Mimari–kod fark analizi — ise-project-template

Tarih: 2027-01-01 · **Karar: Kod önde — as-built eksik** · **Öncelik: P2 — tersine mimari mühendislik**

## 1. Karşılaştırma tablosu

| Boyut | Kod / as-is | Mimari / to-be | Fark |
|---|---|---|---|
| Genel kapsam | 19 kaynak adayı, 9 test dosyası adayı | Önceki taramada ayrı mimari baseline bulunamadı; [yeni beş görünüm](ARCHITECTURE_VIEWS.md) | check_setup, classify_changes ve evaluate_approvals altyapısı var; aday ScaffoldGenerator tek süreçte CI approval/risk ayrımını yansıtmıyor. |
| Sınıf / veri modeli | `pass_power_k`, `_finding`, `_codeowners_handles`, `evaluate`, `has_errors`, `render_markdown`, `_get`, `main` | `ProjectParameters`, `ProjectBaseline`, `ScaffoldGenerator`, `TemplateValidator`, `GeneratedScaffold`, `GenerationManifest` | Aday sınıf/rol adları örnek deklarasyonlarla birebir eşlenmedi. İsim farkı tek başına işlev yokluğu değildir; anlamsal eşleme gerekir. |
| Bileşen ve çalışma sınırı | `src/example_module.py`, `scripts/check_setup.py`, `scripts/classify_risk.py`, `scripts/check_approvals.py` | `workflow` mantıksal mimari; aday tasarım | Gerçek modül, bağımlılık ve çalışma sınırı ile aday komponent arasında 1:1 iz henüz onaylanmadı. |
| Aktivite / DFD / sequence | Kaynak örneğinde işlev ve veri yapıları gözlendi; çağrı/durum sırası çalıştırılarak izlenmedi. | `ProjectParameters → TemplateValidator → ScaffoldGenerator → GeneratedScaffold / GenerationManifest`, hata/unknown dalı ve kanıt kaydı | Script/CI ve approval sözleşmelerini gerçek workflow grafiğine yerleştir; template bootstrap e2e. |
| Kalite / test | 9 test adayı; [örnek test](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/tests/contract/test_contract_example.py) | [Kalite modeli](QUALITY_MODEL.md) ve [kalite odaklı tasarım](QUALITY_DRIVEN_ARCHITECTURE.md) | Bu tur test çalıştırılmadı; quality scenario sonuçları ve karar bazında trace gereklidir. |

**Karar gerekçesi:** Uygulama yapısı gözleniyor; önceki taramada tam açık mimari baseline görünmüyor, yeni UML aday tasarım.

## 2. Kaynak kanıtı — [incelenen Git revizyonu](https://github.com/cigdemavci/ise-project-template/tree/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c)

| Kaynak | Gözlemlenen tanımlar (seçili) | İnceleme |
|---|---|---|
| [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/src/example_module.py) | `pass_power_k` | Sınırlı kaynak örneği |
| [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/check_setup.py) | `_finding`, `_codeowners_handles`, `evaluate`, `has_errors`, `render_markdown`, `_get`, `main` | Sınırlı kaynak örneği |
| [`scripts/classify_risk.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/classify_risk.py) | `max_risk`, `classify_changes`, `git_diff_data`, `validate_high_risk_pr_body`, `main` | Sınırlı kaynak örneği |
| [`scripts/check_approvals.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/check_approvals.py) | `_effective_level`, `_valid_approvers`, `evaluate_approvals`, `_api`, `_paged`, `fetch_pr_context`, `main` | Sınırlı kaynak örneği |


## 3. Aksiyon ve kabul

- Script/CI ve approval sözleşmelerini gerçek workflow grafiğine yerleştir; template bootstrap e2e.
- Gerçek sınıf/bileşen ve interface kontratını kaynak revizyonu ile ilişkilendir; nominal, hata ve belirsizlik dalını ölç.
- Hedef D seçilmediği sürece dağıtık alternatifi zorunlu implementasyon eksikliği olarak açma. Tasarım sahibi kararını kaydet.
- Uygunluk testi çalıştırılmadan maturity seviyesi yükseltilmez.

## 4. Sınırlar

Bu bir kaynak örneklerine ve mimari belgelerine dayalı statik gap incelemesidir; tüm satırların tam AST/çağrı grafı analizi, dinamik yürütme, kalite ölçümü veya bağımsız denetim değildir. Aday UML isimlerinin kodda birebir geçmemesi tek başına uygunsuzluk kanıtı değildir. Test sayısı dosya adayı sayısıdır, başarı sonucu değildir.
