# ADR-004: Kilitli Test Değişiklik Yolu ve Kritikliğe Göre Test Yazarlığı

- **Tarih:** 2026-12-08
- **Durum:** Önerildi (CODEOWNERS onayı bekliyor — `docs/adr/`, `docs/ci/`, `scripts/`)
- **Araştırma Hattı:** Shared Engineering Infrastructure
- **Sorumlu İnsan:** Dr. Çiğdem Avcı
- **Kullanılan Gem / Agent (varsa):** `claude-code / anthropic` — farklı model ailesi incelemesi birleştirmeden önce gerekli (D4). Bu ADR henüz böyle bir inceleme almadı.
- **Ayrıntılı gerekçe ve endüstri taraması:** `ise-lab-handbook` deposu, `docs/decisions/lab-rules-v2.md` (DEC-01, DEC-02, DEC-04).
- **Önceki sürüm:** etiket `v1.1`.

## 1. Bağlam ve Gereksinimler

1. `scripts/check_test_lock.py` belgesinde `ALLOW_LOCKED_TEST_CHANGE=true` ile kilit açılabileceği yazıyordu; ancak hiçbir kod bu değişkeni okumuyordu (ölü referans). README ise kilit açmanın yalnızca ruleset bypass ile olduğunu söylüyordu.
2. `docs/ci/org-ruleset-main.json` örneğinde bypass modu `always` idi.
3. Hangi testi insanın, hangisini agent'ın yazacağı kurala bağlı değildi.

## 2. Değerlendirilen Alternatifler

| Alternatif | Güçlü Yönler | Zayıf Yönler / Riskler |
| :--- | :--- | :--- |
| **A1:** Ortam değişkeni / etiketle kilit açma | Basit | Korunan değişikliğin içinden açılabilir; CI yapılandırmasını değiştiren PR kendi kilidini açabilir |
| **A2:** Ruleset bypass, `always` modu | GitHub'ın yerleşik denetim izi | Bypass yetkilisi PR'sız doğrudan push yapabilir |
| **A3:** Ruleset bypass, `pull_request` modu | Bypass yalnızca PR üzerinden; incelenebilir ve denetim izi görünür | Danışmanın her kilitli test değişikliğinde elle işlem yapması gerekir |
| **A4:** Ruleset bypass, `exempt` modu | Sürtünmesiz | Kural sessizce atlanır; görünür denetim sinyali zayıftır |

Test yazarlığı için: (B1) tüm testleri insan yazar; (B2) tüm testleri agent yazabilir; (B3) kritikliğe göre ayrım.

## 3. Karar ve Açıklanabilir Gerekçe

**A3 ve B3 seçildi.**

- Kilitli test yalnızca danışmanın `pull_request` modundaki ruleset bypass'ı ile, CODEOWNERS incelemesinden sonra birleşir. `check_test_lock.py` içindeki ölü referans kaldırıldı; örnek ruleset `pull_request` moduna alındı.
- **Kritik test** = Yüksek riskli bir değişikliği veya Yüksek öncelikli bir gereksinimi koruyan test ya da `tests/contract|regression|negative/` altındaki her test. Kritik testi insan (öğrenci) yazar; agent yalnızca önerir. Kritik olmayan testi agent `tests/unit/` altına yazabilir; bu test yardımcı kanıttır.
- Gerekçe: doğrulama bağımsızlığı kritiklikle artar (DO-178C ilkesi); agent tarafından yazılan test yamalarının önemli bir kısmında oracle sinyali zayıftır (ön baskı çalışmalar); aynı süreçten çıkan test kodun varsayımlarını devralır. Kaynak listesi handbook karar kaydındadır.

## 4. Kalite Ödünleşimleri (Trade-offs)

- **Kazanç:** Tek, görünür ve denetlenebilir kilit açma yolu; kritik doğrulama insanda kalır.
- **Maliyet / Kayıp:** Danışman yükü artar; kritik olmayan testlerde agent'ın yazdığı test tek başına kanıt sayılmaz.
- **İzlenecek Eşikler:** Dönem başına bypass sayısı ve her bypass'ın bağlı spec değişikliği; kritik test PR'larında köken trailer'ının insan yazarı göstermesi.

## 5. Kanıt Bağlantıları

- `scripts/check_test_lock.py` (belge düzeltmesi; davranış değişmedi)
- `docs/ci/org-ruleset-main.json` (`bypass_mode: pull_request`)
- Test takımı: `python3 -m unittest discover -s tests` — değişiklikten sonra tümü geçti.
- Not: Mevcut testler `bypass_mode` alanını kontrol etmiyor. Bunu kilitleyen bir test kilitli/kontrol düzlemi kapsamında olduğundan insan tarafından yazılmalıdır (bu ADR'nin kuralı gereği eklenmedi).
