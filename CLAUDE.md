@AGENTS.md

## Claude Code Kuralları (Ek C)

- `src/auth/`, `src/payments/`, `migrations/`, `.github/workflows/` ve hook/politika dosyaları altında **önce plan modu** kullan.
- `tests/contract/`, `tests/regression/` ve `tests/negative/` dizinlerine dokunma (`.claude/hooks/protect-tests.sh` yerel korumadır; bağlayıcı karar CI'dadır).
- Yeni bağımlılık ekleme; gerekiyorsa paket adını öner ve insan onayı bekle.
- Görev değişince `/clear` ile bağlamı temizle.
- `/rewind` yalnızca yerel dosya düzenlemelerini geri alır; üretim rollback'inin yerini tutmaz.
- Claude'un ürettiği kodu yine Claude ile incelemek yalnızca **bağlam bağımsızlığı** (yardımcı kanıt) sağlar; model çeşitliliği için farklı model ailesi gerekir.
