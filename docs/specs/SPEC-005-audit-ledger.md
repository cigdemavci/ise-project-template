# SPEC-005: Denetim Kaydı (Audit Ledger)

- **Durum:** Önerildi (PR incelemesinde)
- **Risk Düzeyi:** Yüksek (`.github/workflows/`, `docs/ci/`, `scripts/`)
- **Kaynak:** Zamanlanmış denetim sürecinin incelemesi (2026-12-31)

## Sorun

Zamanlanmış denetimler (`scheduled-audits.yml`, `setup-check.yml`) sonuçlarını iki yere yazıyordu: iş özetine ve yalnızca sorun bulunduğunda bir GitHub issue'suna. Bu nedenle:

1. Temiz geçen bir denetimin kalıcı kaydı yoktu; kanıt yalnızca 90 gün tutulan Actions log'undaydı.
2. Sürüklenme issue'su (#27) sonraki temiz haftalarda ne güncellendi ne de insan incelemesi istendi.
3. Kurulum kontrolünün uyarıları (ör. `CODEOWNERS_SINGLE_OWNER`) hiçbir issue'ya ulaşmıyordu.
4. Aylık yanlış-negatif örneklemi örnek bulamadığında iz bırakmıyordu. Ayrıca herkese açık depoda artifact'lar en fazla 90 gün tutulduğu için eski PR'lar havuzdan düşüyordu.

## Kabul Kriterleri

- **L1 — Her koşu kayda geçer:** Her zamanlanmış denetim, sonucu ne olursa olsun (`ok`, `warn`, `fail`, `skip`), sabit başlıklı tek bir **Denetim Kaydı** issue'suna yorum ekler. Yorum makinece okunabilir bir işaret (`<!-- ise-audit-ledger audit=… status=… date=… -->`), kısa özet ve run bağlantısı içerir. Issue yoksa oluşturulur.
- **L2 — Sürüklenme takibi:** Eşik aşıldığında mevcut davranış sürer: issue açılır veya güncellenir. Açık bir sürüklenme issue'su varken eşik aşılmayan ilk haftada issue'ya **bir kez** yorum eklenir. Yorum, mimari incelemenin sonucunu yazıp issue'yu kapatmayı **insandan** ister. Issue otomatik kapatılmaz.
- **L3 — Kurulum uyarıları görünür:** Hata → issue açılır ve iş kırmızıya düşer (mevcut davranış). Yalnız uyarı → issue açılır veya güncellenir, iş kırmızı olmaz. Bulgu yok → açık issue kapatılır.
- **L4 — Yanlış-negatif örneklemi kalıcıdır:**
  - Aylık denetim her ay kayıt bırakır; örnek yoksa bu da kaydedilir.
  - Artifact'ı olmayan birleşmiş PR'ların risk düzeyi git geçmişinden `classify_risk.py` ile **yeniden hesaplanır**. Head commit erişilebilirse `base..head` kullanılır, değilse `merge_commit^1..merge_commit`. Kaynak issue'da `yeniden hesaplandı` olarak belirtilir.
  - Düzeyi belirlenemeyen PR'lar ayrıca listelenir.
- **L5 — Yarış yok:** Kayda yazan iş akışları `ise-audit-ledger` eşzamanlılık grubunu paylaşır; böylece iki ayrı kayıt issue'su oluşmaz.

## Sınırlar

- Yeniden hesaplanan düzey, sınıflandırıcının **bugünkü** sürümüyle hesaplanır. O tarihte CI'ın verdiği karar artifact'ta saklıdır ve varsa her zaman öncelik artifact'ındır.
- Kayıt issue'su depoya yazma yetkisi olan biri tarafından düzenlenebilir. Değişmezlik iddiası yoktur; amaç görünürlük ve izlenebilirliktir.
