# Redactions in the shared copy

- Two copies of a Canonical Ubuntu Pro YAML example contained a 30-character token-shaped placeholder. The surrounding source text explicitly labels it an **invalid contract token**. In the repository copies only, the value is replaced with `[REDACTED: invalid example token]` in `evidence/port/research-run/experiments/l4-prior-art/extracts/ai-ref.txt` and `evidence/port/research-run/extracts/7c3628f3f6d6a1a0.md`.
- The source/claim ledgers do not quote or depend on that placeholder. The original local research artifacts were not changed.
- A `192.168.0.x` address in a duplicated public syslog example was also redacted from the two shared copies above; no claim or test depends on it. The original source text remains unchanged locally.
- No live credential was identified by this triage. Gitleaks flagged only the two invalid-example lines before redaction; the repository is rescanned after redaction before publication.
