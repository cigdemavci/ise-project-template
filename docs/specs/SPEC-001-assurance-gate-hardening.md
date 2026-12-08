# SPEC-001: Güvence Kapılarının Sertleştirilmesi (Faz 0 + Faz 1)

- **Durum:** Önerildi (PR incelemesinde)
- **Risk Düzeyi:** Yüksek (CI, hook, politika ve `scripts/` dosyaları)
- **Kaynak:** *Agent Destekli SDLC Kılavuzu v3.4 — Altyapı Doğrulama Raporu* (2026-12-06)

## Amaç

Doğrulama raporunda yeniden üretilen açıkları kapatmak ve kılavuzda olup altyapıda karşılığı olmayan, maliyeti düşük kapıları eklemek. Hedef: kapılar, PR'ın kendisi tarafından ve beyanla atlatılamasın.

## Kapsam ve Kabul Kriterleri

### K1 — Test altyapısı kilitli testleri etkisiz kılamaz (Açık 1)
- `tests/` altındaki herhangi bir `__init__.py` dosyasına çalıştırılabilir içerik eklenmesi, `conftest.py`, `sitecustomize.py`, `usercustomize.py`, `*.pth`, `pytest.ini`, `tox.ini`, `setup.cfg` değişikliği `check_test_lock.py` tarafından **[TEST ALTYAPISI]** ihlali olarak raporlanır.
- Yeni ve **boş** bir `__init__.py` eklemek (yalnız boş satır/yorum) ihlal değildir.
- `classify_risk.py` bu dosyaları **Yüksek** risk sayar.
- Yeni `run_locked_tests_isolated.py`, kilitli testleri **base** sürümleriyle, `tests/unit/` olmadan, `python -I -B` ile ayrı bir kopyada çalıştırır. `tests/unit/__init__.py` içinden `unittest` yamalanıp kaynak bozulduğunda bu adım **kırmızı** döner.
- **Sınır:** `src/` içinden yapılan yamayı (ör. `src/__init__.py` ile `unittest` değiştirmek) bu adım engellemez; bu, kaynak kodun kendisidir ve insan incelemesine kalır.

### K2 — Doğrulayıcı, doğruladığı değişiklikten gelmez (Açık 2)
- Şablonun kendi `assurance-gates.yml` iş akışı kapı script'lerini, ADR eşiğini, dışlanan mutant listesini ve paket izin listesini **PR'ın base commit'inden** (`git worktree`) okur.
- Sonuç: bir PR'da yapılan kapı/politika değişikliği ancak birleştikten sonraki PR'larda etkili olur. Yeni bir paket veya mutant muafiyeti önce ayrı bir PR ile onaylanır.
- Base'de henüz bulunmayan yeni bir kapı (ilk kurulum PR'ı) atlanır ve bu durum özette açıkça yazılır.

### K3 — Mutation kanıtı güvenilir olur (Açık 3–6)
- Her mutant öncesi hedef dosyanın bytecode önbelleği silinir ve testler `-B` ile, `PYTHONDONTWRITEBYTECODE=1` ortamında çalışır.
- Zaman aşımına uğrayan mutant **öldürüldü** sayılır; script çökmez. Süre `--mutant-timeout` ile ayarlanır.
- Zincirli karşılaştırmaların (`a <= x <= b`) her operatörü ayrı mutant üretir.
- Yeni operatör: `return <ifade>` → `return None`.
- Değişen satırlarda çalıştırılabilir kod varken hiç mutant değerlendirilemezse (`0/0`) sonuç **KANITSIZ** sayılır ve kapı başarısız olur. İstisna yalnızca `docs/policy/excluded-mutants.md` içinde `` `dosya:0:NoMutants` `` kaydıyla, insan onayıyla verilir. Yalnız docstring, yorum, `import` veya `pass` değişikliği 0/0 sayılmaz.

### K4 — Secret taraması geçmişi kapsar (Açık 7)
- `scan_secret_content.py` varsayılan olarak `base..head` aralığındaki **her commit'i** ayrı tarar; ara commit'te eklenip silinen anahtar bulunur.
- Yer tutucu muafiyeti yalnızca **eşleşen değerin kendisi** yer tutucu işareti taşıyorsa uygulanır; satırdaki bir yorum (`# example`) muafiyet sağlamaz.

### K5 — Claude Code Bash ile kilitli teste yazamaz (Açık 8)
- `.claude/settings.json` içinde `Bash` için PreToolUse hook'u: `.claude/hooks/guard-bash.py`. Antigravity guard'ıyla aynı kuralı (`inspect_shell_command`) kullanır.
- Girdi okunamazsa veya `python3` yoksa işlem engellenir (fail-closed).

### K6 — Onay sayısı risk düzeyine göre zorlanır (Kart: Risk–kapı matrisi)
- `scripts/check_approvals.py` + `approval-gate.yml`: risk düzeyi base'deki sınıflandırıcıyla hesaplanır.
- Politika `.github/approval-policy.json`: düşük 1 onay; orta 1 onay `senior` grubundan; yüksek 2 farklı onaylayıcı, `architecture` ve `security` gruplarından birer kişi.
- Sayılmayanlar: PR yazarı, güncel head commit'inden önceki (eskimiş) onaylar, sonradan `CHANGES_REQUESTED` veren kişinin eski onayı.
- `risk:high` etiketini herkes koyabilir (düzey yükseltme). `risk-override:low|medium` etiketi yalnızca `maintainers` listesindeki biri koyduysa **ve** PR açıklamasında boş olmayan bir `Risk-Override-Reason:` satırı varsa geçerlidir.
- **Sınır:** `pull_request_review` olayında iş akışı tanımı PR'dan okunur (GitHub kısıtı). İş akışı dosyasını değiştiren PR zaten Yüksek risk ve CODEOWNERS incelemesine düşer.

### K7 — Statik analiz (Kart: CI kapıları)
- Yeni `static-analysis` job'u: `ruff` (hata sınıfı kurallar) ve repoda sabitlenmiş kurallarla `semgrep` (`.semgrep/python-security.yml`). Araç sürümleri sabittir; kural dosyası CODEOWNERS ve Yüksek risk korumasındadır.

### K8 — Köken beyanı doğrulanabilir hale gelir (B6; varsayılan kapalı)
- `--require-provenance`: her commit'te geçerli bir `Provenance:` trailer'ı zorunlu.
- Her zaman: `Co-Authored-By` satırında bir AI aracı varken `Provenance: human-authored` yazan commit **[KÖKEN ÇELİŞKİSİ]** ihlalidir.
- `--verify-signatures-via-api`: imza durumu GitHub API'den (`commit.verification.verified`) okunur; SSH/GPG anahtarlarının CI'da kurulmasına gerek kalmaz.
- İş akışında `ISE_REQUIRE_PROVENANCE` ve `ISE_REQUIRE_SIGNED_HIGH` anahtarları `"false"` ile başlar; lab sorumlusu geçiş süresinden sonra açar.

### K9 — D3 boş test commit'iyle karşılanamaz
- `check_commit_order.py`, ilk test commit'i olarak yalnızca test fonksiyonu (`def test_`) veya assert **ekleyen** commit'i kabul eder.

### K10 — Kapalı denetimler açılır
- `scheduled-audits.yml` `.github/workflows/` altında etkinleştirilir.

## Kapsam Dışı (Faz 2–3)
Gerçek agent görevleriyle pass^k, API tabanlı farklı aile eleştirmeni, managed settings dağıtımı, MCP manifest/D5, lisans taraması, maskeleme, OpenTelemetry, kırmızı-yeşil D3 kanıtı.

## Repo Ayarı (Lab sorumlusu yapar)
Ruleset → *Require status checks*: `Risk Düzeyine Göre Onay Kapısı` ve `Statik Analiz (ruff + semgrep)` eklenir.
