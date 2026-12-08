# ADR-002: EGS-CC Projeleri için ECSS Uyumlu Güvence Profili

- **Tarih:** 2026-12-06
- **Durum:** Önerildi (CODEOWNERS onayı bekliyor — `docs/adr/`)
- **Araştırma Hattı:** Explainable Architecture / Shared Engineering Infrastructure
- **Sorumlu İnsan:** Dr. Çiğdem Avcı
- **Kullanılan Gem / Agent (varsa):** `Claude Code / Anthropic (Claude)` (ilk taslak) · **Çapraz Model Ailesi İncelemesi (`Sn4`/`D4`):** `Google / Gemini` (2026-12-06 — resmi PDF madde doğrulaması, SSOT tutarlılık testi ve geri alma koşulu revizyonu).
- **İlgili Politika Taslağı:** `docs/policy/ecss-tailoring.md`

> **Kapsam varsayımı:** "EGS-CC", ESA'nın *European Ground Systems – Common Core* çerçevesi (EGSE ve görev kontrol sistemleri için ortak izleme/kontrol çekirdeği) olarak alınmıştır.

## 1. Bağlam ve Gereksinimler

Bu şablonun güvence kapıları (`D1–D4`, Düşük/Orta/Yüksek risk sınıflandırıcısı, `pass^k`, ADR-001 mutation eşiği) **alan bağımsız** tasarlanmıştır. EGS-CC tabanlı bir yer segmenti projesinde ise:

1. **Normatif çerçeve:** Yazılım, ECSS-E-ST-40C (yazılım mühendisliği) ve ECSS-Q-ST-80C (yazılım ürün güvencesi) kapsamındadır. Her iki standardın Nisan 2025 revizyonları yayımlanmıştır (E-ST-40C Rev.1, Q-ST-80C Rev.2). Kritiklik, yazılımın gerçekleştirdiği **en kritik işlevin** neden olabileceği tehlikeli olayın şiddetinden türetilir (A–D kategorileri); E-ST-40C bu kategorilere göre ön-uyarlanmıştır (pre-tailoring).
2. **Güvenlik:** ECSS-E-ST-80C (Temmuz 2024) yer segmentini de kapsar ve tedarik zinciri gereksinimleri ile tedarik zinciri tehditleri eki içerir.
3. **Mimari:** EGS-CC bileşen tabanlı, servis odaklı, katmanlı bir mimaridir; servisler sıkı tanımlıdır, bileşenler değiştirilebilir/genişletilebilirdir; işlevsel çekirdek bir İzleme ve Kontrol Modeli'dir (Monitoring and Control Model). Ortak çekirdek ile göreve özgü uyarlama (OPEN uyarlama çerçevesi) ayrıdır.
4. **Operasyon:** 2025 literatürü LLM'leri yer operasyonlarında **danışman / gözetim katmanı** olarak konumlandırıyor; komut yetkisi insanda kalıyor (DLR SpaceOps 2025; ASTREA).
5. **Erişim:** EGS-CC/MICONYS, ESA Software Community License ile dağıtılır; açık kaynak değildir. Öğrenci laboratuvarı doğrudan erişemeyebilir.

Mevcut `Yüksek / Orta / Düşük` ayrımı bu kritiklik kategorilerini, servis sözleşmelerini, çekirdek/uyarlama ayrımını ve telekomut riskini ifade etmez.

## 2. Değerlendirilen Alternatifler

| Alternatif | Güçlü Yönler | Zayıf Yönler / Riskler |
| :--- | :--- | :--- |
| **A1:** Mevcut profili olduğu gibi kullanmak | Ek iş yok; öğrenci için basit | ECSS kritiklik kategorisi ve uyarlama izlenemez; denetimde kanıt eşlemesi yok |
| **A2:** ECSS-E-ST-40C/Q-ST-80C'yi tam uygulamak | Endüstriyle birebir uyum | Öğrenci projeleri için orantısız maliyet; standart tam metni ve Kat. A süreçleri lab kapasitesini aşar |
| **A3:** Mevcut kapıların üzerine **ECSS kritiklik katmanı** (uyarlama tablosu + alan kapıları) eklemek | Mevcut altyapı korunur; kanıtlar ECSS'e eşlenir; kademeli benimsenir | Uyarlama tablosu bakım ister; madde numaraları resmi metinden doğrulanmalıdır |

## 3. Karar ve Açıklanabilir Gerekçe

**A3 önerilmektedir.** EGS-CC projeleri için aşağıdaki altı ek uygulanır (ayrıntı: `docs/policy/ecss-tailoring.md`):

1. **Kritiklik katmanı:** Her bileşen için ECSS kategorisi (A–D) beyan edilir; zorunlu kapılar ve eşikler kategoriye göre seçilir. **Kat. A bileşenlerde agent yalnızca öneri üretir; insan onayı olmadan birleştirme yapılamaz.** (Gerekçe: ECSS-E-HB-40-02A ML El Kitabı Kat. A'yı kapsam dışı tutar. El kitabı agent ile kod yazmayı değil ML işlevlerini hedefler; burada analojik bir temkin ilkesi olarak kullanılmıştır.)
2. **Güvenlik / tedarik zinciri (E-ST-80C):** Mevcut anti-slopsquatting kapısına ek olarak SBOM üretimi, bağımlılık sabitleme ve imzalı build; tehdit modeli bir ADR'de tutulur.
3. **Mimari uyum kapısı:** Katman ihlalleri (çekirdeği atlayan erişim) CI'da yakalanır; servis arayüzü değişiklikleri `tests/contract/` altında geriye uyumluluk testleriyle korunur.
4. **Çekirdek / uyarlama ayrımı:** Ortak çekirdeğe dokunan değişiklik otomatik **Yüksek Risk** + CODEOWNERS; görev uyarlama katmanı daha hafif kapılardan geçer. Telemetri/telekomut tanımlarındaki (uzay sistemi verisi) değişiklikler kod değişikliği gibi ele alınır.
5. **Operasyon sınırı:** Agent telekomut veya operasyon prosedürü **yürütemez**; yalnızca taslak önerir. Taslak, canlıya gitmeden önce simülatörde koşturulur; insan onayı denetim kaydına yazılır.
6. **Açık laboratuvar ortamı:** EGS-CC erişimi olmayan öğrenciler için **NOS3 + cFS + YAMCS** zinciri (DLR SpaceOps 2025'te kullanılan) yedek ortam olarak kullanılır; `pass^k` eval görevleri bu ortamda yer segmentine özgü görevlerden kurulur.

## 4. Kalite Ödünleşimleri (Trade-offs)

- **Kazanç:** CI kanıtları ECSS kategorilerine eşlenebilir (denetlenebilirlik); agent yetkisi kritikliğe orantılı sınırlanır; telekomut yolu insan onayı ve simülasyonla korunur.
- **Maliyet / Kayıp:** Uyarlama tablosunun bakımı; Kat. B ve üzeri için daha uzun CI süresi; simülatör ortamının kurulum yükü.
- **İzlenecek Eşikler (öneri, ekip tarafından kalibre edilecek):**
  - Mutation eşiği: Kat. D `0.80` (ADR-001), Kat. C `0.85`, Kat. B `0.90`; Kat. A agent kodu birleştirmez.
  - `pass^k`: Kat. D `k=3`, Kat. C `k=5`, Kat. B `k=8`.
  - Sınıflandırıcı aylık FN denetiminde **çekirdek dosyalarda sıfır yanlış negatif** hedefi.

## 5. Araştırma Boşluğu (Ek H deneyi için)

Literatür taramasında, **LLM tarafından üretilen uydu komut prosedürlerinin biçimsel doğrulanmasını** doğrudan ele alan bir çalışma bulunamamıştır. En yakın çalışmalar genel LLM kodu için biçimsel doğrulama (Ansible, arXiv 2507.13290) veya dijital ikizde ön çalıştırma önerisi düzeyindedir. Önerilen 3 kollu deney:

1. LLM tek başına prosedür taslağı
2. LLM + simülatörde ön çalıştırma
3. LLM + simülatör + biçimsel ön/son koşul kontrolü

Ölçütler: geçersiz/tehlikeli komut oranı, `pass^k`, operatör düzeltme sayısı.

## 6. Kanıt Bağlantıları

- İlgili Politika Taslağı: `docs/policy/ecss-tailoring.md`
- Çalıştırılabilir Alan Profili ve Kurallar: `profiles/egs-cc-ecss/ecss-tailoring.yml`, `profiles/egs-cc-ecss/AGENTS-egs-cc.md`
- Mimari Uyum, Servis Sözleşmesi ve Telekomut Prosedür Kapısı: `scripts/check_egs_cc_gates.py` (doğrulama: `tests/unit/test_egs_cc_profile.py`)
- Deney / Benchmark Protokolü (Bölüm 5): `experiments/egs_cc_procedures/protocol.md`, `seeded_procedure_faults.json`, `sample_pass_k_tasks.json` (*amprik sonuçlar deney tamamlandığında eklenecek*)
- Geri Alma (Rollback) ve Kalibrasyon Koşulu: İki ardışık aylık denetimde yanlış pozitif (FP) oranı %20'yi aşarsa Kat. A/B projelerde A1'e (ECSS'siz profile) dönülmez; `profiles/egs-cc-ecss/ecss-tailoring.yml` eşikleri yeni bir ADR ile kalibre edilir. A1'e yalnızca projenin ECSS kapsamı dışına çıktığı açık insan kararıyla dönülür.

### Literatür

- Pecchioli, Walsh ve diğ., *EGS-CC Objectives and Concepts*, SESP 2012 — https://indico.esa.int/event/94/contributions/3610/attachments/2891/3356/S10_1430_Walsh.pdf
- Goetzelmann, *EGS-CC Layered Architecture* — https://indico.esa.int/event/93/contributions/3553/attachments/2821/3278/1230_Goetzelmann.pdf
- Pecchioli, Carranza, *EGS-CC Highlights*, ICALEPCS 2017 — https://accelconf.web.cern.ch/ICALEPCS2017/papers/thcpl02.pdf
- Pecchioli, Walsh, *EGS-CC adoption at ESOC* — https://indico.esa.int/event/180/contributions/1367/attachments/1248/1473/0930_Pecchioli_-_Paper.pdf
- ESOC, *Services & Software* (lisanslar) — https://esoc.esa.int/services-software
- ECSS-Q-ST-80C Rev.2 (30 Nisan 2025) — https://ecss.nl/wp-content/uploads/2025/05/ECSS-Q-ST-80C-Rev.2(30April2025).pdf
- ECSS-E-ST-40C Rev.1 (30 Nisan 2025) — https://ecss.nl/wp-content/uploads/2025/05/ECSS-E-ST-40C-Rev.1(30April2025).docx
- ECSS-E-HB-40-02A Machine Learning Handbook (15 Kasım 2024) — https://ecss.nl/home/ecss-e-hb-40-02a-15-november-2024/
- ECSS-E-ST-80C Security in Space Systems Lifecycles (1 Temmuz 2024) — https://ecss.nl/wp-content/uploads/2024/07/ECSS-E-ST-80C(1July2024).pdf
- DLR, *LLM Agents for Satellite Operations*, SpaceOps 2025 (hakemsiz) — https://elib.dlr.de/222447/1/DLR-GK-RBT-SpaceOps-2025-ID-118-Paper-v3.pdf
- ASTREA, arXiv 2509.13380 — https://arxiv.org/abs/2509.13380v1
- LLMSat, arXiv 2405.01392 — https://www.arxiv.org/pdf/2405.01392
- Councilman ve diğ., LLM kodunun biçimsel doğrulaması, arXiv 2507.13290 — https://arxiv.org/abs/2507.13290v2
- DLR, *Securespace*, DATE 2025 — https://elib.dlr.de/211900/1/2025-DATE-Securespace.pdf

> **Resmi PDF Doğrulama Kaydı (2026-12-06, Google / Gemini çapraz inceleme):**
> - `ECSS-Q-ST-80C Rev.2` (30 Nisan 2025) resmi PDF'i doğrudan incelendi: **Annex D (normative, s. 101–102)** → **D.1 `Table D-1` (Software criticality categories A–D; `ECSS-Q-ST-30` clause 5.4, `ECSS-Q-ST-40` clause 6.5.6.3, `ECSS-Q-ST-80` clause 6.2.2)** ve **D.2 `Table D-2` (Applicability matrix)** doğrulandı (*"Security is a transversal activity that might be applied independently of software criticality."*).
> - `ECSS-E-ST-80C` (1 Temmuz 2024) resmi PDF'i doğrudan incelendi: **Scope (s. 10)** Ground Segment'i açıkça kapsar; **Clause 5.3.3 (Supply Chain requirements, s. 37–38)** altında `ECSS-E-ST-80_0600084` (tedarik zinciri özgünlük doğrulaması), `ECSS-E-ST-80_0600086` (yazılım modüllerinde ECSS-Q-ST-80/E-ST-40 akışı), `ECSS-E-ST-80_0600087` (izlenebilir BOM/SBOM) ve **Annex B.10 (Supply Chain Threats, s. 53)** doğrulandı.
