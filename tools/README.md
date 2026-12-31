# Sözde test denetimi (`pseudo_tested.py`)

Testlerin **çağırdığı** ama gerçekte **kontrol etmediği** fonksiyonları bulur.

## Nasıl çalışır?

Araç, projenin geçici bir kopyasında her fonksiyonun içini sırayla boşaltır ve testleri yeniden çalıştırır. Testler yine geçiyorsa o fonksiyonu gerçekte hiçbir test korumuyordur. Sizin dosyalarınız değişmez.

```python
def indirim(fiyat: int) -> int:      # asıl kod
    return fiyat * 80 // 100

def indirim(fiyat: int) -> int:      # aracın denediği hali
    return 0
```

Kapsama (coverage) raporu bu durumu göstermez: fonksiyon çalıştığı için "kapsandı" sayılır.

## Kullanım

Proje klasöründe:

```bash
python3 tools/pseudo_tested.py --src src
```

pytest kullanıyorsanız:

```bash
python3 tools/pseudo_tested.py --src src --test-cmd "python3 -m pytest -x -q"
```

| Seçenek | Anlamı |
| :-- | :-- |
| `--json sonuc.json` | Sonucu dosyaya da yazar |
| `--workers 4` | Aynı anda kaç kopyada test çalışacağı |
| `--fail-on-pseudo` | Sözde test edilmiş fonksiyon varsa 1 koduyla çıkar |

Süre, kabaca fonksiyon sayısı × test süresi kadardır. Çıkış kodu 2, aracın güvenilir sonuç veremediğini gösterir (ör. testler zaten geçmiyor).

## Sonucu okumak

| Sonuç | Anlamı | Ne yapmalı? |
| :-- | :-- | :-- |
| Sözde test edilmiş | İçi boşaldı, hiçbir test fark etmedi | Sonucu veya yan etkiyi kontrol eden bir `assert` ekleyin |
| Zayıf | Bazı sahte değerler fark edilmedi | Karşı durumu da test edin (ör. `False` dönen hal) |
| Hiç çağrılmayan | Test bu fonksiyona ulaşmıyor | Test yazın ya da kod gereksizse silin |
| Test edilmiş | Bütün boş haller fark edildi | — |

"Test edilmiş", fonksiyonun doğru olduğunu göstermez; yalnızca tamamen boşalmasının fark edildiğini gösterir. Her bulgu da eksik değildir: yalnızca log yazan bir fonksiyon bilerek test edilmemiş olabilir.

## Sınırlar

- **Testleri zararsız olan projelerde kullanın.** Tehlikeli bir işlemi engelleyen fonksiyon da boşaltılır. Testler gerçek veritabanına, dosyalara veya ağa yazıyorsa çalıştırmayın.
- Yalnızca Python. İç içe fonksiyonlar ayrı denetlenmez. Java için aynı yöntemi [Descartes](https://github.com/STAMP-project/pitest-descartes) uygular; JDK 21 ve JUnit 5 ile çalışan sürümler: `pitest-maven` 1.15.8, `descartes` 1.3.4, `pitest-junit5-plugin` 1.2.1.
- Test dosyaları (`test_*.py`, `*_test.py`, `tests/`) denetlenmez.
- Tip bilgisi olmayan fonksiyonlarda, testler sırasında dönen değerin tipine göre sahte değer seçilir. Tanınmayan tiplerde (ör. kendi sınıfınız) yalnızca `None` ve `True` denenir; araç burada bir boşluğu kaçırabilir.
- `.git`, sanal ortamlar, `.env` ve `secrets/` kopyalanmaz; bunlara ihtiyaç duyan testler başarısız olur.
- Bazen geçip bazen kalan testler sonucu bozar.
- Linux'ta denendi. macOS'ta denenmedi; Windows'ta çalışmaz.
