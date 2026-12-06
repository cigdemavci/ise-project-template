# ADR-003: Laboratuvar Hazırlığı — Kurulum Kontrolü ve Stokastik `pass^k` Demo Seti

- **Tarih:** 2026-12-06
- **Durum:** Önerildi (CODEOWNERS onayı bekliyor — `docs/adr/`, `.github/`)
- **Araştırma Hattı:** Shared Engineering Infrastructure
- **Sorumlu İnsan:** Dr. Çiğdem Avcı
- **Kullanılan Gem / Agent (varsa):** `claude-code / anthropic` — farklı model ailesi incelemesi birleştirmeden önce gerekli (D4).

## 1. Bağlam ve Gereksinimler

Bağımsız bir değerlendirme laboratuvar kurulumunda iki açık buldu:

1. **Kapılar şablondan gelir, bağlayıcılık gelmez.** "Use this template" iş akışlarını kopyalar; dal koruması / ruleset ve CODEOWNERS ayarı kopyalanmaz. `scripts/bootstrap.sh --apply-ruleset` bunu çözer ama isteğe bağlıdır: adım atlanırsa CI kırmızıyken de birleştirme yapılabilir ve bunu kimse fark etmez.
2. **Örnek eval seti `pass^k`'yi gösteremiyor.** `evals/sample_tasks.json` deterministik `unittest` komutlarıdır; `pass^5` her zaman `pass@1`'e eşittir. Lab 4'ün ana dersi ("tek deneme başarısı yanıltıcıdır") ilk çalıştırmada görünmez.

## 2. Değerlendirilen Alternatifler

| Alternatif | Güçlü Yönler | Zayıf Yönler / Riskler |
| :--- | :--- | :--- |
| **A1:** Yalnızca dokümantasyon (README uyarısı) | Ek kod yok | Mevcut durum; atlanan adım sessiz kalır |
| **A2:** Kurulum kontrolü iş akışı + stokastik simülatör | Atlanan adım görünür (issue + kırmızı kontrol); demo API anahtarı gerektirmez | Bir iş akışı ve betik daha; simülatör gerçek bir modeli temsil etmez |
| **A3:** Ruleset'i iş akışından otomatik uygulamak | Tam otomatik | `GITHUB_TOKEN` yönetici yetkisi taşımaz; PAT gerekir (gizli anahtar riski) |

## 3. Karar ve Açıklanabilir Gerekçe

**A2 seçildi.**

- `scripts/check_setup.py` + `.github/workflows/setup-check.yml`: salt-okunur token ile dalın korunup korunmadığını, zorunlu durum kontrolü olup olmadığını ve CODEOWNERS'ı kontrol eder. Hata varsa **"⚙️ Kurulum Eksik"** issue'su açar ve kırmızıya düşer; düzelince issue'yu kapatır. Haftalık da çalışır. Ayar değiştirmez (A3'ün yetki riskinden kaçınılır).
- `evals/stochastic_agent_sim.py` + `evals/stochastic_tasks.json`: 10 görevlik, başarı olasılığı 0.60–0.99 arası simüle edilmiş bir agent. `k=5` ile beklenen değerler: `pass@1 ≈ 0.84`, `pass@5 ≈ 1.00`, `pass^5 ≈ 0.51`. Ayrıca görev başarıları heterojen olduğu için deneysel `pass^5` (görevlerin `p_i^5` ortalaması) ile raporun "teorik" `(pass@1)^5` değeri farklıdır (Jensen eşitsizliği); bu da derste tartışma konusu olur.

## 4. Kalite Ödünleşimleri (Trade-offs)

- **Kazanç:** Kurulum atlanırsa ilk push'ta görünür hale gelir; Lab 4 dersi ilk çalıştırmada gözlenir.
- **Maliyet / Kayıp:** Klasik dal korumasında PR-inceleme kuralı yönetici yetkisi olmadan okunamaz → yalnızca uyarı (`PR_REVIEW_UNVERIFIED`). Simülatör sonuçları gerçek agent davranışı yerine geçmez.
- **İzlenecek Eşikler:** Kurulum issue'sunun ortalama açık kalma süresi (hedef < 7 gün); Lab 4'te öğrencilerin `pass@1` ile `pass^5` farkını doğru yorumlama oranı (rubrik Boyut 4).

## 5. Kanıt Bağlantıları

- Testler: `tests/unit/test_stochastic_eval_and_setup_check.py` (15 test; koddan önce commit edildi — D3)
- Canlı deneme: şablon deposunda kontrol yalnızca `CODEOWNERS_SINGLE_OWNER` uyarısı verdi (ruleset + zorunlu kontrol doğru okundu).
- Geri Alma Koşulu: Kurulum kontrolü iki ardışık hafta yanlış alarm üretirse iş akışı `workflow_dispatch`-only moda alınır.
