# Ek H iş kaydı

Yalnızca sona eklenir.

## 2026-12-31: Protokol v2 taslağı

- **İstek:** Sahip, "Ek H protokolüne başla".
- **Bağlı iş:** agentic-pattern-library#57 (TB-D103)
- **Taban:** `main` 34f3c3c · **Dal:** `claude/appendix-h-protocol-v2` · **PR:** açılmadı (Aşama 1 açık)
- **Risk:** Orta (deney kodu ve belge; `scripts/`, CI ve kilitli testlere dokunulmadı)
- **Yapılan:** Protokol v2 taslağı, eşleştirilmiş analiz aracı, birim testleri, v1'e uyarı notu
- **Doğrulama:** Tüm test paketi ve protokol §2'deki simülasyonlar yerelde çalıştırıldı
- **Yapılmayan:** Gerçek model çağrısı, görev kümesi, işlem hattı, ön kayıt
- **Bağımsız inceleyici:** Yok; farklı aileden veya insan incelemesi gerekiyor
- **Bekleyen karar:** Protokol §9, K1–K7
- **Geri alma:** Dalı silmek yeterli
- **Durum:** PROPOSED

## 2026-12-31: Model aileleri seçildi

- **İstek:** Sahip, "Claude ve OpenAI" (K1'in aile kısmı)
- **Taban:** d273eb3 · **Dal:** `claude/appendix-h-protocol-v2` · **PR:** açılmadı
- **Risk:** Düşük (yalnızca belge)
- **Yapılan:** Karar protokol §3 ve §9'a yazıldı; §8'e çıkar çatışması tehdidi eklendi
- **Doğrulama:** Yalnızca belge değişti; test çalıştırılmadı
- **Bağımsız inceleyici:** Yok
- **Bekleyen karar:** K1 sürümler, K2–K7
- **Geri alma:** Bu commit'i geri almak
- **Durum:** PROPOSED
