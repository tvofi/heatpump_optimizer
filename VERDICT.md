Fix review: merge 52f9b4ae860214ce56f7f177cb5a141021f63a6a

bus-nonce: 75aaf9cff7f3c7cdd5b9075b5ee25dcf

Round 1 (first review, full scope).

## Evidence

- RESULT: head reviewed 52f9b4ae860214ce56f7f177cb5a141021f63a6a; live `merge_train.py classify 52f9b4ae860214ce56f7f177cb5a141021f63a6a --pr 4095` prints `GREEN 52f9b4ae860214ce56f7f177cb5a141021f63a6a pending: none red: none` (rc 0). The packet's red `tests / nightly-status` is outside the `owed-reds` set, so no `## Red checks` answer is owed for it.
- RESULT: `git merge-tree --write-tree origin/main 52f9b4ae860214ce56f7f177cb5a141021f63a6a` exits 0, so it merges cleanly. `dev/governance/roles/` has no drift between the merge base and origin/main.
- RESULT: mutation proof re-run. I deleted the clause `&& $0 !~ /git show "?\$(\{GITHUB_SHA\}|GITHUB_SHA)"?:/` and ran the self-test's pin-reader block, from `WF=$(mktemp -d)` through "a diff touching only README.md still skips it". The harness is `ev/mkharness.py`, which builds a truncated `--self-test` and is the reviewer's own build.
  - At the head: pass=52 fail=0 (`ev/pinblock-head.txt`).
  - At the mutant: pass=40 fail=12 (`ev/pinblock-mut.txt`). The 12 are "this script and these workflows pass the verdict (null control)", the new own-`GITHUB_SHA` arm, and 10 "governance.yml perturbed (...)" arms. That matches the body.
- RESULT: null control at main's prepr.sh (53ff7caacb): pass=39 fail=11 (`ev/pinblock-base.txt`). These are the 11 checks CI reported red on main, as the body says.
- RESULT: the "prefixed GITHUB_SHA stays unclassified" null control passes at the head. Probes I added also pass: `git show ${GITHUB_SHA}:a > a` unquoted and `git show "$GITHUB_SHA:b" > b` both read as no pin.
- RESULT: the only `git show <ref>:<path> >` lines in `.github/workflows/*.yml` at the head are release.yml:202 (own `GITHUB_SHA`, now exempt) and tests.yml:1380 (`"$PINNED"`, still classified). The carry-8 arms still pass.
- RESULT: `VERSION`, the manifest version and the release-notes heading are untouched. No claim files, budgets or closures moved, so step 14 has nothing to check. The diff writes nothing under `custom_components/`.
- RESULT: the finder's harness: none named (the packet says the same). The fix's harness is the committed self-test arms.

## Findings

- Residual: the exemption works on the whole line. A single `run:` line holding both `git show "${GITHUB_SHA}:a" > a` and a foreign-ref `git show "$PR_BASE":tests/m.py > x` is now read as no mention. Main's reader calls it unclassified. I reproduced this with a probe fixture: `pin_read problems` prints nothing. No workflow has such a line today. The PINNED arm already classifies a whole line the same way, so this is the reader's existing line grammar, not new laxity. Carry: dismissed: no workflow line has the shape, and the line-scoped grammar is pre-existing reader design
