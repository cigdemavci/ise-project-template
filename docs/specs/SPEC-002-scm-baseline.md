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
- Değişen satır taraması yalnız kaynak dizinleri altındaki `.py` dosyalarına bakar. `--files` ile açıkça verilen dosyalar bu denetimin dışındadır.
- Kaynak dizini dışında değişen `.py` dosyaları (testler hariç) bilgi olarak listelenir; kapıyı tek başına düşürmez.
- Kaynak dizini dolu ama değişen kaynak satırı yoksa eski davranış korunur (TEMİZ, çıkış 0).
- CI, değişkeni `MUTATION_SOURCE_DIR` olarak geçirir. Base commit'teki eski betik bu değişkeni yok sayar; bu yüzden ilk PR kendi CI'ını bozmaz.

**Bağımsız inceleme sonrası eklenenler (D4 bulguları ve öz-inceleme W1, W2):**
- **Yol normalleştirme:** `./aios` ile `aios` aynı sayılır. `.` deponun tamamı demektir; bu durumda testler kapsam dışıdır. Önceden `./` ile başlayan bir yol hiçbir değişen dosyayla eşleşmiyor ve sonuç TEMİZ çıkıyordu.
- **Kapsam dosyası (W2):** `--scope-file` ile verilen dosya (`docs/policy/mutation-scope.txt`) bir veya daha fazla `source:` satırı ve `exempt:` satırları içerir. CI bu dosyayı **base commit'ten** okur. Dosya verildiğinde `MUTATION_SOURCE_DIR` yok sayılır; bir PR kapsamı kendi iş akışından değiştiremez. Öncelik: `--source-dir` > kapsam dosyası > `MUTATION_SOURCE_DIR` > `src`.
- **Kapsam dışı kod (W1):** Değişen bir `.py` dosyası hiçbir kaynak dizini altında değilse, test dosyası değilse (`tests/`, `test_*.py`, `*_test.py`, `conftest.py`) ve bir `exempt:` desenine uymuyorsa sonuç **KANITSIZ** olur. Önceden bu yalnız "Bilgi" satırıydı; kaynak dizininde tek bir boş `__init__.py` olması gerçek kodun sınanmadan geçmesine yetiyordu. `exempt:` desenlerinde `*` klasör sınırını da geçer.

- **Test temel çizgisi (W3, düzeltme sırasında bulundu):** Değerlendirilecek en az bir mutant varsa, testler önce bozmasız kodda bir kez çalıştırılır. Hiç test çalışmazsa (Python 3.12+ çıkış kodu 5 veya "Ran 0 tests") ya da testler bozmasız kodda zaten başarısızsa sonuç **KANITSIZ** olur. Önceden sıfırdan farklı her çıkış "mutant öldürüldü" sayılıyordu; testi hiç olmayan bir proje %100 skor alıyordu. Bu kusur SPEC-001'den beri vardı.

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
- Varsayılan desen proje önekli kimlikleri de tanır: `LOG-0001` ve `AIOS-LOG-0001`. Önceden ai-native-os'un kayıt dosyası hiç kayıt içermiyor sayılıyor ve her yeni kayıt yanlış ihlal üretiyordu.
- `--base` veya `--head` geçerli bir commit değilse sonuç **KANITSIZ** olur ve çıkış kodu 2'dir. Önceden geçersiz bir base, "dosya base'de yok" sayılıyor ve geçmiş denetimi sessizce atlanıyordu.
- Korunan dosyalar `docs/policy/append-only-logs.txt` içinde listelenir. CI bu listeyi **base commit'ten** okur; bir PR kendi kayıt dosyasını listeden çıkararak denetimden kaçamaz.

### S3 — Ajan kimliği worktree başına yalıtılır (SCM-01, SCM-07)
- Yeni `new_agent_worktree.py`, ajan için ayrı bir `git worktree` ve dal açar.
- Ad ve e-posta `extensions.worktreeConfig` ile yalnız o worktree'ye yazılır. Ana çalışma kopyasının ve kullanıcının genel (`~/.gitconfig`) ayarları değişmez.
- E-posta açıkça verilmelidir; betik tahmin etmez.
- Worktree'de `commit.gpgsign=false` ve `tag.gpgsign=false` açıkça yazılır. Önceden sahibin genel `commit.gpgsign=true` ayarı devralınıyor ve ajanın commit'i sahibin anahtarıyla imzalanmaya çalışılıyordu (SCM-02 ihlali).
- Sınır: Ajan süreci sahibin anahtar ajanına (ssh-agent, gpg-agent) erişebiliyorsa, açıkça `git commit -S` çalıştırarak yine imzalayabilir. Bunu betik engelleyemez; ajanı sahibin anahtar ajanına erişimi olmayan bir ortamda çalıştırmak gerekir.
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
