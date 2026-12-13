## 1. SPR Baglantisi (Zorunlu — Native Otomatik Kapatma)
- **Kapattigi SPR:** Fixes #<SPR-No>
- **Git Commit Trailer:** `SPR-ID: #<SPR-No>`
- **Kritiklik:** [ ] `sev:s1-blocker` · [ ] `sev:s2-high` · [ ] `sev:s3-medium` · [ ] `sev:s4-low`
- **Hata Baslangic Commit'i (`git bisect` / `git blame`):** `<sha veya N/A>`

---

## 2. Kok Neden (Root-Cause) ve Duzeltme Ozeti
- **Root-Cause:** `<hatanin teknik kok nedeni>`
- **Neden Daha Once Yakalanmadi?** `<eksik test / sinir durumu / env farki>`
- **Geri Alma (Rollback) Etkisi:** `<tek commit revert guvenli mi?>`

---

## 3. Regresyon Testi ve D3 (Once Test) Kaniti
- [ ] `D3` — Hatayi yeniden ureten regresyon testi kod degisikliginden ONCE commit edildi (RED -> GREEN).
- [ ] Kilitli test dizinlerine (`tests/contract`, `tests/regression`, `tests/negative`) izinsiz dokunulmadi (`D1`).
- [ ] Mevcut hicbir test zayiflatilmadi (`assert` silme / `skip` ekleme yok).
- **Eklenen/Guncellenen Test Dosyasi:** `tests/unit/test_...py`
- *(Yalnizca kodsuz dokuman/yapilandirma duzeltmeleri icin; kod degisikliginde gecersizdir)* `No-Regression-Test-Reason:` `<N/A>`

---

## 4. Koken ve Bagimsiz Inceleme (SCM-02 / D4)
- **Koken Etiketi:** [ ] `ai-generated` · [ ] `ai-assisted` · [ ] `human-authored`
- **Arac & Model Ailesi:** `<arac>@<surum> / <saglayici>/<model>`
- **Dogrulayan Insan / Farkli Aile Elestirmeni:** `<@kullanici veya model>`
- [ ] Birlestirme sonrasi gerekirse `git notes --ref=spr` ile degismez dogrulama kaydi eklenecek.

---

## 5. Yuksek Riskli SPR Duzeltmeleri Icin GSN & Defeaters
*(Yalnizca CI tarafindan `HIGH` siniflandirilan PR'larda doldurun; bagli Spec: `docs/specs/...`)*
- [ ] `D1` — Kilitli testler degistirilmedi.
- [ ] `D2` — Mutation / negatif test kapsami dogrulandi.
- [ ] `D3` — Regresyon testi koddan once commit edildi.
- [ ] `D4` — Bagimsiz insan veya farkli model ailesi incelemesi tamamlandi.
- [ ] `D5` — Onaysiz arac/sema kullanilmadi.
