## 1. Özet ve Bağlı Belgeler
- **İlgili Spec / Issue:** `#<issue-no>` (`docs/specs/...`)
- **İlgili ADR (varsa):** `docs/adr/ADR-XXX.md`
- **Araştırma Hattı:** [ ] Explainable Architecture · [ ] Quantum Reliability · [ ] Gossip / Distributed Systems · [ ] Hybrid Optimization · [ ] Altyapı / Diğer

---

## 2. Risk Sınıflandırması ve Köken Bilgisi
*(Risk düzeyi CI tarafından otomatik atanır; düşürmek için gerekçeli ikinci insan onayı gerekir.)*

- **Beklenen Risk Düzeyi:** [ ] Düşük · [ ] Orta · [ ] Yüksek
- **Köken Etiketi:** [ ] `ai-generated` · [ ] `ai-assisted` · [ ] `human-authored`
- **Kullanılan Araç & Model Ailesi:** `<araç>@<sürüm> / <sağlayıcı>/<model>`
- **Bağımsız Eleştirmen (varsa):** `<farklı-model-ailesi veya insan>`

---

## 3. Doğrulama ve Anlama Borcu Kontrolü
- [ ] Bu PR'daki her satırı açıklayabilir ve 6 ay sonra debug edebilirim (anlama borcu yok).
- [ ] Kilitli test dizinlerine (`tests/contract`, `tests/regression`, `tests/negative`) dokunulmadı (dokunulduysa aşağıda gerekçesi ve ayrı insan onayı var).
- [ ] Mevcut hiçbir test zayıflatılmadı (`assert` silme, `skip` ekleme, eşik gevşetme yok).
- [ ] Yeni bağımlılık eklendiyse kayıt defterinde varlığı ve lisansı doğrulandı.
- [ ] Dış modele müşteri/kişisel veri veya gizli anahtar gönderilmedi.
- [ ] Geri alma (rollback) veya roll-forward adımı net.

---

## 4. Yüksek Riskli PR'lar İçin Güvence Argümanı (GSN & Defeaters)
*(Yalnızca **Yüksek Risk** düzeyinde doldurun; ayrıntılı şablon için `docs/templates/gsn-assurance-template.md`.)*

- **Üst İddia (G0):** Bu değişiklik belirtilen spec sınırları içinde güvenle birleştirilebilir.
- **Bağlam (C0):** Risk: Yüksek · Spec: `...` · Onaylı MCP/Araç listesi güncel.
- **Alt İddialar ve Kanıtlar (G1/G2 → Sn1..Sn4):**
  - `Sn1` (İnsan yazımı / kilitli test): `<bağlantı / log>`
  - `Sn2` (Deterministik analiz / mutation skoru): `<sonuç>`
  - `Sn3` (Negatif / sınır testleri): `<bağlantı / commit sırası>`
  - `Sn4` (Yardımcı kanıt — farklı model ailesi incelemesi): `<özet veya N/A>`
- **Defeater Kontrolü:**
  - [ ] `D1` — Test dosyaları agent tarafından değiştirilmedi (CI test-diff kilidi temiz).
  - [ ] `D2` — Öldürülebilir mutantlar yanlışlıkla eşdeğer sayılıp dışlanmadı; dışlanan mutantlar insan tarafından gözden geçirildi (`docs/policy/excluded-mutants.md`).
  - [ ] `D3` — Testler koddan önce ve spec'ten türetilerek yazıldı.
  - [ ] `D4` — Model eleştirmeni farklı aileden geliyor (yardımcı kanıt).
  - [ ] `D5` — Onaysız/eski MCP şeması kullanılmadı.
- **Açık Kalan Risk / Geri Alma Planı:** `<varsa yazın>`
