# SDLC altyapısı için test kapsamı

6 Aralık 2026 · `docs/explainability-graph` · ölçülen commit `9dfaeee` · Python 3.12.14 · coverage.py 7.12.0

**60/60 test geçti.** Çalıştırılabilir satır kapsamı **823/1338 (%61,5)**, dal kapsamı **299/554 (%54,0)**. Grafik, çalıştırılan ve ölçüme giren toplam noktaları gösterir.

## Kapsam grafiği

```mermaid
flowchart LR
    TEST["unittest discover<br/>60/60 geçti"]
    TOTAL["Toplam<br/>Satır 823/1338 (%61,5)<br/>Dal 299/554 (%54,0)"]
    TEST --> TOTAL
    TOTAL --> SRC["src/<br/>Satır 6/6 (%100,0)<br/>Dal 4/4 (%100,0)"]
    TOTAL --> SCRIPTS["scripts/<br/>Satır 758/1248 (%60,7)<br/>Dal 280/512 (%54,7)"]
    TOTAL --> HOOKS[".agents/hooks/<br/>Satır 59/84 (%70,2)<br/>Dal 15/38 (%39,5)"]
```

## Dosya bazında kapsam

| Dosya | Satır | Dal |
| --- | ---: | ---: |
| `.agents/hooks/guard_pre_tool.py` | 59/84 (%70,2) | 15/38 (%39,5) |
| `scripts/analyze_appendix_h.py` | 72/109 (%66,1) | 9/22 (%40,9) |
| `scripts/check_commit_order.py` | 57/78 (%73,1) | 23/36 (%63,9) |
| `scripts/check_cumulative_drift.py` | 67/97 (%69,1) | 25/40 (%62,5) |
| `scripts/check_dependencies.py` | 68/117 (%58,1) | 34/58 (%58,6) |
| `scripts/check_egs_cc_gates.py` | 84/135 (%62,2) | 39/70 (%55,7) |
| `scripts/check_test_lock.py` | 54/72 (%75,0) | 27/36 (%75,0) |
| `scripts/classify_risk.py` | 76/106 (%71,7) | 34/48 (%70,8) |
| `scripts/collect_sdlc_metrics.py` | 72/124 (%58,1) | 21/46 (%45,7) |
| `scripts/run_diff_mutation.py` | 67/158 (%42,4) | 26/70 (%37,1) |
| `scripts/run_pass_k_eval.py` | 62/108 (%57,4) | 12/24 (%50,0) |
| `scripts/scan_secret_content.py` | 32/48 (%66,7) | 13/20 (%65,0) |
| `scripts/verify_provenance_trailer.py` | 47/96 (%49,0) | 17/42 (%40,5) |
| `src/example_module.py` | 6/6 (%100,0) | 4/4 (%100,0) |
| **Toplam** | **823/1338 (%61,5)** | **299/554 (%54,0)** |

`src/` için %100, altı çalıştırılabilir satırı ve dört dalı kapsıyor. Mutasyon çalıştırıcısı ölçümde en fazla kapsanmayan satıra sahip dosya (91). Bu tablodaki dal kapsamı, ADR-001’deki mutant öldürme oranından ayrı bir ölçümdür.

## Ölçüm sınırı

Ölçüm bu checkout’taki `src/`, `scripts/` ve `.agents/hooks/` altındaki Python dosyalarını kapsar. Alt süreç ölçümü açıktır. Geçici dizinlere kopyalanan kaynak dosyalar, ölçüm köklerinin dışında kalır. Shell betikleri, YAML iş akışları ve uzak GitHub Actions adımları bu ölçüme girmez. PR #4 ve #5’in ayrı dalları da bu kesitin dışındadır. Açıklanabilirlik grafındaki canlı kanıtlar için [karar ve kanıt tablosuna](explainability-graph-kilavuzu.md#kanıtı-okuma-tablosu) bakın.

Satır kapsamı çalıştırılan ifadelerin tüm çalıştırılabilir ifadelere oranıdır. Dal kapsamı ziyaret edilen akış dallarının tüm ölçülebilir dallara oranıdır. Boş `__init__.py` dosyaları tablodan çıkarıldı ve toplamı etkilemiyor.

## Tekrarlama

Depo kökünden çalıştırın. Araç ve çıktı geçici dizinde kalır.

```bash
measurement=$(mktemp -d)
python3 -m venv "$measurement/venv"
"$measurement/venv/bin/python" -m pip install coverage==7.12.0
cat > "$measurement/coveragerc" <<EOF
[run]
branch = True
source =
    $PWD/src
    $PWD/scripts
    $PWD/.agents/hooks
patch = subprocess
data_file = $measurement/.coverage
EOF
"$measurement/venv/bin/python" -m coverage run --rcfile="$measurement/coveragerc" -m unittest discover -s tests
"$measurement/venv/bin/python" -m coverage combine --rcfile="$measurement/coveragerc"
"$measurement/venv/bin/python" -m coverage json --rcfile="$measurement/coveragerc" -o "$measurement/coverage.json"
```
