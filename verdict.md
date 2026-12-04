Fix review: merge f9c345e176a315546c460f62ce5b06e6788397fa

bus-nonce: 5eac8f70b6a6d664e3cb1b51aec3831f

Round 1 (first review; scope full).

## Findings

- Residual: the Pages deploy ships `tools/site/node_modules/mermaid/dist/mermaid.min.js` (`.github/workflows/pages.yml:156`), a UMD bundle that inlines its own DOMPurify (`t.version="3.4.17"`, LICENSE banner `DOMPurify/blob/3.4.17`). After `npm ci` that file is byte-identical at base fa702d95 and at this head (sha256 prefix 336df803d87a38b7 at both, `ev/mermaid-bundle.txt`), so this bump changes no deployed byte, and the published site still carries DOMPurify below the advisory's first patched version 3.5.0. Only the unshipped ESM entry (`mermaid.core.mjs`, which imports `dompurify`) resolves the new 3.5.1. The cause is outside this repository and its owner is upstream mermaid: it clears only when the pinned `mermaid` moves to a release whose UMD bundle inlines DOMPurify >=3.5.0. The control is to grep the shipped `mermaid.min.js` for `t.version="3.` after `npm ci`; `npm audit`, which reads only the lockfile, cannot see it. Carry: dismissed: upstream mermaid bundling, cleared only by a mermaid pin bump; the control is the shipped-bundle grep above, not npm audit

## Notes

- Note: body-scope: the body's mutation proof and null control use `npm audit --omit=dev`, which measures the lockfile entry and not the deployed asset. The claim it makes, that the lockfile resolves 3.5.1 and the alert's range is left, holds. Carry: dismissed: paperwork, the residual above records the deployed-asset gap

## Evidence

- RESULT head: the PR's head is f9c345e176a315546c460f62ce5b06e6788397fa, the same head the body names; the three-dot diff is `tools/site/package-lock.json` (the `node_modules/dompurify` version, resolved and integrity lines) plus `dev/programme/delivery/4091.md` (`ev/pr.txt`).
- RESULT integrity: the registry's `npm view dompurify@3.5.1 dist.integrity` equals the lockfile's sha512 `9fRTM0QJ...YvEg==`. mermaid 12.3.0 declares `dompurify ^3.4.17`, which 3.5.1 satisfies.
- RESULT install: `npm ci --ignore-scripts` at the head installs 116 packages; `npm ls dompurify` prints `mermaid@12.3.0 -> dompurify@3.5.1` (`ev/npm-ci.txt`). The node `ERR_PACKAGE_PATH_NOT_EXPORTED` in that file comes from my own `require("dompurify/package.json")` probe, which dompurify's `exports` field forbids. It is not a defect.
- RESULT null control, both ends: `npm audit --omit=dev --package-lock-only` reports 1 high (GHSA-hrxw-jjj6-2g2j, node_modules/dompurify) at base fa702d95 and 0 vulnerabilities at the head (`ev/npm-audit-both-ends.txt`).
- RESULT supersede claim: the package-lock hunk of commit c66347fd is byte-identical to #4072's patch from the pulls/files API.
- RESULT mutation: there is no production code line to mutate, and the diff writes nothing under `custom_components/`. The reverse mutation, back to 3.4.18, is the base run above, where the audit fires.
- RESULT claims/version: the diff does not touch `VERSION`, the manifest, `RELEASE_NOTES.md`, or either claim file.
- RESULT merge: `git merge-tree --write-tree origin/main f9c345e1` exits 0 (`ev/merge-tree.txt`).
- RESULT roles current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- RESULT CI: `merge_train.py classify f9c345e1... --pr 4091` prints `GREEN f9c345e176a315546c460f62ce5b06e6788397fa pending: none red: none`, rc 0 (`ev/classify-1.txt`). The one red, `tests / nightly-status`, is not in the `owed-reds` set (`ev/owed-reds.txt`), so no answer is owed.
- RESULT class: this is a one-seam class, the lockfile's single dompurify entry, with no enumeration rule. The deployed copy is a distinct artifact, recorded as the residual.
- RESULT advisory: the advisory API path is refused in this session. The affected range "< 3.5.0, first patched 3.5.0" comes from the body and npm audit's base output, not from a direct advisory read.
- RESULT upstream: `npm view` (run by a scout subagent) gives mermaid latest 12.4.1, still declaring `dompurify ^3.4.17`. I did not check which DOMPurify its UMD bundle inlines, so whether 12.4.1 clears the residual is unverified.
- RESULT trailers: the branch's commits carry no Co-Authored-By or session trailer.
