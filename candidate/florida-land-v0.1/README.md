# Florida Regenerative Land & Development · candidate v0.1

**CANDIDATE / NOT RATIFIED / NOT SIGNED / DESK-ONLY.**

This domain profile supports residential cultivation, HOA disputes, bona fide agriculture, acquisition, development and land-access agreements in Florida. It extends decision support inside the existing legal/evidence boundary; it creates no new canonical authority or PRU/RAP maturity ladder.

## Start

1. Read [DOMAIN_SOURCE.md](DOMAIN_SOURCE.md) and use [META_PROMPT_IT.txt](META_PROMPT_IT.txt).
2. Consult [legal-register.json](legal-register.json); refresh official texts and applicability for the case date.
3. Copy [case-template.json](case-template.json), complete facts, six diligence gates and referenced evidence.
4. Run `python3 candidate/florida-land-v0.1/evaluate.py PATH_TO_CASE.json` from the repository root.
5. Read output as **record completeness and gate aggregation only**. It is not a legal opinion, permit or action authorization.

## Verification

`python3 -m unittest discover -s candidate/florida-land-v0.1/tests -v`

`python3 candidate/florida-land-v0.1/verify_package.py`

## Authority and lineage

Current repository README identifies signed prose line `v1.1.2-genesis`. This profile does not re-sign or amend it. Signed status was read from repository metadata; no new signature verification is asserted. October project attachments (PRM-ARCH-DET-002, PRM-CIV-APP-006, AETERNA/RAVEL 1.1) are historical design inputs, not automatically admitted v1.1 authority. See [INTEGRATION_ADR.md](INTEGRATION_ADR.md).

No production deployment, land rights, professional signoff or capital approval is created by merging this candidate. Runtime integrations must use explicit later admission and deployment receipts. No claims-registry pointer or signed artifact is modified.
