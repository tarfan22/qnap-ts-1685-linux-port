# Redactions in the shared copy

- Two copies of a Canonical Ubuntu Pro YAML example contained a 30-character token-shaped placeholder. The surrounding source text explicitly labels it an **invalid contract token**. In the repository copies only, the value is replaced with `[REDACTED: invalid example token]` in `evidence/port/research-run/experiments/l4-prior-art/extracts/ai-ref.txt` and `evidence/port/research-run/extracts/7c3628f3f6d6a1a0.md`.
- The source/claim ledgers do not quote or depend on that placeholder. The original local research artifacts were not changed.
- A `192.168.0.x` address in a duplicated public syslog example was also redacted from the two shared copies above; no claim or test depends on it. The original source text remains unchanged locally.
- No live credential was identified by this triage. Gitleaks flagged only the two invalid-example lines before redaction; the repository was rescanned after redaction before publication and returned zero findings.

## Exposure scan verdict (2026-12-04)

The Git history and current tree were checked with the repo-exposure pattern set. No employer vocabulary, PCI-zone markers, or 1Password references matched. Remaining matches are confined to saved evidence/provenance: 14 private-network address strings in 6 files, 6 local workstation identifiers in 6 files, 2 consumer-email patterns in 1 third-party source extract, 10 internal-domain strings in 5 files, and 114 references to the original local research paths in 24 files. The network/email/domain matches occur in the included QNAP catalog or captured third-party technical examples; local host/path matches identify where the research was performed. These are retained as provenance/evidence, not treated as credentials. The bundle is **private-sharing only** and is not cleared for public release without a separate cleanup and scan.
