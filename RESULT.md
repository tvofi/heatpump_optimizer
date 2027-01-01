Fix done: e8222f7e22c60c2e61c053191f6b723c37f13f4a

Code: `handoff-wip/r13-docs-change-first`, two commits on top of 24e4a25e47. `BODY.md` and `TITLE.txt` are beside this file. No pull request and no comment.

## Repairs

- B1: the keyed set's ref is named under "What to reuse" in `dev/audit/README.md`, outside the playbook section; the closure step points there and says the orchestrator has the replay run.
- B2: an outside reviewer runs "steps 1 to 17 and 19"; one sentence with the line in `docs/CONTRIBUTING.md`.
- B3: a reason with a word in it posts, whatever its first character or the case of `none`; `none: none`, `none: ---` and `none: <why>` are refused. Rows in the bus self-test.
- B4: one check each for the handoff dispatch's note, a whole-change packet scope in a later round, and a relayed verdict.
- Notes: the four wording notes of section 1; a file gone from its path owes the line; `tools/ci/selftest_closures.json` owes none; the move check's second file now changes; the body names the misses that stay.
- Found on the way: the placeholder regex in `review_packet.py` was a second copy of one in `owed_unactioned.py`, which CI's wave-script agreement lane refuses (`ci_predict.py --self-test`: 5 failed at 280e42bc07, 0 on the merge base, 0 at the head). It is a string test now.

## Mutation proof

Each of seven repairs removed or bent alone turned its check red: handoff note, reviewed head kept against a whole-change scope, relayed exempt, old reason rule, rename rule, generated-table exemption, `name in had`. Run at 280e42bc07; the later commit touches only the placeholder test.

## Last lines at the head

- `bus.sh --self-test`: bus self-test: 356 checks, 0 failed
- `review_packet.py --self-test`: review_packet self-test: 175 checks, 0 failed
- `cloud_relay.sh --self-test`: cloud_relay self-test: 601 checks, 0 failed
- `cloud_dispatch.py --self-test`: cloud_dispatch self-test: 272 checks, 0 failed
- `ci_predict.py` self-test step: ci_predict self-test: 0 failed
- `brief_lint.mjs`: rc 0, REPIN ok
- `policy_lint.mjs`: rc 0, FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes
- `rules_sync.mjs --check`: RULES-SYNC ok: every generated rule is the generated form of its source
- `structure.py`, `closure.py no-copies`: rc 0; `comment_ratchet.py`: comment_ratchet: OK
- `tests/doc_claims.py`: ALL 493 checks PASSED

## Self-tests by recorded closure

Every step whose recorded closure holds a changed file was run from its `governance.yml` command, at 280e42bc07; all passed except `ci-predictor`, answered above. The `prepr.sh` self-test ended: 637 passed, 0 failed. After the later commit, which touches `review_packet.py` alone, only the checks listed above were run again.

`selftest_scope.py select` answers `MODE: FULL` for this diff (the closure table is a gate file): CI runs every step. The scoped gate of `tests/` was not run here.

The body lint's red history was not read here.
