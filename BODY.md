Round 11 left steps short of their universe because one seat was handed more rows than a seat examines. Card E12-COVERAGE asks scopes.json to give each such step the seats its universe needs, and the dispatch to name every bundle the D15 universe lists.

| step | round 11 | cut | cause the row gave |
|---|---|---|---|
| D11.M4, D11.M5 | 66 of 229 | five seats, by tool family | seat capacity |
| D2.M5 | 19 of 29 | a seat of its own (D2-s4) | one seat held M3, M4 and M5 |
| D7.M7 | 78 of 95 | a seat of its own (D7-s4) | one seat held M1 and M7 |
| D3.M2 | 23 of 258 | a fourth seat, and boxes B14 to B16 that hold only D3 | mutants per hour on a shared box |
| D15.M1 | 1 of 2 | `debug_bundle` takes a list, labelled by install | the task named one bundle |

- **The carried item.** `audit-find.js` hands every seat that owns a step each item the round before left, and the ledger kept an item if any owner answered `not_reached`. An item outside a seat's own cells could therefore never clear. PR 4803 deferred the D11 split on this. `leftUnreached` drops an item once an owner examined it. D0, D5 and D6 already share steps, so the defect is live there too.
- **D11's universe** now holds every `tests/*.{py,mjs}`: the gate scripts D11's inventory prints were in no D11 cell.
- **D3's rate.** Round 11 drove 309 mutants on a box running one D3 seat and 23 on a box shared with two other heavy seats. Seats added to shared boxes would not have reached the universe, so the cut adds boxes.
- **D3's split is by step, then file.** D3-s4 takes M2 to M4 on 38 of D3-s3's files; s3 keeps M1 and M5 on all of them. Survivor and triage rows name `debt:D3-s3` as the owner of those modules, and `tests/entities.py` refused two earlier cuts that moved whole files; with this one s3 still covers each module and no row changes owner.

Card clauses this leaves alone:

- D5 and D6: their re-split stays with the start evaluation, by the group's brief.
- D14.M3 and M4: the classes whose census reads GitHub are R12-HARN-D14-GH's, whose reader writes a file the seat reads.
- D15.M9 is R12-EVAL-REGRET-INSTALLS', and D15's brief is R12-HARN-D15-INPUTS'. D12.M1 is card E12-D12.
- D1.M5: round 11's row records a harness stop. The card asks for a re-run at the baseline, not a cut.
- D0, D4, D8, D9, D17 and D12.M2 to M5: carried by the ledger, no cut.
- No brief text changes, as the card states.

`audit-find.js` is outside the group's file list. A seat scopes.json adds and BOXES does not place stops the dispatch, so the two change together. R12-INSTR-D5-SEAT-CONTINGENT also names the file; it runs only when a D5 seat reads over `ledger.max_units`, and none does.

Alternatives: spreading D11.M4 and M5 over s1 to s3 adds no seat but gives rows to seats that already hold M1 to M3 whole. Handing each carried item only to the seat holding its cell needs a path in every item, and items are free text.

No production file changes, so every supported setup (no DHW, one zone, several zones, combi tank, separate tanks, hybrid) behaves as on main; no cell differs.

## Head

`880f9721cfb99f4556ec90cf6282255bc3cfb77b`: the pull request's head `753dab77fcfb75f32709cc70974715ce3a98ce45` with `origin/main` at `957fc661c1dac3969162e424fc1157738c600bd5` merged in. No hunk was resolved by hand. `tests/closures.json` is the one file both sides changed; its merge driver merged two `inert_reads` lists as sets, and the merged file, read back against both parents, holds every entry either side added and lacks none. The other six files are byte-identical to the previous head's.

Every proof, control and figure below was re-run on this head's tree.

`PRE-PR: 880f9721cfb99f4556ec90cf6282255bc3cfb77b 000000000000000000 rc=0 elapsed=87s` (scoped: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`; its log lists the code-keyed steps as skipped, so no receipt ref is written)

## Mutation proof

`node tools/policy/check-wave-script.mjs`, one edit to `.claude/workflows/audit-find.js` at a time. `mutant_run.py --list` draws no mutant from this diff (it draws `.py` lines outside `tests/` and `dev/`), so these are by hand:

- `&& !examined.has(x.item)` removed from `leftUnreached` (main's behaviour): red, `a carried item of a step 2 seats own (D0.M4) leaves the ledger once the seat holding its cell (D0-s3) examined it`.
- `...again` removed: red, `...and stays, once, when no owner examined it`, and `a carried item answered not_reached stays in the ledger under its original words`.
- the `B16` line removed: red, `D3-s4 is in 0 box(es), not exactly one`.
- the path test loosened to accept anything: red, `one relative path in the list refuses the run`.
- only the first bundle named: red, `every bundle of a list reaches the D15 finders, under its label`.

Main's `scopes.json` and `audit-find.js` handed to the capacity harness: `RESULT over=6`, exit 1.

## Null control

- Unmutated, the same check exits 0. With the new carry test on main's driver it is red on that one test alone, and `...and stays, once, when no owner examined it` is green there.
- The capacity harness marks one row over for each of D2-s3, D7-s1, D11-s3 and the three boxes D3 shared at main, and none at the head.
- An overdue item (a step's `rotate` bound) is still refused in each seat that leaves it. No step of `rotation.json` declares `rotate`, so that arm is unreached.

## Figures

- rows per seat or box against what one examined in round 11: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_seat_capacity.py` prints `RESULT over=0`
- the scopes partition: `python3 tools/audit/check_scopes.py --repo . --ref HEAD` prints `ok` on every dimension
- seats and boxes: `node tools/policy/check-wave-script.mjs`, its `boxes` line
- D15's universe: `python3 tools/audit/enumerate.py d15-installs`

## Red checks

- `gate`: red at the previous head `753dab77fc`, and no check of this diff failed in it. In run 51392388843 (`CI edit`), jobs 158967185674 and 159079889445 hold one refusal, `FAIL prelude: cancelled`: that run's `prelude` was cancelled before it started, so it tested nothing, and a re-run of `gate` alone repeats the refusal. Job 158854108741, the first attempt of run 51398260201 (`CI edit`), only waited for run 51392365945 (`are still being judged; their gate decides`). Runs 51392365945 (`CI code`) and 51398260201, second attempts, end at that same head with `gate` green. No commit repairs this, because nothing in the diff was wrong; the new head gets runs of its own. No cheaper detector exists: the red reports a cancelled run, not a defect a local check could find.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: main's, not this diff's. It points at a template environment in `tests/entities.py`, a test file this pull request does not touch, and it was reported on this pull request because its last scan ran on a merge with a main that still had the line. #4875 (`711a6b59b8`, merged as `d92805c868`) repaired it on main, where the alert is marked fixed since 2026-12-23T20:22:57Z, and this head contains that commit. The next scan of this pull request is expected to close it here too. Cheaper detector: `python3 tools/pr/local_alerts.py` lists such alerts before a handoff; none beyond it is proposed.

## Forward-carry

- `dev/audit/rounds/round12/finder-cut/README.md`: `seats.py` prints empty box, placement, model and window columns for a seat round 11 did not have, and exits 0; the runbook now says where each comes from. Control: a seat round 11 had prints every column. Carry: dismissed: landed in the runbook the dispatch reads

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
