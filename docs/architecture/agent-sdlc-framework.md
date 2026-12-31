# Agent Destekli SDLC Güvence Çerçevesi — Mimari Görünüm

> Bu belge, *Agent Destekli SDLC — Mühendislik Muhakemesi ve Güvence Kılavuzu (v3.4)* ile bu şablon reposundaki uygulamayı mimari bir model olarak anlatır: katmanlar, servisler, olaylar, CI/CD görünümü ve dağıtık sistem görünümü.
> Dosya adları ve durum bilgileri bu reponun 31 Aralık 2026 tarihli `main` dalına (`34f3c3c`) göredir. İlk sürüm 6 Aralık 2026'da yazıldı; o tarihten sonra kapanan maddeler [Bölüm 7](#7-yol-haritası)'de "Durum" sütununda gösterilir.

---


## UML — Türkçe / English

### Türkçe

Kesikli oklar CI bileşeninin kullandığı doğrulama bileşenlerine yönelir. Aktivite görünümü insan incelemeli PR yolunu ve düzeltme döngülerini gösterir.

![Bileşen diyagramı](https://raw.githubusercontent.com/cigdemavci/ise-lab-handbook/main/docs/uml/component.tr.svg)

[Bileşen diyagramı · PlantUML](https://github.com/cigdemavci/ise-lab-handbook/blob/main/docs/uml/component.tr.puml)

![Aktivite diyagramı](https://raw.githubusercontent.com/cigdemavci/ise-lab-handbook/main/docs/uml/activity.tr.svg)

[Aktivite diyagramı · PlantUML](https://github.com/cigdemavci/ise-lab-handbook/blob/main/docs/uml/activity.tr.puml)

### English

Dashed arrows point from the CI component to the verification components it uses. The activity view follows a human-reviewed pull request, including revision loops.

![Component diagram](https://raw.githubusercontent.com/cigdemavci/ise-lab-handbook/main/docs/uml/component.en.svg)

[Component diagram · PlantUML](https://github.com/cigdemavci/ise-lab-handbook/blob/main/docs/uml/component.en.puml)

![Activity diagram](https://raw.githubusercontent.com/cigdemavci/ise-lab-handbook/main/docs/uml/activity.en.svg)

[Activity diagram · PlantUML](https://github.com/cigdemavci/ise-lab-handbook/blob/main/docs/uml/activity.en.puml)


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
| 2 | **Yürütme ve izolasyon** | Agent'ın neye erişebileceğini sınırlar | `.claude/settings.json` (sandbox, izin kuralları), `.codex/config.toml`, onaylı MCP listesi (`docs/policy/approved-mcp-servers.json`) | Kısmen; ağ sandbox'ı gerçek sınırdır, komut kalıbı yasakları kolaylıktır |
| 3 | **Yerel koruma** | Hatayı anında, geliştiricinin makinesinde yakalar | `.claude/hooks/protect-tests.sh`, `.agents/hooks/guard_pre_tool.py`, `.cursor/hooks.json`, `.github/hooks/pre-tool-use.json` (Copilot) | Hayır, atlatılabilir |
| 4 | **Köken** | Kimin, hangi araç ve modelle ne yaptığını kaydeder | `.githooks/prepare-commit-msg`, commit trailer'ları, PR'daki köken etiketi | Trailer'ın varlığı CI'da zorunlu; içeriği hâlâ beyan. Yüksek riskte imza doğrulaması açılabilir ama varsayılan kapalı |
| 5 | **Bağlayıcı doğrulama** | Değişikliği kanıtla sınar | `.github/workflows/assurance-gates.yml`, `.github/workflows/reusable-assurance-gates.yml` ve `scripts/` altındaki kapılar (PR'da base commit'ten çalışır) | **Evet** |
| 6 | **Karar ve yönetişim** | Kimin onay vereceğini ve neyin birleşeceğini belirler | `.github/CODEOWNERS`, ruleset ve bypass listesi (`docs/ci/org-ruleset-main.json`), riske göre onay kapısı (`.github/workflows/approval-gate.yml`, `.github/approval-policy.json`), kurulum kontrolü (`.github/workflows/setup-check.yml`), GSN şablonu, insan incelemesi, eleştirmen (yalnızca tavsiye) | **Evet** |
| 7 | **Ölçüm ve geri besleme** | Sistemin işleyip işlemediğini gösterir, bulguyu kurala çevirir | `.github/workflows/scheduled-audits.yml`, `scripts/collect_sdlc_metrics.py`, `scripts/run_pass_k_eval.py`, `experiments/appendix_h/` | Geri besleme 1. katmana döner |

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
| İzole kilitli test koşucu | Kilitli testleri base commit'teki hâlleriyle, PR'ın test yardımcılarından yalıtılmış olarak çalıştırır (D1) | 5 | `scripts/run_locked_tests_isolated.py` |
| Secret tarayıcı | Gömülü anahtar ve token | 5 | `scripts/scan_secret_content.py`, Gitleaks |
| Bağımlılık doğrulayıcı | İzin listesi ve paket varlığı (slopsquatting), bilinen açıklar | 5 | `scripts/check_dependencies.py`, `.github/allowed-packages.txt`, OSV-Scanner |
| MCP şema kilidi | Onaylı MCP sunucuları ve şema özeti (D5) | 5 | `scripts/check_mcp_schema_lock.py`, `docs/policy/approved-mcp-servers.json` |
| Statik analiz | ruff ve Semgrep | 5 | `.semgrep/`, `assurance-gates.yml` içindeki ayrı job |
| Mutation koşucu | Diff tabanlı mutation testi (Sn2, D2) | 5 | `scripts/run_diff_mutation.py`, `docs/policy/excluded-mutants.md` |
| Sıra doğrulayıcı | Testler koddan önce mi (D3) | 5 | `scripts/check_commit_order.py` |
| Köken doğrulayıcı | Trailer, imza ve model ailesi (D4) | 5 | `scripts/verify_provenance_trailer.py` |
| Yüksek risk kapısı | Spec bağlantısı ve D1–D5 beyanı | 5 | `scripts/classify_risk.py --enforce-high-risk` |
| Onay yetkilisi | Kimin onaylayacağını belirler | 6 | `.github/CODEOWNERS`, ruleset |
| **Onay kapısı (PDP + PEP)** | Risk düzeyine göre onay sayısını ve onaylayan grubunu denetler (düşük: 1, orta: kıdemli, yüksek: mimari + güvenlik) | 6 | `scripts/check_approvals.py`, `.github/approval-policy.json`, `.github/workflows/approval-gate.yml` |
| Kurulum denetçisi | Dal koruması, zorunlu kontrol ve CODEOWNERS gerçekten açık mı | 6 | `scripts/check_setup.py`, `.github/workflows/setup-check.yml` |
| Eleştirmen | Farklı aileden inceleme (Sn4, yalnızca tavsiye) | 6 | `docs/ci/cross-family-critic.yml` (şablon) |
| Sürüklenme denetçisi | Kümülatif tetikleyici | 7 | `scripts/check_cumulative_drift.py`, `.github/workflows/scheduled-audits.yml` |
| Sınıflandırıcı denetçisi | Düşük riskli PR'lardan rastgele örneklemle yanlış negatif denetimi | 7 | `.github/workflows/scheduled-audits.yml`, `docs/metrics/classifier-audit.csv` |
| Ölçüm ve deney | pass^k, Ek H, SDLC metrikleri (`evals/baseline_report.json` gerçek LLM ölçümü değil, kurulum doğrulamasıdır) | 7 | `scripts/run_pass_k_eval.py`, `scripts/analyze_appendix_h.py`, `scripts/collect_sdlc_metrics.py` |

**Merkezi karar noktası risk sınıflandırıcıdır.** Pipeline'ın şeklini o belirler: mutation testi orta ve yüksek riskte, commit sırası kontrolü yalnızca yüksek riskte çalışır. Onay kapısı da onay sayısını aynı sınıflandırıcının sonucuna göre belirler; yani sınıflandırıcı hem kanıtın hem kararın şeklini belirliyor. Bu yüzden kılavuz v3.4, sınıflandırıcının kendisinin de denetlenmesini ister.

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

> İlk sürümdeki dört gözlemin durumu aşağıda her maddenin başında belirtilmiştir.

1. **[Kapandı] Kontrol kodu PR'dan çalışıyordu.** İlk sürümde kapı betikleri PR'ın kendi kodundan çalışıyordu; bir PR kendi doğrulayıcısını değiştirebiliyordu. Şimdi:
   - `assurance-gates.yml` ve `approval-gate.yml`, doğrulayıcıları PR'ın base commit'inden ayrı bir çalışma ağacına (`git worktree add … $BASE_SHA`) çıkarıp oradan çalıştırıyor.
   - `reusable-assurance-gates.yml`, öğrenci repolarının çağırabileceği bir reusable workflow. Betikleri `control_plane_repo` ve `control_plane_ref` girdileriyle merkezi repodan alıyor.
   - `scripts/`, `docs/policy/`, `docs/ci/`, `.codex/`, `.githooks/` artık CODEOWNERS altında.
   - **Açık kalan:** `control_plane_ref` varsayılanı `main`. Sürüm etiketi ya da commit SHA ile sabitlenmezse merkezi repodaki her değişiklik bütün projelere anında yansır. Projelerin `@v1` gibi bir etiket kullanması önerilir.
2. **[Kısmen] Bütün kapılar tek job'da.** Statik analiz (ruff + Semgrep), onay kapısı ve kurulum kontrolü artık ayrı job veya ayrı workflow. Risk sınıflandırma, test kilidi, mutation, bağımlılık, köken ve commit sırası kapıları ise hâlâ tek job (`Deterministik CI, Risk Sınıflandırma ve Test Kilidi`) içinde ve tek bir `FAILED` toplayıcısıyla sonuçlanıyor. Bu yüzden PR ekranında hangi kapının düştüğü yalnızca job özetinden okunabiliyor. Örneğin Aralık 2026'daki açık PR'ların çoğu yalnızca köken trailer'ı eksik olduğu için kırmızı; bu da ekranda "Deterministik CI" olarak görünüyor.
3. **[Açık] CD yarısı yok.** Riske göre dağıtım ve operasyonel güvence argümanı, kılavuzda olup şablonda olmayan en büyük parçadır.
4. **[Açık] DORA metrikleri köken etiketine göre ayrıştırılabilir.** Kılavuz Bölüm 6'nın istediği budur. `collect_sdlc_metrics.py` bunun için başlangıç noktasıdır.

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

İlk incelemelerde bulunan hataların çoğu aynı kökten geliyordu: denetleyen kod, denetlenen kodla aynı yerde ve aynı PR'da değişebiliyordu. Dağıtık sistemlerde kontrol düzlemi veri düzleminden ayrılır. Bu çerçevede de doğrulayıcı, doğruladığı değişiklikten gelmemelidir.

**Durum (31 Aralık 2026):** Ayrım uygulandı. PR'da doğrulayıcılar base commit'ten ya da merkezi repodan çalışıyor (bkz. [5.2](#52-gözlemler), madde 1). Kalan zayıflık yönetişim tarafında: kontrol düzlemi hâlâ aynı repoda duruyor ve onu değiştirme yetkisi tek kişide (CODEOWNERS'taki tek sahip). Kontrol düzlemi ayrı bir repoya taşınırsa ve değişiklikleri ikinci bir kişinin onayına bağlanırsa bu da kapanır.

### 6.2 Güvenlik (safety) ve canlılık (liveness)

"Hata durumunda engelle" ilkesi bu ikisi arasında bir seçimdir:

- **Canlılık hatası:** Sistem güvenli ama çalışmıyor. Örnek: Mac'teki `realpath -m` sorunu yüzünden her düzenlemenin engellenmesi (düzeltildi: önce `python3` ile yol normalleştirme).
- **Güvenlik hatası:** Sistem çalışıyor ama koruyamıyor. Örnek: Zincirleme komutla (`… && rm -rf tests/contract`) yerel korumanın aşılması (düzeltildi: zincir, boru ve alt kabuk içeren komutlar artık izin listesine alınmıyor).

Aralık 2026'daki açık PR'lar canlılık tarafından bir örnek daha veriyor: köken trailer'ı zorunlu olduktan sonra, trailer sözleşmesini bilmeyen başka bir agent'ın açtığı PR'ların hepsi kırmızıya düştü. Kapı doğru çalışıyor, ama sözleşme yalnızca bu repodaki hook'ta ve dokümanda yazılı olduğu için her yeni araç aynı hataya düşüyor.

Her kapı için hangi tarafın seçildiği açıkça yazılmalıdır.

### 6.3 Sıralama nedenselliğe dayanmalı

D3 ("testler koddan önce yazıldı") bir sıralama iddiasıdır. Commit zaman damgaları değiştirilebilir. İlk sürümde `check_commit_order.py` yalnızca `git log --reverse` kullanıyordu; bu, tarih sırasını izler. Şimdi `--topo-order --reverse` kullanıyor: sıra commit ağacındaki ata-torun ilişkisinden çıkarılıyor, sahte zaman damgası sırayı değiştiremiyor.

Kalan sınır: Topolojik sıra yalnızca commit'lerin hangi sırayla *kaydedildiğini* kanıtlar, testlerin gerçekten spec'ten ve koddan bağımsız yazıldığını kanıtlamaz. Bir agent kodu önce yazıp, sonra testi ve kodu iki ayrı commit'e bölebilir. D3'ün bu yönü hâlâ insan incelemesine ve ayrı oturum kuralına dayanıyor.

---

## 7. Yol haritası

| Öncelik | Öneri | Katman | Durum (31 Aralık 2026) |
|---|---|---|---|
| 1 | Kontrol düzlemini ayırmak: kapı betiklerini base SHA'dan veya merkezi bir reusable workflow'dan çalıştırmak | 5, 6 | **Kapandı.** Base commit'ten çalışma ve `reusable-assurance-gates.yml`. Açık: `control_plane_ref` varsayılanı `main`; sürüm sabitleme önerilir |
| 2 | Her kapıyı ayrı job ve ayrı zorunlu kontrol yapmak | 5 | **Kısmen.** Statik analiz, onay ve kurulum kontrolü ayrı; çekirdek kapılar hâlâ tek job |
| 3 | Olay günlüğü: her olayı Spec-Ref ile ilişkilendirip yalnızca ekleme yapılabilen bir kayda yazmak | 7 | **Açık.** CI çıktısı artifact olarak saklanıyor (risk sınıflandırma JSON'u); ayrı bir olay kaydı yok. İlgili: issue #19 |
| 4 | Kapı etkinliği metriği: her kapının ne sıklıkla düştüğü ve düştüğünde ne sıklıkla gerçek bir sorun yakaladığı | 7 | **Açık.** 2. madde tamamlanmadan kapı başına sayım zor. İlgili: Aşama 4 |
| 5 | Dağıtım ve operasyon katmanı: riske göre dağıtım ve operasyonel güvence argümanı | Dağıtım | **Açık.** İlgili: PR #28 (taslak) |
| 6 | Kökenin harness tarafından yazılması ve imza doğrulamasının zorunlu olması | 4 | **Kısmen.** Trailer'ın varlığı zorunlu; imza doğrulaması seçenek olarak var (`require_signed_commits`, `ISE_REQUIRE_SIGNED_HIGH`) ama varsayılan kapalı. Trailer'ı harness değil, geliştiricinin ortam değişkeni yazıyor. İlgili: issue #16, #23 |
| 7 | *(Yeni)* Köken sözleşmesini araçtan bağımsız hâle getirmek: trailer'ı her agent'ın kendi yapılandırmasına eklemek ya da eksik trailer'ı PR açıklamasından tamamlamaya izin veren açık bir yol tanımlamak | 4 | **Açık.** Gerekçe: 6.2'deki canlılık örneği |
| 8 | *(Yeni)* Riske göre onay kapısının tek insanlı labda çalışabilmesi | 6 | **Açık.** `approval-policy.json`'da üç grup da aynı kişi; yüksek risk iki farklı kişi istediği için yalnızca bypass ile birleşebiliyor. İlgili: PR #13 (SPEC-003 tek insan kipi), issue #21 |

---

## 8. Konumlandırma

- **SLSA**, derleme sürecinin bütünlüğünü ve kökenini güvenceye alır.
- **Policy-as-code araçları (ör. Open Policy Agent)**, politika kararlarını kodla ifade eder.
- **Bu çerçeve**, agent'ın ürettiği değişikliğin anlamsal doğruluğunu güvenceye alır. Bunu riske göre şekil değiştiren bir pipeline ve kanıta dayalı bir argümanla (GSN ve defeater'lar) yapar.

Karmaşıklık uyarısı: Yedi katman ve on beş kadar servis, küçük projeler için ağır olabilir. Çerçevenin kendisi de ölçülmeli. Hiç düşmeyen ya da sürekli yanlış alarm veren kapılar çıkarılmalı. Bu, kılavuzun "ölçmeden kalıcı hale getirme" ilkesinin çerçevenin kendisine uygulanmasıdır.

---

## 9. Literatürle ilişki

Çerçevenin her katmanı literatürde var olan bir fikre dayanıyor. Aşağıdaki tablo hangi parçanın nereden geldiğini gösterir. Köşeli parantezdeki numaralar 11. bölümdeki kaynaklara karşılık gelir.

| Çerçevedeki parça | Dayandığı çalışma | Not |
|---|---|---|
| Güven sınırı, "hata durumunda engelle" | Saltzer ve Schroeder [1]: *fail-safe defaults*, *complete mediation* | Yerel hook'lar tam aracılık sağlamaz; bu yüzden bağlayıcı karar CI'da |
| PEP/PDP ayrımı | NIST SP 800-207 Zero Trust [2] | Hook ve CI = PEP, risk sınıflandırıcı ve politika = PDP |
| Agent araç çağrısını çalışma anında kısıtlama | Progent [3], AgentSpec [4], CaMeL [5] | Bu çalışmalar tek bir agent oturumunu korur; çerçeve ise oturum dışındaki SDLC kapılarına odaklanır |
| Prompt injection tehdidi (durdurma kriteri 4) | Greshake vd. [6], CaMeL [5] | CaMeL'in güvenilir/güvenilmez veri ayrımı kılavuzdaki "güvenilmeyen girdi okunan oturumda yazma yetkisi" kuralının biçimsel karşılığı |
| GSN ile güvence argümanı | Kelly ve Weaver [7], GSN Standardı v3 [8] | |
| Defeater'lar (D1–D5) | Assurance 2.0 [9], [10] | Çerçeve defeater'ları otomatik kapılara bağlıyor; Assurance 2.0 bunu insan değerlendirmesi olarak tarif eder |
| Yapay zekâ sistemleri için güvence argümanı | Clymer vd. [11], AMLAS [12] | Bu çalışmalar modelin kendisinin güvenliğini argümanlar; çerçeve modelin ürettiği kodu argümanlar |
| Bağımsız doğrulama, model çeşitliliği | Knight ve Leveson [13], Kim vd. [14] | [14], farklı sağlayıcıların modellerinde bile hataların güçlü biçimde korelasyonlu olduğunu gösteriyor. Bu, "farklı model ailesi = çeşitlilik, bağımsızlık değil" ayrımını destekliyor |
| Aynı model ile inceleme yalnızca yardımcı kanıt | Panickssery vd. [15], Zheng vd. [16] | Değerlendirici modeller kendi çıktılarını tanıyıp kayırıyor |
| Mutation testi kapısı | Jia ve Harman [17], Petrović vd. [18], Foster vd. [19] | Google ve Meta mutation testini diff'e sınırlı ve endüstriyel ölçekte uyguluyor; [19] eşdeğer mutantları LLM ile ayıklıyor (D2 ile doğrudan ilgili) |
| Kilitli testler, test zayıflatma yasağı | ImpossibleBench [20] | Agent'lar spec ile test çeliştiğinde testi "aşma" eğiliminde; kilitli test dizinlerinin ampirik gerekçesi |
| pass@k ve pass^k | Chen vd. [21], Yao vd. τ-bench [22] | |
| Slopsquatting kapısı | Spracklen vd. [23] | |
| Köken (provenance) ve imza | in-toto [24], Sigstore [25], SLSA [26] | |
| Agent'lı PR'ların ampirik durumu | AIDev [27], [28] | AIDev, Claude Code PR'larını `Co-Authored-By: Claude` satırından tespit ediyor. Bu, köken trailer'larının araştırmada sinyal olarak kullanıldığını ama geliştirici beyanı olduğunu gösteriyor |
| Agentic SE'nin kavramsal çerçevesi | Hassan vd. SASE [29] | |
| Risk temelli test ve süreç | Felderer ve Schieferdecker [30] | Risk matrisi bu taksonominin agent bağlamına uyarlaması |
| Sistem teorisi temelli güvenlik | Leveson STAMP [31] | Kontrol döngüsü ve "kontrol eden kontrol edilenden ayrı" fikri (6.1) |
| Nedensel sıralama (6.3) | Lamport [32] | |
| Safety / liveness (6.2) | Alpern ve Schneider [33] | |
| Bizans hatası yapan agent | Lamport, Shostak ve Pease [34] | |
| Anti-entropi (zamanlanmış denetim) | Demers vd. [35] | |
| Event sourcing | Fowler [36] | |
| CI/CD, ölçüm | Humble ve Farley [37], Forsgren vd. [38], Beyer vd. SRE [39] | |

---

## 10. Literatürden farklılaşma: kısa not

**Ne farklı?** Literatürdeki çalışmalar üç ayrı adada duruyor:

1. **Agent çalışma anı güvenliği** (Progent, AgentSpec, CaMeL): tek bir oturumda hangi aracın çağrılabileceğini kısıtlar.
2. **Tedarik zinciri bütünlüğü** (SLSA, in-toto, Sigstore): yapının kimden ve nasıl geldiğini kanıtlar, kodun doğru olup olmadığını söylemez.
3. **Güvence argümanları** (GSN, Assurance 2.0, AI safety case'leri): elle hazırlanan, genelde sertifikasyon için yazılan belgelerdir.

Bu çerçeve üçünü tek bir PR yaşam döngüsünde birleştiriyor. Defeater'ları çalıştırılabilir kapılara bağlıyor, kapı sıkılığını riske göre değiştiriyor ve korelasyonlu hata bulgusunu (Knight ve Leveson, Kim vd.) "bağlam bağımsızlığı / model çeşitliliği" ayrımıyla süreç kuralına dönüştürüyor. Bildiğim kadarıyla bu birleşimi bir uygulama şablonuyla birlikte sunan bir çalışma yok.

**Avantajlar**

- **Uygulanabilir:** Kavramlar çalışan betiklere ve CI kapılarına dönüştürülmüş; okuyan kişi doğrudan kopyalayabilir.
- **Araçtan bağımsız:** Aynı politika Claude Code, Codex, Antigravity, Cursor ve Copilot için ayrı ayrı uygulanmış.
- **Kanıta dayalı:** Her kapının bir defeater'a veya ampirik bulguya bağlanması, "neden bu kontrol var?" sorusuna cevap veriyor.
- **Orantılı:** Düşük riskli değişikliklere ağır süreç yüklemiyor.
- **Dürüst sınırlar:** CLAUDE.md'nin talimat olduğu, aynı modelle incelemenin yardımcı kanıt olduğu, trailer'ın beyan olduğu açıkça yazılı.

**Dezavantajlar**

- **Ampirik doğrulama yok:** Kapıların gerçekten hata yakaladığına dair ölçüm henüz yok; Ek H verisi sentetik. Literatürdeki çalışmalar (ImpossibleBench, AIDev, Meta ACH) büyük veriyle ölçüm yapıyor.
- **Biçimsel garanti yok:** CaMeL veya Progent'ten farklı olarak, sağlanan güvenlik bir ispatla değil kapıların toplamıyla elde ediliyor. Kontrol düzlemi artık PR'dan ayrı çalışıyor, ama onu değiştirme yetkisi tek kişide (6.1).
- **Risk sınıflandırıcı sezgisel:** Yol ve anahtar kelime temelli. Felderer'in taksonomisindeki olasılık ve etki tahminleri yok.
- **Köken zayıf:** Trailer'lar geliştirici beyanı. in-toto/SLSA düzeyinde imzalı bir zincir değil.
- **Maliyet ve sürtünme:** Yedi katman küçük ekipler için ağır. Sürtünmenin geliştirici davranışına etkisi ölçülmedi.
- **Güncellik riski:** Agent araçlarının yapılandırma şemaları hızlı değişiyor; araç özel kısım sık bakım istiyor.

**Önerilen araştırma sorusu:** "Riske uyarlanmış kapılar, agent'lı PR'larda geri dönüşü (revert) ve üretim hatasını, kapısız bir taban çizgisine göre ne kadar azaltıyor?" AIDev veri seti ve ImpossibleBench bu sorunun karşılaştırma tabanı olabilir.

---

## 11. Kaynaklar

1. J. H. Saltzer, M. D. Schroeder. "The Protection of Information in Computer Systems." *Proceedings of the IEEE*, 63(9), 1975.
2. S. Rose, O. Borchert, S. Mitchell, S. Connelly. *Zero Trust Architecture.* NIST SP 800-207, 2020.
3. T. Shi vd. "Progent: Programmable Privilege Control for LLM Agents." arXiv:2504.11703, 2025.
4. H. Wang, C. M. Poskitt, J. Sun. "AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents." arXiv:2503.18666, 2025 (ICSE 2026).
5. E. Debenedetti vd. "Defeating Prompt Injections by Design." arXiv:2503.18813, 2025.
6. K. Greshake vd. "Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection." *AISec Workshop*, 2023.
7. T. Kelly, R. Weaver. "The Goal Structuring Notation – A Safety Argument Notation." *DSN Workshop on Assurance Cases*, 2004.
8. Assurance Case Working Group. *Goal Structuring Notation Community Standard, Version 3.* SCSC-141C, 2021.
9. R. Bloomfield, J. Rushby. "Assurance 2.0: A Manifesto." arXiv:2004.10474, 2020.
10. R. Bloomfield, K. Netkachova, J. Rushby. "Defeaters and Eliminative Argumentation in Assurance 2.0." arXiv:2405.15800, 2024.
11. J. Clymer, N. Gabrieli, D. Krueger, T. Larsen. "Safety Cases: How to Justify the Safety of Advanced AI Systems." arXiv:2403.10462, 2024.
12. R. Hawkins vd. "Guidance on the Assurance of Machine Learning in Autonomous Systems (AMLAS)." arXiv:2102.01564, 2021.
13. J. C. Knight, N. G. Leveson. "An Experimental Evaluation of the Assumption of Independence in Multiversion Programming." *IEEE TSE*, SE-12(1), 1986.
14. E. Kim, A. Garg, K. Peng, N. Garg. "Correlated Errors in Large Language Models." *ICML 2025*, PMLR 267. arXiv:2506.07962.
15. A. Panickssery, S. R. Bowman, S. Feng. "LLM Evaluators Recognize and Favor Their Own Generations." *NeurIPS 2024*. arXiv:2404.13076.
16. L. Zheng vd. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." *NeurIPS 2023 Datasets and Benchmarks*.
17. Y. Jia, M. Harman. "An Analysis and Survey of the Development of Mutation Testing." *IEEE TSE*, 37(5), 2011.
18. G. Petrović, M. Ivanković, G. Fraser, R. Just. "Practical Mutation Testing at Scale: A View from Google." *IEEE TSE*, 2022. arXiv:2102.11378.
19. C. Foster vd. "Mutation-Guided LLM-based Test Generation at Meta." *FSE 2025 Industry Track*. arXiv:2501.12862.
20. Z. Zhong, A. Raghunathan, N. Carlini. "ImpossibleBench: Measuring LLMs' Propensity of Exploiting Test Cases." arXiv:2510.20270, 2025 (ICLR 2026).
21. M. Chen vd. "Evaluating Large Language Models Trained on Code." arXiv:2107.03374, 2021.
22. S. Yao, N. Shinn, P. Razavi, K. Narasimhan. "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains." *ICLR 2025*. arXiv:2406.12045.
23. J. Spracklen vd. "We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs." *USENIX Security 2025*.
24. S. Torres-Arias, H. Afzali, T. K. Kuppusamy, R. Curtmola, J. Cappos. "in-toto: Providing Farm-to-Table Guarantees for Bits and Bytes." *USENIX Security 2019*.
25. Z. Newman, J. S. Meyers, S. Torres-Arias. "Sigstore: Software Signing for Everybody." *ACM CCS 2022*.
26. OpenSSF. *Supply-chain Levels for Software Artifacts (SLSA) v1.0.* https://slsa.dev, 2023.
27. H. Li, H. Zhang, A. E. Hassan. "The Rise of AI Teammates in Software Engineering (SE) 3.0: How Autonomous Coding Agents Are Reshaping Software Engineering." arXiv:2507.15003, 2025.
28. H. Li, H. Zhang, A. E. Hassan. "AIDev: Studying AI Coding Agents on GitHub." arXiv:2602.09185, 2026.
29. A. E. Hassan vd. "Agentic Software Engineering: Foundational Pillars and a Research Roadmap." arXiv:2509.06216, 2025.
30. M. Felderer, I. Schieferdecker. "A Taxonomy of Risk-Based Testing." *STTT*, 16(5), 2014.
31. N. G. Leveson. *Engineering a Safer World: Systems Thinking Applied to Safety.* MIT Press, 2011.
32. L. Lamport. "Time, Clocks, and the Ordering of Events in a Distributed System." *CACM*, 21(7), 1978.
33. B. Alpern, F. B. Schneider. "Defining Liveness." *Information Processing Letters*, 21(4), 1985.
34. L. Lamport, R. Shostak, M. Pease. "The Byzantine Generals Problem." *ACM TOPLAS*, 4(3), 1982.
35. A. Demers vd. "Epidemic Algorithms for Replicated Database Maintenance." *PODC 1987*.
36. M. Fowler. "Event Sourcing." martinfowler.com, 2005.
37. J. Humble, D. Farley. *Continuous Delivery.* Addison-Wesley, 2010.
38. N. Forsgren, J. Humble, G. Kim. *Accelerate.* IT Revolution, 2018.
39. B. Beyer, C. Jones, J. Petoff, N. R. Murphy (ed.). *Site Reliability Engineering.* O'Reilly, 2016.
