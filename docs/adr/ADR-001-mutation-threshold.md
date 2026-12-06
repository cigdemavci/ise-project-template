# ADR-001: Diff Tabanlı Mutation Testi Eşiği (Sn2 / D2)

- **Durum:** Kabul Edildi (CODEOWNERS korumalı — `docs/adr/`)
- **Tarih:** 2026-12-06
- **Kapsam:** Orta ve Yüksek riskli PR'larda değişen `src/**/*.py` satırları

## Bağlam
Kılavuz Bölüm 7 (s. 13) gereği mutation skoru eşiği CI workflow dosyasına sabit ve gerekçesiz yazılmamalı, ekip tarafından gerekçesiyle bir ADR'de tanımlanmalıdır.

## Karar
- **Mutation-Threshold:** `0.80` *(en az %80 öldürme oranı)*
- Yalnızca değişen `src/**/*.py` satırları üzerinde çalışır (`scripts/run_diff_mutation.py --threshold-adr docs/adr/ADR-001-mutation-threshold.md`).
- Eşdeğer mutantlar yalnızca insan incelemesiyle `docs/policy/excluded-mutants.md` dosyasına kaydedilerek dışlanabilir (`D2`).

## Gerekçe ve Trade-off
- `%80` eşiği, zayıf/yüzeysel birim testleri yakalarken küçük öğrenci projelerinde aşırı yanlış alarm ve CI süre maliyeti üretmeden dengeli bir başlangıç eşiği sağlar.
- Yüksek güvenlikli ödeme/kimlik çekirdeklerinde ekip yeni bir ADR ile eşiği `0.85`–`0.90` düzeyine yükseltebilir.
