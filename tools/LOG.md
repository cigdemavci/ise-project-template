# Sözde test denetimi iş kaydı

Yalnızca sona eklenir.

## 2026-12-31: İlk sürüm

- **İstek:** Sahip, "bir projeyi daha seç implement et"; seçimi ajan yaptı
- **Bağlı iş:** agentic-pattern-library#54 (TB-D012, P1); ise-project-template#18 (kısmi)
- **Taban:** `main` 34f3c3c · **Dal:** `claude/pseudo-tested-audit` · **PR:** açılmadı (Aşama 1 açık)
- **Risk:** Orta (yeni bağımsız araç; `scripts/`, CI ve kilitli testlere dokunulmadı)
- **Yapılan:** Araç, kullanım kılavuzu, birim testleri; denetimin bulduğu 3 zayıf nokta için testler
- **Deneme:** `scripts/` altında 105 fonksiyon: 71 test edilmiş, 3 zayıf, 0 sözde test edilmiş, 31 hiç çağrılmayan
- **Düzeltilen hata:** İlk denemede `_purge_bytecode` yanlış alarm verdi. Araç `PYTHONDONTWRITEBYTECODE` ayarlıyordu; kaldırıldı ve regresyon testi eklendi
- **Doğrulama:** Tüm test paketi geçti; 3 zayıf noktanın kapandığı araçla yeniden ölçüldü
- **Yapılmayan:** CI'a bağlama (`.github/` korumalı), öğrenci projesinde ve macOS'ta deneme
- **Bağımsız inceleyici:** Yok
- **Bekleyen karar:** CI'a bilgilendirme adımı olarak eklensin mi?
- **Geri alma:** Dalı silmek yeterli
- **Durum:** PROPOSED

## 2026-12-31: Öğrenci projesinde deneme

- **İstek:** Sahip, "Öğrenci projesinde dene"
- **Taban:** 81ca107 · **Dal:** `claude/pseudo-tested-audit` · **PR:** açılmadı
- **Risk:** Orta (yalnızca `tools/` ve birim testi)
- **Yapılan:** Herkese açık bir öğrenci projesinin geçici kopyasında deneme. Öğrenci deposuna yazılmadı; proje adı ve bulgular bu kayda konmadı
- **Düzeltilen iki eksik:** (1) Tip bilgisi olmayan kodda gerçek bir boşluk kaçıyordu; artık çalışma anındaki tip kullanılıyor. (2) Test dosyaları kod gibi denetleniyordu
- **Doğrulama:** Kaçan boşluk elle doğrulandı, düzeltmeden sonra araç da buldu. `scripts/` yeniden ölçüldü: 74 test edilmiş, 0 zayıf, 0 sözde test edilmiş, 31 hiç çağrılmayan
- **Yapılmayan:** Java desteği (hazır araç var), macOS denemesi
- **Bağımsız inceleyici:** Yok
- **Bekleyen karar:** Bulgular öğrenci grubuna iletilsin mi?
- **Geri alma:** Bu commit'i geri almak
- **Durum:** PROPOSED
