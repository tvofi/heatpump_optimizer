Fix review: blocked 262a3d3e7b820dcf59fbd301b08d8be9b510f390 ci-red: governance / instrument-self-tests red at the head (2 steps), inherited from base 44bcd60824 and fixed on main by c1a4f2e18e; re-run on current main owed

bus-nonce: e4772c6ab5938cd4ed708c2ce6d93cc7

## Block

`merge_train.py classify 262a3d3e7b --pr 4213` exits 1: `RED ... pending: gate red: none introduced: 2`. It names `Show a planted owner-only canary reaching no public path of the audit pipeline` and `Show the self-tests outside tools/audit/seat/ refusing their own fixtures`, both from job 148906840735 (run 48442901689, attempt 2, failure at 01:17Z). A red head takes no merge verdict (C8). These reds are **not caused by this diff**, which adds two prose files under `dev/programme/`:
- Both failing commands fail identically at base 44bcd60824, without this PR. `owner_only_channel.py` prints `FAIL SCOPES null: the planned shape ... passes check_scopes`, and `check_scopes.py --self-test` prints `SELF-TEST FAILED (accepted: owned twice False, unowned False ...)`. See `ev/wtb-*.tail.txt` beside `ev/wt-*.tail.txt`.
- Both pass at current origin/main d30c3c1c4c (`OWNER-ONLY CHANNEL HELD`, arms=48 failed=0). The fix is main's hotfix c1a4f2e18e ("audit: re-cut D5 seat s10, moving dev/audit/harnesses/** to s2"), the only commit touching the harness, check_scopes or scopes.json in 44bcd60824..d30c3c1c4c.
- Both pass on the head merged onto current main (synthetic merge 60d1dd4fb7, not pushed): owner_only_channel rc 0 and check_scopes --self-test rc 0.
The re-run job 148898704310 (run 48470211435) was in_progress at 04:57Z. If it concludes green, this review carries: every content step below is complete, and the head needs nothing from its author. A re-dispatch can read this verdict's `## Evidence` and return `merge` once classify reads GREEN.

## Evidence

- Round 1 at this nonce. An earlier fire at nonce 3a1de05f returned `blocked ci-red` on this same head.
- Scope: the three-dot diff at 262a3d3e7b adds `dev/programme/triage/r11-fold-in.md` (159 lines) and `dev/programme/delivery/4213.md` (1 line). Nothing is under `custom_components/` or `www/`, so the D12 matrix is not reached.
- Mutation proof (step 1): there is no production line. The round note's `vacuous_probe.py --head 262a3d3e7b --base 44bcd60824` printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Scoped gate: `tests/closure.py select --files <the two paths>` printed `MODE: SCOPED -- 0 script(s) run, 40 scoped out.`, matching the body.
- Null control: the body's command printed `IDENTICAL` at the head.
- Steps 4 and 5: the diff touches nothing in `tests/golden/`, the claim files, `VERSION`, the manifest or `RELEASE_NOTES.md`. Step 14: the PR moves no budget, ledger, closure table, INERT entry or golden.
- Step 13: `git merge-tree --write-tree origin/main 262a3d3e7b` exited 0.
- Step 7: the PR head read by REST is 262a3d3e7b820dcf59fbd301b08d8be9b510f390, which is the SHA reviewed. Author is `hpo-author[bot]`.
- Step 8: I spot-checked 11 tree-answerable figures at 44bcd60824 and they re-derive (`ev/figure-spot-checks.txt`). The ledger, beat-journal and review-ref minute figures are out of tree and not verified.
- The packet's `head-ready` refusal is this cloud seat's GraphQL 403, not a defect of the head.
- `tests/entities.py` could not import `homeassistant` locally, so CI's `tests / fast` (success) is cited.

## Findings

- Note: figure-unverified: two of the record's figures did not re-derive under my own reading at 44bcd60824. For "158 merges, 17 to 23 a day" (2026-12-03..09), first-parent merges by UTC committer date give 160, with per-day counts of 38/37/14/18/21/8/24. For "roster_queue.py (3)", `--since=2026-11-15` gives 2. The record does not state its window or timezone. Carry: dismissed: a figure in a ruled triage record, paperwork under C5, no later stage reads it as a precondition
- Note: body-stale: the Null control section says the three-dot `--stat` lists one file, but at the head it lists two (the record commit 262a3d3e7b, disclosed in the Head section). Carry: dismissed: body wording, settled by the head section's own disclosure
- Follow-up: classify --pr labelled as INTRODUCED two self-test reds that reproduce identically at the PR's base without the diff. They came from a run merged onto the base while main itself was red, and a prose-only diff falls under the rule's "all if unread" scope. Each PR whose CI ran in that window reads RED until a re-run. Carry: dismissed: the instrument followed its stated rule (`defect-root-cause.md`, all if unread); the cure is the re-run on current main, already in progress
