## Age Encryption (2026-05 Session)

During the creation of the portable encrypted Hermes backup, the user explicitly rejected an older `openssl enc` approach in favor of the current modern solution (`age` from FiloSottile).

Key points captured:
- Always use the latest release of `age` (not hardcoded old versions like v1.2.1).
- Proper installation from https://github.com/FiloSottile/age/releases/latest
- `age -p` for passphrase-based encryption (not `openssl enc -aes-256-cbc`)
- `restore.sh` must handle the interactive PIN prompt correctly (TTY-aware)

This session reinforced the standing rule: present the **current best-practice modern tool** with its real documentation, full commands, and correct version, not legacy alternatives.