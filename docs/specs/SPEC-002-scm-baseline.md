# SPEC-002: Yazılım Yapılandırma Yönetimi Temel Çizgisi (SCM Baseline)

- **Durum:** Önerildi (PR incelemesinde)
- **Risk Düzeyi:** Yüksek (`scripts/`, `profiles/`, `docs/policy/`, `docs/ci/` ve `.github/workflows/` dosyaları)
- **Onay kaydı:** İnsan onayı bir GitHub Issue'sunda (SCM-BASELINE-001) ve bu PR'ın kendi incelemesinde verilir. Bu dosya onay durumunun kopyasını tutmaz.
- **Merkezi politika:** `ise-lab-handbook` deposundaki Git yönetişim politikası. Bu spec, o politikanın şablondaki uygulanabilir kısmını tanımlar.

## Sorumluluk dağılımı

| Depo | Sorumluluk |
| --- | --- |
| `ise-lab-handbook` | Merkezi Git yönetişim politikası |
| `ise-project-template` | Yeniden kullanılabilir Git yapılandırmaları, betikler ve CI kontrolleri (bu spec) |
| `agentic-pattern-library` | Genelleştirilebilir yapılandırma yönetimi pattern'leri |

| Araç | Rolü |
| --- | --- |
| GitHub Issue | İnsan onayı gerektiren kararlar |
| Pull Request | Önerilen yapılandırma ve politika değişiklikleri |
| CI | Bağımsız teknik doğrulama |
| PR incelemesi (native review) | İnsan onayı |
| Ruleset | Desteklendiği ve etkinleştirildiği durumlarda bağlayıcı kontrol |
| Markdown | Politika, teknik belge ve karar gerekçesi; canlı onay durumunun ikinci kopyası değil |

## Kabul Kriterleri

### S1 — Boş kaynak dizini "geçti" sayılmaz (SCM-05, `PASS_VACUOUS`)
- `run_diff_mutation.py` kaynak dizinini `--source-dir` ile, verilmezse `MUTATION_SOURCE_DIR` ortam değişkeniyle, o da yoksa `src` olarak alır.
- Diff kipinde (`--base`/`--head`; CI bu kipi kullanır) kaynak dizini yoksa, depo dışını gösteriyorsa (mutlak yol veya `..`) ya da altında hiç `.py` dosyası yoksa sonuç **KANITSIZ** olur ve çıkış kodu 0 değildir.
- Değişen satır taraması yalnız bu dizin altındaki `.py` dosyalarına bakar. `--files` ile açıkça verilen dosyalar bu denetimin dışındadır.
- Kaynak dizini dışında değişen `.py` dosyaları (testler hariç) bilgi olarak listelenir; kapıyı tek başına düşürmez.
- Kaynak dizini dolu ama değişen kaynak satırı yoksa eski davranış korunur (TEMİZ, çıkış 0).
- CI, değişkeni `MUTATION_SOURCE_DIR` olarak geçirir. Base commit'teki eski betik bu değişkeni yok sayar; bu yüzden ilk PR kendi CI'ını bozmaz.

### S2 — Yalnız sona eklenen kayıt dosyaları korunur (SCM-03)
- Yeni `check_append_only_log.py`, `--base` sürümü ile `--head` (verilmezse çalışma ağacı) sürümünü karşılaştırır.
- Şu durumlar ihlaldir ve çıkış kodu 0 değildir:
  - aynı kayıt kimliğinin (varsayılan desen `^## (LOG-\d+)`) iki kez geçmesi;
  - base'deki bir kaydın metninin değişmesi;
  - base'deki bir kaydın silinmesi;
  - kayıtların sırasının değişmesi;
  - yeni bir kaydın eski kayıtların arasına eklenmesi;
  - kayıtlardan önceki giriş bölümünün değişmesi;
  - dosyanın kendisinin silinmesi.
- Base'de olmayan yeni bir kayıt dosyası yalnız kimlik tekilliğine göre denetlenir.
- Korunan dosyalar `docs/policy/append-only-logs.txt` içinde listelenir. CI bu listeyi **base commit'ten** okur; bir PR kendi kayıt dosyasını listeden çıkararak denetimden kaçamaz.

### S3 — Ajan kimliği worktree başına yalıtılır (SCM-01, SCM-07)
- Yeni `new_agent_worktree.py`, ajan için ayrı bir `git worktree` ve dal açar.
- Ad ve e-posta `extensions.worktreeConfig` ile yalnız o worktree'ye yazılır. Ana çalışma kopyasının ve kullanıcının genel (`~/.gitconfig`) ayarları değişmez.
- E-posta açıkça verilmelidir; betik tahmin etmez.
- `main`/`master` dalına, var olan bir dala ya da var olan bir klasöre worktree açmaz.

### S4 — Güvenli Git yapılandırma dosyası (SCM-06, SCM-08)
- `profiles/git/gitconfig-baseline` yalnız isteğe bağlı olarak, depo düzeyinde `include.path` ile eklenir.
- Dosya şunları içerir:
  - nesne bütünlüğü denetimleri (`transfer.fsckObjects`, `fetch.fsckObjects`, `receive.fsckObjects`);
  - `pull.ff=only`;
  - `fetch.prune=true`;
  - `push.default=simple`;
  - `init.defaultBranch=main`;
  - birkaç okuma amaçlı kısayol (alias).
- Dosya kimlik (`user.*`), kimlik bilgisi (`credential.*`), imzalama anahtarı (`user.signingkey`) veya `commit.gpgsign` içermez.

### S5 — İmza, köken ve insan onayı ayrı tutulur (SCM-02)
- **İmza** yalnız commit'i kimin anahtarının oluşturduğunu gösterir.
- **Köken** (`Co-Authored-By`, `verify_provenance_trailer.py`) yapay zekânın katkısını kaydeder.
- **İnsan onayı** yalnız PR incelemesi ve onay issue'sudur.
- Hiçbiri diğerinin yerine geçmez: imzalı bir ajan commit'i onay sayılmaz, köken satırı imza sayılmaz.
- Bu ayrım `ise-lab-handbook` politikasında yazılıdır. Bu spec yalnız şablon betiklerinin bu üçünü karıştırmamasını şart koşar.

## Kapsam Dışı
- Kullanıcının yerel `~/.gitconfig` dosyasının değiştirilmesi.
- Ruleset'lerin etkinleştirilmesi. Bunu depo sahibi yapar.
- GitHub Education kapsamındaki yetkiler. Gerçek hesap üzerinde doğrulanmadan etkin kabul edilmez.
- `git maintenance start` gibi kullanıcının makinesinde zamanlanmış görev kuran komutlar. Bunlar yalnız belgelenir.
