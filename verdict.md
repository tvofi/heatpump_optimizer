Fix review: merge 2b1930a90cc5a34502cfbd9e812aa5ac54024f30

bus-nonce: 18cd058f51b9ce02a15f66253577206d
pending-ci: gate

Round 1 (first review of #4257; no prior verdict). Full scope.

## Findings

- Note: carry-control: brief item (4), blast-rank batch order in `tools/audit/seat/merge_train.py`, is unbuilt; the carry landed on `origin/handoff/audit-r11-roster` in R11-TRAIN-THROUGHPUT-P2's `carry` list (items 8ffdacdb, 8f089ac0) but states no control as a precondition, only that the prototype is off origin. Carry: R11-TRAIN-THROUGHPUT-P2
- Residual: targeted mutant M5 survives: deleting `rc == 1 and` in `merge_verdict`'s no-verdict branch leaves the self-test 72/72 green; no row feeds a non-1 rc whose first line holds a `NO_VERDICT` reason. Equivalent in practice: `posted-verdict` prints those reasons only on its rc-1 return, and an uncaught crash's first line is `Traceback`, matching none. The row labelled "a crash (rc 2, a traceback)" names an rc Python does not use for an uncaught exception (1), which changes no outcome. Carry: dismissed: equivalent in practice, no reachable output distinguishes it
- Out of scope: the brief's source replay attributes 9 of 12 lost merge verdicts to this bot; the other 3 seams are not enumerated here. The replay is outside the tree, so this seat cannot measure them, and brief item (1) scopes the class to the merge-main bot. Carry: dismissed: unmeasurable from this seat, the replay is off origin and the brief scopes item (1) to the bot

## Evidence

- Head: PR head read live by REST `pulls/4257` is 2b1930a90cc5a34502cfbd9e812aa5ac54024f30, the body's `## Head`. Diff (three-dot from merge base 34f1196f9e): `tools/pr/merge_main_bot.py` (+140/-16) and `dev/programme/delivery/4257.md` only. Roles dir unchanged between merge base and origin/main.
- Step 1 mutation: `mutant_run.py --diff <base>...HEAD --path tools/pr/merge_main_bot.py --cmd '<self-test>'` (ev/mutant_draw.txt): production survivors exactly the body's two, `:243 RETURN_DEL` (implicit None, equivalent) and `:296 CONST_SWAP` (pre-existing `fetch=True` default); the rest are self-test lines. Hand mutants (ev/hand_mutants.txt): M1 held-branch deleted, M1b unread-branch deleted, M2 head compare forced True, M3 plan_pr verdict wire dropped, M4 plan_one verdict read replaced by "", M6 a NO_VERDICT reason dropped: each reddens the self-test on the row naming that behaviour; M5 survives (Findings).
- vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Step 2 harness: no finder's harness is named (instrument group, packet `Finder's harness: none named`); the self-test is the fixer's. Self-test at head: 72 checks, 0 failed (ev/selftest_head.txt); base file: 48 checks.
- Step 3 null control re-derived live: `merge_verdict` over every open PR (ev/live_verdict_read.txt): 18 open now (body: 22 at authoring, a snapshot), 18 read `''`, 0 held, 0 unread. #4224 at 0954f0664a49 reads `comment 7612009375` (the positive control); `posted-verdict 4224` prints `VERDICT 0954f0664a49f5f31d1e17ea992c5b6515b2bf5f 7612009375`.
- Fail direction checked against the train's reader: every `NO_VERDICT` substring is one of `posted_verdict`'s rc-1 returns (none, unposted, superseded, a non-merge newest verdict, a stale merge verdict); `stale merge verdict undecidable`, unreadable comments/bus, a `Stop`, and a missing allowlist all fall to None. In CI the bus registry is absent, so a merge verdict with an older blocked verdict at the same head reads undecidable, None, `skip-verdict-unread`: closed, the same outcome as held.
- CI environment: `merge-main.yml` runs `python3 -I` on 3.13 with `persist-credentials: false`; the repository is public, so `git ls-remote`/`fetch origin verdict/<n>` need no credential, and GH_TOKEN with `pull-requests: read` reads issue comments. `merge_train.py` puts its own directory on `sys.path` (line 306), so `-I` (which implies `-P`) does not break the `proof_watch` import; verified under `python3 -I` here.
- Merge-turn absorb: the train's step 1 recarry runs `remerge_main.sh`, which installs both merge drivers through `pr_args.sh` (`env_drift.py --install-merge-driver`, `ledger_merge.py --install`), so a verdict-held head left DIRTY on a driver path is absorbable at its turn.
- Steps 4/5: no golden, claim file, `VERSION`, manifest or notes heading in the diff. Step 6: no `custom_components/` or `www/` path, so no D12 axis is reached; the brief names one seam (the bot), no enumeration rule owed.
- Step 13: `git merge-tree --write-tree origin/main <head>` rc 0, no conflict.
- Step 14: no budget, closure, ledger or score file moves. `tests/structure.py`: STRUCTURE RATCHET PASSED. `tests/closure.py select --diff <base>`: `MODE: SCOPED -- 0 script(s) run, 41 scoped out`, as the body states.
- Figures: self-test 72/0 re-derived; live read re-derived at 18/18 (body's 22 was the open set then); closure and structure lines re-derived.
- Step 16: no actuator path.
- CI (step 11): `merge_train.py classify 2b1930a90cc5a34502cfbd9e812aa5ac54024f30 --pr 4257` polled from 19:29Z to 20:08Z, each read `WAIT ... pending: gate red: none` (rc 3); no red at the head, so no `## Red checks` answer is owed. Still running at return: instrument-self-tests, closure-scope, codeql js, budget-raise-gate, nightly-status. `review_packet.py` refused `head-ready` because the GraphQL head read is blocked from this seat; the head was re-read over REST.
