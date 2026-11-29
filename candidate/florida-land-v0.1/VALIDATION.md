# Candidate validation receipt

Date: 2026-11-29.

- 15 synthetic unit tests passed: missing/duplicate gate, absent/disputed/unknown/stale/future evidence, wrong scope, missing reviewer, N/A justification, FAIL precedence, duplicate evidence, profile isolation, non-authorizing complete result and real intake HOLD.
- Six-gate initial intake: HOLD; no case-specific rights or clearance established.
- Local package SHA256 inventory checked after serialization.
- Signed canonical and release artifacts untouched; only candidate files and README discovery link changed.
- No signature verification, Florida counsel opinion, governance admission or production test is asserted.
- scripts/verify_release.sh expects SHA256_SUMS.txt, which is absent at inspected main HEAD. This pre-existing release-workflow prerequisite is reported rather than synthesizing a new signed manifest.

Reproduce: commands in README.md. Checksum sidecar is integrity only.

CI follow-up: gitleaks initially misclassified the public profile identifier as a generic API key because of its label. The label was clarified; no credential was present. Full redacted scan rerun after correction.
