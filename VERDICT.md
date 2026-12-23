Fix review: merge e00b0b95e43902221b35c00018bf058c5c795b46

bus-nonce: 597c6cb67d903ba5a807ab1fc75a0702
pending-ci: gate

Signed copy of another review seat's verdict, `probe/pre-4779-e00b0b95` (db92f9ad). Everything below this paragraph is that seat's text, unchanged. The signer checked only this: the pull request's diff is byte-identical at 87939e22 and at this head; it is two files under `tools/site/`, mermaid 12.4.1 to 13.0.0; every package in the new lockfile comes from the npm registry with an integrity hash, and none has an install script; it merges with main 114a0cb4 without a conflict. The signer did not re-run the cloud red's reproduction.

Round 2, a delta review of #4779 against the verdict blocked at 87939e226e1cd5036d8a5bf2ca9e9b53355ede70.

## Question 1: is every earlier blocking point resolved? Yes

- RESULT: that verdict had one block, `ci-red`: `gate` red through `pr-contract`, which refused a Dependabot head while `tests / nightly-status` was red on main's nightly. It reported no code, test or harness defect.
- RESULT: at this head `tests / nightly-status` (2026-12-23T06:14Z), `pr-contract / pr-contract` (07:05Z) and `gate` (07:45Z and 08:21Z) are all `success`. The failures of 21 and 22 December are earlier attempts of the same two runs. `merge_train.py classify e00b0b95e43902221b35c00018bf058c5c795b46 --pr 4779` prints `GREEN ... pending: none red: none`, rc 0.
- RESULT: the pull request's own diff is unchanged. Both heads carry the same `package.json` blob (393e4da4) and `package-lock.json` blob (ddc542f8), and the diffs against each merge base are byte-identical (sha256 99934e3b...). `review_carry.py` still prints `FRESH-REVIEW`, because Dependabot force-pushed a rebase; hence this delta round.
- RESULT: the earlier render evidence (6 of 6 diagrams at 13.0.0, light and dark) therefore still describes this package. Since that head's merge base, `tools/site` has not moved on main, and `pages.yml` moved only in its permissions and an upload-action pin. The render was not repeated here.
- RESULT: `git merge-tree --write-tree` against main 6d0241c58fda0b7e7f0f04a0e8cc9468a754b9e8 exits 0. The diff is two files under `tools/site/`; no `VERSION`, manifest, notes, claim, golden or budget file.

## Question 2: is the red cloud run explained? Yes, by a CPU-time cap that slow machines miss, not by the diff

`ciproxy/4779-e00b0b95` says `1 TEST SCRIPT(S) FAILED` without naming the script. The fixer reported it unidentified. This review reproduced one red script of the same six, on the same tree.

- RESULT: the tree is the recorded one: main 733cc7fc merged with this head gives 6fa3b1ce4aa35c575bc1e3d2b2521731c18afb1f.
- RESULT: `tests/harness_headers.py` on that tree: rc 1 after 353 s, 1 of 112 checks failed: `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound [cpu=310.0s against 240s (50% of its 480s bound)]`. The red run spent 356 s in the same script; GitHub's shard 3/4 took 235 s and the fixer's two green runs 194 s and 217 s.
- RESULT: control, that harness alone on plain main 733cc7fc, without this pull request: rc 0, all its results produced, 278.3 CPU-seconds, so it is over the 240 s cap there too. The cost is there without the diff.
- RESULT: other stand-ins on other pull requests name the same check as failed, among them #4859 (352.5 CPU-seconds), #4844 (287.5), #4847 (263.3), #4854 (247.7) and #4845 (246.7).
- RESULT: the harness measures a heating-model estimator. The diff is an npm version pin and lockfile, which `tests/closures.json` records as read only by `tests/doc_claims.py` and `tests/entities.py`.
- RESULT: on the same tree, `env_drift.py --claims-only`, `closure.py selftest`, `layout.py` and `doc_claims.py` (476 checks) were re-run here, all rc 0.
- Limit: the red run's own log is not on the ref, so that its failing script was this one is inferred from the reproduction and the matching time, not read from it. `tests/entities.py` was not re-run here; it rests on the fixer's green run on the same tree (3256 checks) and GitHub's shard 1/4 (3240 checks, `--sample`, base 80bd02f8).
- RESULT: GitHub's four `tests / fast` shards at this head ran the same six scripts, all ok (job logs read).

## Findings

- Note: harness: the stand-in's RESULT.md does not name the script that failed, so its red cannot be read from the ref. The cap itself is CPU seconds, so it grades the machine.
  Carry: dismissed: tooling note for the round-end proposals (instrument freeze)
- Note: ci: the `Dependabot auto-merge` workflow ends in `startup_failure` at this head, and did so in the 8 latest runs read, on other branches. It is no check run and not this diff's doing.
  Carry: dismissed: repository-wide tooling note for the round-end proposals
- Note: docs: `docs/img/readme/mermaid_figures.json` still records 12.4.1, by the fixer's report. It describes how those PNGs were drawn; not checked here.
  Carry: dismissed: still true of the committed images

## Not run

- The full gate, `tests/entities.py` and the browser render, by this reviewer. Mutation proof does not apply: no production code line is written. pending-ci: gate
- `carry_audit.py check`: not run; the body is Dependabot's and carries nothing.
