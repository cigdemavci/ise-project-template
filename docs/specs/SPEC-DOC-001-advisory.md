# SPEC-DOC-001 · Belge denetimi

**Plan** — Seçili kurulum belgelerindeki eksik dosya, hatalı göreli yol ve aynı sayfadaki bozuk başlık hedeflerini çevrimdışı bildir. Birleştirme, izin veya istisna onayı verme. SPEC-001 kapsamındaki zorunlu kontroller korunur.

**Kabul ölçütleri**

- Eksik veya boş zorunlu sayfa, hatalı yol ve bozuk başlık ayrı kategorilere girer. Geçerli kapsam istisnasının süresi dolunca uyarı oluşur.
- Kod örneği içindeki yollar uyarı üretmez. Harici URL açılmaz. Hedef içeriği ve erişim anahtarları rapora yazılmaz.
- PR karşılaştırması aynı kuralları ilk ebeveyne ve aday dosyalarına uygular. Sonuç kaynak sayfa ve kategori düzeyindedir. Aynı dosyada aynı türden birden fazla ihlal tek uyarı olabilir.
- Kontrol yalnız okuma yetkisiyle çalışır. Mevcut zorunlu kontrolleri, onayları ve kilitli testleri değiştirmez. Çalıştırılamayan bir denetim başarı kanıtı sayılamaz.

**Doğrulama** — Önce ayrı çalışma oturumunda altı sözleşme testi oluşturuldu. İlk çalıştırmada modül yoktu. İki ek sınır testiyle birlikte `python3 -I tests/unit/test_doc_audit.py` sekiz örneği sınar. `python3 -I tools/doc_audit.py` yapılandırmadaki belgeleri denetler. Gerçek PR çıktısı ve CODEOWNERS incelemesi ayrıca değerlendirilir.

**Geri alma** — Bu özelliğin eklediği dosyaları ilgili commit'leri geri alarak kaldır. Önceden var olan denetimlere dokunma.
