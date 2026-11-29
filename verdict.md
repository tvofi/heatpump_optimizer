Fix review: merge 78d71a608cab46716b0ce203acb98462dd742e5b

bus-nonce: 99b9d2555a6808386138f96400ba17d4

Round 1 (first review, full scope; review packet `## Review scope: full`).

## Findings

- Follow-up: two mutants of the new line-wise read survive the committed controls; only the out-of-tree equivalence corpus kills them. They are `_REPLAY_CAP_LINE.fullmatch(line)` -> `.match(line)`, which accepts trailing text after the digits (corpus disagrees on 18265), and `line.startswith("    ")` -> `startswith("   ")`, which lets a three-space line continue the job (corpus disagrees on 4525). `controls()` reports 0 failed under both (ev/mutants.txt). The equivalence corpus is a scratch driver, and only the body quotes it, so the old regex's trailing-newline rule and four-space rule are pinned by no committed check. The code is test tooling in `tests/`; no production path reads it, and only a malformed `tests.yml` would show a difference. Carry: dismissed: test-tooling parser, no production reach; both survivors need a hand-malformed tests.yml, and the named mutants are all killed by committed controls
- Note: figure: the body's driver sha1 `054b35856ce7032398c27fef69fa800f5daa3a12` is not the sha1 of my transcription of the quoted driver (`cccc4423837c935d343ea400a1657c87e8813300`, ev/corpus.py). The difference is likely whitespace or a trailing newline. Its printed figures reproduce exactly at this head. Carry: dismissed: evidence, not a finding

## Evidence

- Head measured: `78d71a608cab46716b0ce203acb98462dd742e5b` (ev/HEAD.txt), from a detached worktree. `tests/replay.py` at this head is byte-identical to the code head 5411fd2bb0 (`git diff 5411fd2 78d71a6 -- tests/replay.py` is empty). The head's own diff against merge base 1059c04 is `dev/programme/delivery/3941.md` plus `tests/replay.py`.
- Merge with main: `git merge-tree --write-tree origin/main 78d71a6` exits 0 (tree 4a9ccfd177c4); origin/main is 1059c04, which is also the merge base.
- Role drift: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- `replay.controls()` at the head: 42 checks, 0 failed. `control:headroom:cap_read_is_linear` reads `read None in 0.000 s` and `reads_the_replay_job` reads `read 45`. `replay_timeout_minutes(REPLAY_WORKFLOW.read_text())` = 60. These match the body.
- Mutation proof, re-run with my own driver (ev/mut.py, ev/mutants.txt; restore verified with `cmp`: `RESTORED True`):
  - old backtracking regex reinstated: FAIL `cap_read_is_linear` (`read None in 1.149 s`; the body has 6.117 s, which depends on the host);
  - blank ends the job: FAIL `reads_the_replay_job`, corpus 22547;
  - first header only: FAIL `reads_the_replay_job`, corpus 21436;
  - job-end test deleted: FAIL, corpus 20452;
  - `strip(" ")` instead of `strip(" \t")`: FAIL, corpus 14660.
  - The two survivors are listed under Findings.
- Equivalence corpus, re-run at the head: `corpus 254400 strings, base matched 55785; head disagrees on 0; null control disagrees on 14660`, rc 0. All four figures match the body.
- My own random fuzz (ev/fuzz.py): 200000 random strings over header, cap, indent, `\r`, `\v`, `\f`, `\x85` and ` ` tokens. The base regex and the head disagree on 0.
- Null control timings, base regex over `"\n  replay:\n" + "    \n"*n + "x"` on this host: n=16 0.009 s, 18 0.036 s, 20 0.146 s, 22 0.653 s (ev/null-control-timing.txt), about 2x per line. That is the body's growth rate, with lower absolute times on this host. Extrapolated to n=23 (about 1.3 s), the 0.25 s bound still holds about 5x below the base; the body says more than 10x, and the body's own host timings give that.
- Scope: `python3 tests/closure.py select --diff 98541868ad` at the code head 5411fd2 prints `MODE: SCOPED -- 4 script(s) run, 30 scoped out` (debug_collect, doc_claims, entities, features). This matches the body. At this merge head the same command prints `MODE: FULL`, because the main merge is in that range.
- Steps 4 and 5: no claim file, golden, `VERSION`, `custom_components/` or `RELEASE_NOTES.md` is in the three-dot diff. Nothing moved, so there is nothing to claim.
- Step 6, class: this is a one-seam class. `replay_timeout_minutes` is the single site of the flagged regex (alert 69), and the body names its two callers.
- Step 14: the diff moves no budget, score, ledger, closures or claim figure.
- Step 16: not applicable, no actuator path.
- Forward-carry: the body says `none`, and none is owed.
- Owed-reds set (`merge_train.py owed-reds`) includes `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing` and `validate / validate-hacs`. `tests / nightly-status` read failure in the packet digest, but it is not in the owed set, so it is neither answered nor a block. The body's `## Red checks` answers the CodeQL `py/redos` alert. CodeQL / Analyze (python) is success at this head.
- CI: `merge_train.py classify 78d71a6 --pr 3941` exited 0: `GREEN 78d71a608cab46716b0ce203acb98462dd742e5b pending: none red: none` (ev/classify.txt).
