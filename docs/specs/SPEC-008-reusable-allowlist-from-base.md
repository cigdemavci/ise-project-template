# SPEC-008: Reusable Workflow'da Paket İzin Listesi Base Commit'ten Okunur

- **Durum:** Önerildi (PR incelemesinde)
- **Risk Düzeyi:** Yüksek (`.github/workflows/`, `docs/ci/`)
- **Issue:** #20 (RM-A15), bulgu 2b · İlgili: SPEC-001 K2, SPEC-007 (#43)

## Sorun

`assurance-gates.yml`, `check_dependencies.py`'ye izin listesini PR'ın base commit'inden verir (`--allowlist "$TRUSTED/.github/allowed-packages.txt"`, SPEC-001 K2).

`reusable-assurance-gates.yml` ise aynı betiği `--allowlist` vermeden çağırır. Betik varsayılan `.github/allowed-packages.txt` dosyasını çalışma dizininden, yani PR'ın kendi checkout'undan okur.

Sonuç: Bir PR hem `requirements.txt`'ye bir paket ekleyip hem de aynı paketi izin listesine yazarsa, izin listesi kontrolü geçer. Bu, issue #20'deki deneyde vaka 2b olarak yeniden üretildi. Paket PyPI'da kayıtlıysa, örneğin saldırgan uydurulan adı önceden kaydettiyse, onu durduracak başka bir kontrol kalmaz.

## Kabul Kriterleri

- **K1 — İzin listesi base'den:** Reusable workflow, bağımlılık adımından önce `git show "$BASE_SHA:.github/allowed-packages.txt"` ile listeyi geçici bir dosyaya alır ve `check_dependencies.py`'ye `--allowlist "$BASE_ALLOWLIST"` ile verir. PR'ın izin listesinde yaptığı değişiklik ancak birleştikten sonraki PR'larda etkili olur.
- **K2 — Liste yoksa fail-closed:** Base commit'te liste yoksa boş liste kullanılır, yani her yeni paket ihlaldir. Bu durum adım özetine yazılır.
- **K3 — Ayna:** `docs/ci/reusable-assurance-gates.yml`, `.github/workflows/reusable-assurance-gates.yml` ile birebir aynı kalır.
- **K4 — Test workflow'daki kodu çalıştırır:** Kabuk parçası `# >>> ise-base-allowlist` ve `# <<< ise-base-allowlist` işaretleri arasındadır. Birim testi parçayı workflow dosyasından okuyup geçici bir git reposunda çalıştırır; böylece test ile workflow birbirinden ayrışamaz.

## Sınırlar

- PyPI'da kayıtlı ama kötü niyetli bir adı bu düzeltme tek başına yakalamaz. Savunma, base'deki insan onaylı izin listesidir.
- `check_dependencies.py` değişmez. Kontrol düzleminin eski ve yeni sürümleriyle uyumludur.
- Kapılar base commit'ten çalıştığı için (SPEC-001 K2) bu düzeltme kendi PR'ında değil, birleştikten sonra etkili olur.
- Ayrıştırıcı kapsamı (URL, VCS, paket kaynağı ve `-r` satırları) SPEC-007'nin (#43) konusudur.
