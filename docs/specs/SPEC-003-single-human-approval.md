# SPEC-003: Tek insanlı lab için onay kuralı

- **Durum:** Önerildi (PR incelemesinde)
- **Risk Düzeyi:** Yüksek (`scripts/check_approvals.py`, `.github/approval-policy.json`)
- **Onay kaydı:** İnsan onayı ise-lab-handbook#4'te (SCM-BASELINE-001) ve bu PR'ın kendi incelemesinde verilir.
- **Merkezi politika:** `ise-lab-handbook` Git yönetişim politikası, "Tek insanlı lab" bölümü.

## Sorun

SPEC-001 K6, yüksek riskli PR için iki ayrı kişinin onayını istiyor (mimari ve güvenlik grupları). Lab'da tek insan
(lab sorumlusu) var. Bu yüzden yüksek riskli hiçbir PR kapıdan geçemiyor; tek yol Ruleset'i atlatmak (bypass).
Atlatma her seferinde kontrolü bütünüyle kapatır ve kanıt bırakmaz.

İki kişi kuralı tek insanla kurulamaz. Bu spec onun yerine geçmez. Amacı, tek insanla elde edilebilecek en güçlü ve
ölçülebilir düzeni tanımlamak, ve bunun iki kişi kuralı olmadığını açıkça yazmaktır.

## Kabul Kriterleri

### T1 — Kip varsayılan olarak kapalıdır
- Politikaya `single_human_mode` bloğu eklenir: `enabled`, `levels`, `min_approvals`, `groups`,
  `independent_review`, `cooling_off_hours`.
- Şablonla gelen politikada `enabled: false`. Bu PR birleşince hiçbir davranış değişmez. Kipi açmak lab
  sorumlusunun ayrı ve gerekçeli bir kararıdır.
- `levels.high.min_approvals` 2 olarak kalır (mevcut test bunu kilitliyor).

### T2 — Kip yalnız ajanın yazdığı PR'da uygulanır
- Politikaya `agent_accounts` listesi eklenir (ajanın GitHub hesapları). Şablonda boş.
- Kip ancak üç koşul birlikte varsa uygulanır: `enabled: true`, uygulanan risk düzeyi `levels` içinde,
  PR'ın yazarı `agent_accounts` içinde.
- İnsanın kendi yazdığı PR'a kip uygulanmaz; olağan kural geçerlidir. Tek insanlı lab'da bu PR'lar ya ikinci bir
  insan bulur ya da Ruleset atlatması ile, gerekçesi Issue'ya yazılarak birleştirilir.

### T3 — Ajan hesabının onayı hiçbir zaman sayılmaz
- `agent_accounts` içindeki bir hesabın onayı, kip açık olsun olmasın, hiçbir risk düzeyinde sayılmaz.

### T4 — Kip açıkken yüksek risk için gerekenler
1. `min_approvals` kadar (varsayılan 1) geçerli insan onayı: yazar değil, ajan hesabı değil, güncel commit
   üzerinde, `groups` kapsanmış.
2. **Bağımsız inceleme kaydı** (`independent_review: true`): PR'da, bir maintainer tarafından yazılmış (yazar değil,
   ajan hesabı değil) bir yorum veya inceleme metninde şu satır:
   `Independent-Review: <güncel head commit'in 40 karakterlik SHA'sı> <inceleyen model ailesi>`.
   SHA güncel head ile aynı olmalı. Model ailesi boş olamaz.
3. **Bekleme süresi** (`cooling_off_hours`, varsayılan 24): sayılan her onay, PR'ın açılma zamanından en az bu
   kadar sonra verilmiş olmalı. PR'ın açılma zamanı bilinmiyorsa kapı geçmez.
- Bunlardan biri eksikse sonuç **EKSİK ONAY**.

### T5 — Çıktı hangi kipin uygulandığını söyler
- Sonuçta `mode` alanı `single_human` ya da `standard` olur ve çıktıda yazılır, böylece kipin kullanıldığı her PR
  sonradan sayılabilir.

### T6 — GitHub'dan okunan ek veri
- `fetch_pr_context` PR'ın açılma zamanını (`created_at`), PR yorumlarını ve inceleme metinlerini de okur.
- İş akışı değişmez; betik ve politika yine base commit'ten okunur (SPEC-001 K2).

## Sınırlar (bu spec neyi sağlamaz)

- **İki kişi kuralı değildir.** SLSA kaynak izinin en üst seviyesindeki iki kişilik inceleme bu düzenle karşılanmaz.
- **Bağımsız inceleme kaydı bir beyandır.** Kapı, satırı yazan insanın incelemeyi gerçekten yaptırdığını
  doğrulayamaz; yalnızca beyanın güncel commit için, yetkili kişi tarafından yapıldığını denetler.
- **Bekleme süresi PR'ın açılışından sayılır.** Onaydan hemen önce büyük bir değişiklik gönderilirse bekleme süresi
  yeniden başlamaz. Onayın güncel commit üzerinde olma şartı bunu kısmen dengeler.
- **Ajan kimliği ön koşuldur.** Ajanın ayrı bir GitHub hesabı yoksa `agent_accounts` boş kalır ve kip hiçbir PR'a
  uygulanmaz.

## Kapsam dışı

- Ruleset ayarları, ajan hesabının açılması, kipin açılması (lab sorumlusunun işi).
- İş akışı dosyalarında değişiklik.
