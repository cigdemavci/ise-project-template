# Davranışsal Yetkinlik Rubriği (Öğrenci ve Ekip Değerlendirmesi)

Bu rubrik deneyim yılını değil, PR geçmişi, ADR'ler, deney kayıtları ve kısa *agent'sız debug/savunma* oturumlarındaki gözlemlenebilir davranışı ölçer (Kılavuz Bölüm 8).

| Boyut | Uygulayıcı (Başlangıç) | Denetleyici (Hedef) | Sistem Tasarımcısı (İleri) |
| :--- | :--- | :--- | :--- |
| **1. Güvenlik** | Agent'ı varsayılan izinlerle çalıştırır; paket adlarını kontrol etmez | En az yetki uygular; bağımlılıkları ve dış girdiyi doğrular | Sandbox, egress ve MCP güven sınırlarını mimariye gömer |
| **2. Doğrulama** | Agent'ın yeşil testlerini yeterli sayar | Test manipülasyonunu ve API halüsinasyonunu yakalar | Bağımsız kanıt katmanı ve test dizini kilidi kurar |
| **3. Bağlam ve Bakım** | Kısa promptla büyük kod bloğu üretir | Spec sözleşmesi yazar; anlama borcunu denetler | `AGENTS.md` mimarisini ve rollback kültürünü yönetir |
| **4. Eval ve Trade-off** | Tek başarılı çalıştırmaya (`pass@1`) güvenir | Maliyet, gecikme ve doğruluk dönüşümünü ADR'ye yazar | `pass^k` eval seti ve yönlendirici riskini yönetir |
| **5. İnsan ve Yönetişim** | Hızlı onay verir; gizlilik ve lisansı atlar | Maskeleme ve lisans kurallarına uyar | Otomasyon yanlılığına ve beceri körelmesine karşı ekip pratiği tasarlar |
| **6. Köken ve Ölçüm** | Hıza ve PR sayısına bakar | Köken etiketlerini tutar; rollback ve kök nedeni izler | Başlangıç değerli metrikler ve GSN argümanıyla karar verir |
