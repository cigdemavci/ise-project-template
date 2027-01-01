# SPEC-007: Bağımlılık Varlık Denetimi (RM-A15)

- **Durum:** Önerildi (PR incelemesinde)
- **Risk Düzeyi:** Yüksek (`scripts/`)
- **Issue:** #20 (RM-A15) — "Uydurma bir paket adı CI'da reddediliyor ya da mevcut kontrolün bunu yaptığı kanıtlandı."

## Mevcut Kontrol Envanteri (2027-01-01)

| Kontrol | Nerede | Uydurma paket adına karşı |
|---|---|---|
| İzin listesi | `scripts/check_dependencies.py` + `.github/allowed-packages.txt` (base commit'ten, SPEC-001 K2) | `requirements*.txt` ve `pyproject.toml` `dependencies` içine eklenen, listede olmayan ad reddedilir. |
| PyPI varlık kontrolü | aynı script, CI'da `--check-pypi` | PyPI'da 404 dönen ad reddedilir; ağ hatası da reddedilir (fail-closed). |
| OSV-Scanner | `assurance-gates.yml` (Ek A) | Bilinen açıkları tarar; var olmayan paketi yakalamaz. |
| Gitleaks | `assurance-gates.yml` (Ek A) | Kapsam dışı (secret). |

**Yeniden üretilen açıklar.** Aşağıdaki girdilerin hiçbiri ayrıştırıcı tarafından görülmüyordu, bu yüzden izin listesi ve PyPI kontrolü atlanıyordu:

1. doğrudan URL bağımlılığı: `paket @ https://…`, `paket @ git+https://…` (requirements ve pyproject);
2. VCS veya URL satırı: `git+https://…#egg=paket`, `-e git+…`, doğrudan `https://…whl`;
3. paket kaynağı seçeneği: `-i`, `--index-url`, `--extra-index-url`, `-f`, `--find-links`, `--trusted-host`;
4. dahil edilen dosya: `-r` veya `-c` ile, adı manifest kalıbına uymayan bir dosyayı dahil etmek (ör. `-r other-requirements.txt`); o dosyanın içeriği hiç taranmıyordu;
5. izin listesine eklenen ad: varlığı denetlenmiyor, yalnızca insan incelemesine kalıyordu.

## Kabul Kriterleri

- **D1 — Mevcut davranış kanıtlanır:** İzin listesinde olmayan uydurma bir ad `[İZİNSİZ PAKET]` ile, PyPI'da bulunmayan ad `[PYPI DOĞRULAMA]` ile reddedilir. Uçtan uca bir git deposunda script çıkış kodu 1'dir.
- **D2 — Doğrudan URL ve VCS:** (1) ve (2)'deki satırlar `[DOĞRUDAN KAYNAK]` ihlalidir. İzin listesinde olsa bile geçmez, çünkü paket PyPI dışından gelir ve ad doğrulaması anlamsızdır.
- **D3 — Paket kaynağı:** (3)'teki seçenekler `[PAKET KAYNAĞI]` ihlalidir (bağımlılık karışıklığı riski). Meşru bir özel dizin gerekiyorsa bu karar sahibindir ve kontrol ayrı bir PR ile gevşetilir.
- **D4 — Dahil edilen dosya:** Manifest kalıbı `*requirements*.txt` olarak genişletilir (ör. `dev-requirements.txt`). `-r` veya `-c` ile bu kalıba uymayan bir dosyanın dahil edilmesi `[TARANMAYAN DOSYA]` ihlalidir.
- **D5 — İzin listesi eklemeleri:** `--check-pypi` açıkken `.github/allowed-packages.txt` dosyasına eklenen her ad PyPI'da doğrulanır; bulunamazsa `[İZİN LİSTESİ · PYPI]` ihlalidir. Bulunursa ilk yükleme tarihi bilgi olarak yazdırılır; 90 günden yeni paketler `[YENİ PAKET]` notuyla işaretlenir. Bu not, D7'deki deneme kanıtı zorunluluğu etkin değilken ihlal sayılmaz.
- **D7 — Paket deneme alanı (yeni paketler için karantina):**
  - Yeni iş akışı `package-trial.yml` elle tetiklenir (`workflow_dispatch`, girdi: paket adı, isteğe bağlı sürüm). Run adı `Paket denemesi: <paket>` olur.
  - İşin **hiçbir GitHub yetkisi yoktur** (`permissions: {}`) ve gizli anahtar kullanmaz. Paket yalnızca her koşuda sıfırdan kurulan bir runner'da çalışır.
  - `scripts/package_trial.py` önce paket dosyalarını PyPI JSON API'sinden indirir ve **kod çalıştırmadan** inceler:
    - wheel var mı, yoksa yalnız kaynak paket (`sdist`, kurulumda `setup.py` çalışır) mı;
    - wheel içinde Python açılışında kendiliğinden çalışan `.pth` dosyası var mı;
    - derlenmiş ikili dosya var mı (`.so`, `.dll`, `.exe`, `.dylib`);
    - `setup.py` içinde özel kurulum komutu (`cmdclass`) var mı;
    - kurulum veya paket giriş dosyalarında ağ, süreç ya da gizlenmiş kod kalıpları var mı (`subprocess`, `socket`, `urllib`, `exec`, `eval`, `base64` ile uzun blob).
  - Ardından paket izole bir sanal ortama bağımlılıksız kurulur ve içe aktarılır; sonuç kaydedilir.
  - Bilinen açıklar OSV API'sinden sorgulanır. Paketin yaşı, sürüm sayısı, yayıncısı ve proje bağlantıları listelenir.
  - Rapor iş özetine ve artifact'a yazılır. Rapor karar vermez, bulguları listeler.
  - **Kapı:** `--pr-body-env` verildiğinde, izin listesine eklenen ve ilk yüklemesi 90 günden yeni olan bir paket için PR açıklamasında `Package-Trial: <paket> <run-url>` satırı zorunludur. Satır yoksa veya doğrulanamazsa ihlal `[YENİ PAKET · DENEME YOK]` olur. Doğrulamada GitHub API ile run'ın aynı depoda `package-trial.yml` iş akışına ait olduğu, `success` ile bittiği ve run adında aynı paketin geçtiği kontrol edilir. Token yoksa doğrulama başarısız sayılır (fail-closed).
  - `--pr-body-env` verilmezse D5'teki davranış sürer: yeni paket yalnız not düşer.
- **D6 — Yorumlar:** Yorum satırları ve satır sonu yorumları (`# …`) ihlal üretmez.

## Sınırlar

- Deneme alanı güvenliği **kanıtlamaz**: belirli bir tarihi, ortamı veya CI dışında çalışmayı bekleyen kötü niyetli kod denemede sessiz kalabilir. Deneme riski azaltır ve incelemeye kanıt verir; incelemenin yerini tutmaz.
- PyPI'da **var olan** ama kötü niyetle kaydedilmiş bir ad (gerçek slopsquatting) yalnızca varlık kontrolüyle yakalanamaz. Savunma, izin listesinin insan incelemesidir. D5 bu incelemeye paketin yaşını ekler.
- Poetry biçimi (`[tool.poetry.dependencies]`), `setup.py`, `setup.cfg`, `Pipfile` ve Python dışı ekosistemler (`package.json` vb.) kapsam dışıdır. Bu depolar Python şablonudur; ihtiyaç doğarsa ayrı bir spec yazılır.
- Kapılar base commit'ten çalıştığı için (SPEC-001 K2) yeni kurallar birleştikten sonraki PR'larda etkilidir.
