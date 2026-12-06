# İnsan Onaylı Dışlanan Mutant Kaydı (GSN Defeater D2 — v3.4)

> **Kural (Bölüm 7, s. 12):** *D2 — Öldürülebilir mutantlar yanlışlıkla eşdeğer sayılıp dışlandı, skor şişti.*  
> Bu dosya, `scripts/run_diff_mutation.py` (veya `mutmut`) tarafından dışlanmasına izin verilen **yalnızca gerçek eşdeğer mutantları** insan incelemesi ve gerekçesiyle kayıt altına alır. `.github/CODEOWNERS` koruması altındadır.

| Mutant Kimliği (`dosya:satır:operatör`) | Eşdeğerlik Gerekçesi | İnceleyen (İnsan) | Tarih |
| :--- | :--- | :--- | :--- |
| *(Örnek — etkin değil: `src/foo.py:12:Lt->LtE`)* | *(Örnek: Giriş tamsayı ve üst sınır önceki kapıda doğrulanıyor)* | `@danisman` | `YYYY-MM-DD` |
