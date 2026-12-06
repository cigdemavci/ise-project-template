# Agent Destekli SDLC Güvence Çerçevesi — Mimari Görünüm

> Bu belge, *Agent Destekli SDLC — Mühendislik Muhakemesi ve Güvence Kılavuzu (v3.4)* ile bu şablon reposundaki uygulamayı mimari bir model olarak anlatır: katmanlar, servisler, olaylar, CI/CD görünümü ve dağıtık sistem görünümü.
> Dosya adları bu reponun Aralık 2026 durumuna göredir.

---

## 1. Temel ilke: güven sınırı

Çerçevedeki kontroller eşit değildir. Bir kısmı geliştiricinin makinesinde çalışır ve atlatılabilir. Bir kısmı GitHub'da çalışır ve bağlayıcıdır.

- **Yerel kontrol hızlıdır:** Hatayı erken gösterir ama güvenlik sınırı değildir.
- **CI bağlayıcıdır:** Birleştirme kararı yalnızca burada ve depo korumalarında verilir.
- **Doğrulayıcı, doğruladığı değişiklikten gelmez:** Kontrol kodu (kontrol düzlemi), denetlenen kodla (veri düzlemi) aynı PR'da değiştirilemez. Bkz. [Bölüm 6.1](#61-kontrol-düzlemi-ile-veri-düzlemi-ayrılmalı).

---

## 2. Katman modeli

### 2.1 Yedi katman

| # | Katman | Görevi | Bu repodaki karşılığı | Bağlayıcı mı? |
|---|---|---|---|---|
| 1 | **Bağlam** | Agent'a ne yapması gerektiğini söyler | `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `docs/templates/spec-template.md`, `docs/adr/` | Hayır, talimattır |
| 2 | **Yürütme ve izolasyon** | Agent'ın neye erişebileceğini sınırlar | `.claude/settings.json` (sandbox, izin kuralları), `.codex/config.toml`, onaylı MCP listesi | Kısmen; ağ sandbox'ı gerçek sınırdır, komut kalıbı yasakları kolaylıktır |
| 3 | **Yerel koruma** | Hatayı anında, geliştiricinin makinesinde yakalar | `.claude/hooks/protect-tests.sh`, `.agents/hooks/guard_pre_tool.py` | Hayır, atlatılabilir |
| 4 | **Köken** | Kimin, hangi araç ve modelle ne yaptığını kaydeder | `.githooks/prepare-commit-msg`, commit trailer'ları, PR'daki köken etiketi | Şu an beyan düzeyinde; imza doğrulaması isteğe bağlı |
| 5 | **Bağlayıcı doğrulama** | Değişikliği kanıtla sınar | `docs/ci/assurance-gates.yml` ve `scripts/` altındaki kapılar | **Evet** |
| 6 | **Karar ve yönetişim** | Kimin onay vereceğini ve neyin birleşeceğini belirler | `.github/CODEOWNERS`, ruleset ve bypass listesi, GSN şablonu, insan incelemesi, eleştirmen (yalnızca tavsiye) | **Evet** |
| 7 | **Ölçüm ve geri besleme** | Sistemin işleyip işlemediğini gösterir, bulguyu kurala çevirir | `docs/ci/scheduled-audits.yml`, `scripts/collect_sdlc_metrics.py`, `scripts/run_pass_k_eval.py`, `experiments/appendix_h/` | Geri besleme 1. katmana döner |

**Güven sınırı 4. ile 5. katman arasındadır.** 1–4. katmanlar geliştirici ortamındadır. 5–6. katmanlar güvenin dayandığı yerdir.

**Eksik katman: dağıtım ve operasyon.** Kılavuzun risk-kapı matrisindeki "Dağıtım" sütunu (feature flag, canary, rollback planı) ve Bölüm 7'deki operasyonel güvence argümanı bu katmana aittir. Şablonda karşılığı yoktur. Tam modelde 6. ile 7. katmanın arasına girer.

### 2.2 Beş katmanlı sade sürüm

| # | Katman | Kapsadığı |
|---|---|---|
| 1 | Bağlam | 1 |
| 2 | Sınırlama | 2 + 3 |
| 3 | Kanıt | 4 + 5 |
| 4 | Karar | 6 |
| 5 | Öğrenme | 7 |

### 2.3 Diyagram

```mermaid
flowchart TB
  subgraph LOCAL["Geliştirici ortamı (atlatılabilir)"]
    L1["1 · Bağlam<br/>AGENTS.md · spec · ADR"]
    L2["2 · Yürütme ve izolasyon<br/>sandbox · izinler · MCP listesi"]
    L3["3 · Yerel koruma<br/>PreToolUse hook'ları"]
    L4["4 · Köken<br/>trailer · imza"]
  end
  subgraph TRUST["GitHub (bağlayıcı)"]
    L5["5 · Bağlayıcı doğrulama<br/>CI kapıları"]
    L6["6 · Karar ve yönetişim<br/>CODEOWNERS · ruleset · GSN"]
  end
  L65["Dağıtım ve operasyon<br/>canary · rollback (şablonda yok)"]
  L7["7 · Ölçüm ve geri besleme<br/>sürüklenme · sınıflandırıcı denetimi · pass^k · Ek H"]

  L1 --> L2 --> L3 --> L4 -->|"güven sınırı"| L5 --> L6 --> L65 --> L7
  L7 -->|"kök neden kurala dönüşür"| L1
```

---

## 3. Servisler

Politika mimarisi terimleriyle:

- **PEP (Policy Enforcement Point):** Kararı uygulayan nokta.
- **PDP (Policy Decision Point):** Kararı veren nokta.

| Servis | Rolü | Katman | Dosya |
|---|---|---|---|
| Bağlam sağlayıcı | Kuralları agent'a iletir | 1 | `AGENTS.md` ve araç adaptörleri |
| Yürütme sınırlayıcı | Dosya, ağ ve komut erişimini sınırlar | 2 | `.claude/settings.json`, `.codex/config.toml` |
| Yerel PEP | Araç çağrısını keser | 3 | `.claude/hooks/protect-tests.sh`, `.agents/hooks/guard_pre_tool.py` |
| Köken yazıcı | Commit'e trailer ekler | 4 | `.githooks/prepare-commit-msg` |
| **Risk sınıflandırıcı (PDP)** | Hangi kapıların çalışacağına karar verir | 5 | `scripts/classify_risk.py` |
| Test kilidi doğrulayıcı | Kilitli test ve test zayıflatma (D1) | 5 | `scripts/check_test_lock.py` |
| Secret tarayıcı | Gömülü anahtar ve token | 5 | `scripts/scan_secret_content.py` |
| Bağımlılık doğrulayıcı | İzin listesi ve paket varlığı (slopsquatting) | 5 | `scripts/check_dependencies.py`, `.github/allowed-packages.txt` |
| Mutation koşucu | Diff tabanlı mutation testi (Sn2, D2) | 5 | `scripts/run_diff_mutation.py`, `docs/policy/excluded-mutants.md` |
| Sıra doğrulayıcı | Testler koddan önce mi (D3) | 5 | `scripts/check_commit_order.py` |
| Köken doğrulayıcı | Trailer, imza ve model ailesi (D4) | 5 | `scripts/verify_provenance_trailer.py` |
| Yüksek risk kapısı | Spec bağlantısı ve D1–D5 beyanı | 5 | `scripts/classify_risk.py --enforce-high-risk` |
| Onay yetkilisi | Kimin onaylayacağını belirler | 6 | `.github/CODEOWNERS`, ruleset |
| Eleştirmen | Farklı aileden inceleme (Sn4, yalnızca tavsiye) | 6 | `docs/ci/cross-family-critic.yml` (şablon) |
| Sürüklenme denetçisi | Kümülatif tetikleyici | 7 | `scripts/check_cumulative_drift.py` |
| Sınıflandırıcı denetçisi | Yanlış negatif örneklemi | 7 | `docs/ci/scheduled-audits.yml`, `docs/metrics/classifier-audit.csv` |
| Ölçüm ve deney | pass^k, Ek H, SDLC metrikleri | 7 | `scripts/run_pass_k_eval.py`, `scripts/analyze_appendix_h.py`, `scripts/collect_sdlc_metrics.py` |

**Merkezi karar noktası risk sınıflandırıcıdır.** Pipeline'ın şeklini o belirler: mutation testi orta ve yüksek riskte, commit sırası kontrolü yalnızca yüksek riskte çalışır. Bu yüzden kılavuz v3.4, sınıflandırıcının kendisinin de denetlenmesini ister.

---

## 4. Olaylar

Aşağıdaki olaylar bugün açıkça kaydedilmez. CI özetlerine ve git geçmişine dağılmıştır, metrikler git'ten yeniden kurulur. Olayların açıkça kaydedilmesi bir geliştirme önerisidir (bkz. [Bölüm 7](#7-yol-haritası)).

### 4.1 Olay kataloğu

| Aşama | Olay | Üreten | Sonuç |
|---|---|---|---|
| Agent | `ToolCallRequested` | Agent | Yerel PEP'i tetikler |
| Agent | `ToolCallAllowed` / `ToolCallDenied` | Yerel PEP | Hızlı geri bildirim |
| Agent | `ContextCleared`, `PlanApproved` | Geliştirici | Bağlam hijyeni, önce-plan |
| Commit | `CommitCreated` | Git | Trailer'larla köken kaydı |
| Commit | `CommitSigned` | gitsign / GPG | İmzalı köken |
| PR | `PROpened`, `PRSynchronized`, `PRBodyEdited` | GitHub | CI'ı tetikler |
| PR | `RiskClassified(düzey)` | Risk sınıflandırıcı | Çalışacak kapıları belirler |
| PR | `GatePassed` / `GateFailed` | Her kapı | Zorunlu kontrol sonucu |
| PR | `DefeaterRefuted(Dn)` | Kapı veya insan | GSN argümanını günceller |
| PR | `CriticFindingPosted` | Eleştirmen | Yardımcı kanıt (Sn4) |
| PR | `CodeOwnerApproved` | İnsan | Onay |
| PR | `BypassMerged` | Lab sorumlusu | Kilitli test değişikliği |
| PR | `PRMerged` | GitHub | Dağıtıma geçiş |
| Dağıtım | `CanaryStarted` → `ThresholdBreached` → `RollbackTriggered` | CD | Operasyonel argüman (şablonda yok) |
| Operasyon | `IncidentOpened` → `RootCauseFound` → `RuleAdded` | Ekip | Döngüyü 1. katmana kapatır |
| Zamanlanmış | `DriftThresholdExceeded` → `ArchReviewRequested` | Sürüklenme denetçisi | Mimari inceleme |
| Zamanlanmış | `ClassifierAuditSampled` → `MisclassificationRecorded` | Sınıflandırıcı denetçisi | Yanlış negatif oranı |
| Model | `ModelUpdateProposed` → `PassKEvalRun` → `ModelPromoted` / `ModelRejected` | Eval koşucu | Model güncelleme kararı |

### 4.2 Bir PR'ın olay akışı

```mermaid
sequenceDiagram
  participant A as Agent
  participant H as Yerel PEP (hook)
  participant G as Git
  participant CI as CI kapıları
  participant R as Risk sınıflandırıcı
  participant O as Onay (CODEOWNERS)
  participant M as Ölçüm

  A->>H: ToolCallRequested
  H-->>A: ToolCallAllowed / ToolCallDenied
  A->>G: CommitCreated (trailer)
  G->>CI: PROpened / PRSynchronized
  CI->>R: diff
  R-->>CI: RiskClassified(düzey)
  CI->>CI: kapılar (riske göre)
  CI-->>O: GatePassed / GateFailed
  O->>G: CodeOwnerApproved → PRMerged
  G->>M: PRMerged (metrik)
  M-->>A: RuleAdded (AGENTS.md / spec / CI)
```

---

## 5. CI/CD görünümü

### 5.1 Riske göre şekil değiştiren pipeline

```mermaid
flowchart LR
  pre["Yerel hook"] --> commit["Commit + köken"]
  commit --> classify{"Risk sınıflandırma"}
  classify -->|Düşük| gl["Deterministik CI<br/>test kilidi · secret · bağımlılık · köken"]
  classify -->|Orta| gm["+ diff mutation testi"]
  classify -->|Yüksek| gh["+ commit sırası (D3)<br/>+ spec ve GSN beyanı"]
  gl --> al["1 inceleme"]
  gm --> am["1 kıdemli onay"]
  gh --> ah["2 onay: mimari + güvenlik"]
  al --> dl["Standart merge"]
  am --> dm["Feature flag + canary"]
  ah --> dh["Canary + rollback planı"]
  dl --> mon["İzleme"]
  dm --> mon
  dh --> mon
  mon --> rule["Kök neden kurala dönüşür"]
```

Dağıtım kolu (feature flag, canary, rollback) kılavuzda tanımlıdır, bu şablonda uygulanmamıştır.

### 5.2 Gözlemler

1. **Kontrol kodu PR'dan çalışıyor.** Kapı betikleri PR'ın kendi kodundan çalıştırılıyor. Bir PR, kendi doğrulayıcısını değiştirebilir. CODEOWNERS'a yol eklemek bunu hafifletir ama kalıcı çözüm değildir. Kalıcı çözüm, betikleri hedef daldan (base SHA) ya da ayrı bir merkezi repodan, sürümü sabitlenmiş bir reusable workflow ile çalıştırmaktır. Böylece bütün öğrenci repoları aynı kontrol setini paylaşır ve şablon kopyaları zamanla ayrışmaz.
2. **Bütün kapılar tek job'da.** Her kapı ayrı job ve ayrı zorunlu kontrol olursa üç şey kazanılır: paralel çalışma, PR ekranında hangi kapının düştüğünün görünmesi, ve kapı başına metrik.
3. **CD yarısı yok.** Riske göre dağıtım ve operasyonel güvence argümanı, kılavuzda olup şablonda olmayan en büyük parçadır.
4. **DORA metrikleri köken etiketine göre ayrıştırılabilir.** Kılavuz Bölüm 6'nın istediği budur. `collect_sdlc_metrics.py` bunun için başlangıç noktasıdır.

---

## 6. Dağıtık sistem görünümü

| Dağıtık sistem kavramı | Çerçevedeki karşılığı |
|---|---|
| Ortak günlük (replicated log) | Git; commit'ler olaylardır |
| Doğrulayıcı düğümler | CI kapıları |
| Uzlaşma kararı | Merge |
| Giriş kontrolü (admission control) | Branch protection / ruleset |
| Çoğunluk kuralı (quorum) | Yüksek riskte iki onay |
| Bizans hatası yapabilen düğüm | Prompt injection'a uğramış agent |
| Ortak mod hatası | Aynı model ailesinden üretici ve eleştirmen (Knight ve Leveson, 1986) |
| N-sürüm programlama / çeşitlilik | Farklı aileden eleştirmen (Ek H) |
| Yapılandırma sürüm tutarlılığı | `Context-Ref` ile AGENTS.md sürümünün sabitlenmesi; D5 (MCP şeması) |
| Anti-entropi | Zamanlanmış denetimler: beyan edilen durum ile gerçek durumun düzenli karşılaştırılması |
| Geri basınç / devre kesici | Adım, süre ve token bütçesi |
| Event sourcing | Metriklerin git geçmişinden yeniden kurulması |
| Dağıtık izleme (tracing) | Spec-Ref ile agent adımından üretimdeki davranışa kadar iz |

### 6.1 Kontrol düzlemi ile veri düzlemi ayrılmalı

Bu turlarda bulunan hataların çoğu aynı kökten geliyor: denetleyen kod, denetlenen kodla aynı yerde ve aynı PR'da değişebiliyor. Dağıtık sistemlerde kontrol düzlemi veri düzleminden ayrılır. Bu çerçevede de doğrulayıcı, doğruladığı değişiklikten gelmemelidir.

### 6.2 Güvenlik (safety) ve canlılık (liveness)

"Hata durumunda engelle" ilkesi bu ikisi arasında bir seçimdir:

- **Canlılık hatası:** Sistem güvenli ama çalışmıyor. Örnek: Mac'teki `realpath -m` sorunu yüzünden her düzenlemenin engellenmesi.
- **Güvenlik hatası:** Sistem çalışıyor ama koruyamıyor. Örnek: Zincirleme komutla (`… && rm -rf tests/contract`) yerel korumanın aşılması.

Her kapı için hangi tarafın seçildiği açıkça yazılmalıdır.

### 6.3 Sıralama nedenselliğe dayanmalı

D3 ("testler koddan önce yazıldı") bir sıralama iddiasıdır. Commit zaman damgaları değiştirilebilir. `check_commit_order.py` şu an `git log --reverse` kullanıyor; bu varsayılan olarak tarih sırasını izler. Sıranın commit ağacındaki ata-torun ilişkisinden çıkarılması için `--topo-order` eklenmesi önerilir.

---

## 7. Yol haritası

| Öncelik | Öneri | Katman |
|---|---|---|
| 1 | Kontrol düzlemini ayırmak: kapı betiklerini base SHA'dan veya merkezi bir reusable workflow'dan çalıştırmak | 5, 6 |
| 2 | Her kapıyı ayrı job ve ayrı zorunlu kontrol yapmak | 5 |
| 3 | Olay günlüğü: her olayı Spec-Ref ile ilişkilendirip yalnızca ekleme yapılabilen bir kayda yazmak | 7 |
| 4 | Kapı etkinliği metriği: her kapının ne sıklıkla düştüğü ve düştüğünde ne sıklıkla gerçek bir sorun yakaladığı | 7 |
| 5 | Dağıtım ve operasyon katmanı: riske göre dağıtım ve operasyonel güvence argümanı | Dağıtım |
| 6 | Kökenin harness tarafından yazılması ve imza doğrulamasının zorunlu olması | 4 |

---

## 8. Konumlandırma

- **SLSA**, derleme sürecinin bütünlüğünü ve kökenini güvenceye alır.
- **Policy-as-code araçları (ör. Open Policy Agent)**, politika kararlarını kodla ifade eder.
- **Bu çerçeve**, agent'ın ürettiği değişikliğin anlamsal doğruluğunu güvenceye alır. Bunu riske göre şekil değiştiren bir pipeline ve kanıta dayalı bir argümanla (GSN ve defeater'lar) yapar.

Karmaşıklık uyarısı: Yedi katman ve on beş kadar servis, küçük projeler için ağır olabilir. Çerçevenin kendisi de ölçülmeli. Hiç düşmeyen ya da sürekli yanlış alarm veren kapılar çıkarılmalı. Bu, kılavuzun "ölçmeden kalıcı hale getirme" ilkesinin çerçevenin kendisine uygulanmasıdır.
