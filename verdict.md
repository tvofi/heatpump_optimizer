Fix review: blocked ec43ace2da037b5023fcce82a8ddd1fffd70389c readback-regression: one failed release read now aborts the publish step instead of being retried, leaving the release an unpublished draft

Round 1, full review. Merge base `ed93672c04138000de371b57df5c5c09f228bab3`, which was also main's tip.

## Blocking

1. **`.github/workflows/release.yml`, "Publish the release once its asset is on it", loses its retry on a failed read.** The step runs under `set -euo pipefail`. Before, `gh release view` ran inside the `if` condition, so a failed call counted as "not listed yet" and the loop tried again. Now it is a bare assignment, `assets="$(gh release view ...)"`, and a non-zero `gh` ends the step at once. Both versions of the step, driven with a stub `gh` (ev/publish-step.txt):

   | stub | merge base | this head |
   |---|---|---|
   | both assets listed | exit 0, 1 read, published | exit 0, 1 read, published |
   | first read fails, then both listed | exit 0, 2 reads, published | **exit 1, 1 read, not published** |
   | ZIP listed without its bundle | exit 0, published | exit 1, 5 reads, not published |

   The third row is the intended new refusal and it works. The second is a regression in the loop's own purpose: a single server error during a release leaves a draft that somebody has to publish by hand. Repair: let a failed read fall through to the next attempt, for example `assets="$(gh release view ...)" || assets=""`, and add a self-test row in `tools/release/stamp.py` whose stub fails the first read. `stamp.py --self-test` passes at this head because its stub never fails.
   Carry: R12-GOV-supply-chain

## What was checked and holds

- **Permissions** (ev/permissions.txt): `codeql.yml`, `pages.yml` and `release.yml` grant nothing at the top level, and every job in them declares its own block. `analyze` has `contents: read` and `security-events: write`; `pages-build` has read only; `pages-deploy` has the three a deploy needs; `release` keeps the three it already held. No job gains a grant.
- **The scope matches the brief**: write is granted per job and the release ZIP carries a provenance attestation. `pages.yml` is not named in the brief but has the same defect, and the new check would refuse it.
- **The new `_forgery_defects` arm**, by reading: it refuses any top-level value other than `{}`, `read-all` or a read/none map, and its seven plants are asserted through the arm's own message. The body reports it flags all three unfixed files.
- **Attestation order**: the digest and both attestations run before the draft is created. `git archive` of `GITHUB_SHA` replaces the tag fetch, which could not work before the tag exists on a dispatch. The attest action stays pinned to a commit, and the bundle path reaches the shell through `env:`.
- `stamp.py --self-test`: `RESULT stamp_self_test=pass` (ev/stamp-self-test.txt).
- No budget file, `VERSION`, manifest version, notes heading or claim file is touched. The tree merges cleanly with the heads of #4888, #4889 and #4891.

## Notes

- Note: first-live-run: the ZIP attestation and the bundle upload can only be proved by the next real release. Read back both assets on it and run `gh attestation verify` on the ZIP. Carry: R12-GOV-supply-chain

## Not run

- `tests/entities.py`, `tests/doc_claims.py`, `tests/class_ratchet.py` and the full gate: not run. pending-ci: gate
- The finder's `scorecard_checks.py` and `slsa_asset.py`, and the body's hand mutants: not re-run.

RESULT publish_after_one_failed_read_base=1
RESULT publish_after_one_failed_read_head=0
RESULT top_level_write_grants_head=0
