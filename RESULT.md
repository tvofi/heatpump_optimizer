Fix review: merge fc0f6f26418091b4876c8c7273fa6a7b887d2cc1

# review-r13-p3-survivor-tests

Round 1. Main at 2c64fe34c4; merge base d031a145ef. Nothing blocks; the notes are at the end. My mutants, timer and probe are the reviewer's own, not a finder's; each is stated here so it can be repeated.

## 1. Test-only: yes

The diff touches `tests/guard_pins.py` (+19), `tests/harness.py` (+30 -2) and `tests/structure.py` (+75). No production line, budget, fixture, claim file, `VERSION` or ledger. The `structure.py` lines are all inside `unsettled_row_self_check`; the ratchet's rules are unchanged.
`harness.py` is shared by 33 closures, so its skip changes what every suite's fake services do. The gate in point 4 ran them green.

## 2. Each new check can fail, for its own reason

Unchanged code: 101 of 101 self-check cases pass, and 9 of 9 in the pin function. "Only" means no other case failed.

| check | builder's mutant | my second wrong value |
|---|---|---|
| swap A | PR-local row measured at `line`: only swap A fails | at `base^1`: fails, with 4 earlier cases |
| swap D1 | repair arm at `upstream`: only D1 fails | cap = the table's own number: D1 and D2 fail, with 1 earlier case |
| swap D2 | repair arm at `line`: only D2 fails | repair arm at `base^1`: D1 and D2 fail, with 1 earlier case |
| swap E | raise check reads `line_table`: only E fails | `>` to `>=`: E fails, with earlier cases |
| #3800 pin | skip removed: fails | six more, each fails it: fake not given the states; `unknown` for `unavailable`; `off` skipped too; list left unfiltered; whole call dropped when one target is down; string skip not recorded |

- No production formula is repeated. The swap cases drive the real `ratchet` in throwaway repositories and expect literal numbers.
- None passes without its subject running: each swap case needs rc 1 and its exact FAIL line, and the pin needs two handler calls with their targets, two records and one skip.
- The skip matches the installed Home Assistant: `helpers/service.py` drops entities that are not available and returns None when none is left. `homeassistant.turn_on` re-dispatches per domain, so it skips as well.

Two of my mutants survive the new checks: notes 1 and 2.

## 3. Time added

- Structure self-check (run by `entities.py`), two alternated runs each while the gate was running: CPU 14.2 and 15.0 s at base, 18.6 and 17.5 s at the commit. About 3.5 s CPU more. Wall 35.6 and 28.8 s against 45.8 and 31.3 s, too noisy to quote a difference.
- Guard pin: 5 ms in one run.

## 4. Gate, structure, merge

- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=<merge base> ./tests/run.sh`: rc 0, 37 scripts passed, 10 scoped out (not a full gate). Guard pins 1205 of 1205.
- `tests/structure.py`: rc 0, 30 ok lines, 0 FAIL. Also passes on the commit merged with main (prepr's merged-structure step).
- `git merge-tree --write-tree origin/main` with the commit: rc 0, tree cdb62d6292. Main has changed `tests/guard_pins.py` since the cut, so I ran it on that tree: 1207 of 1207.

## 5. BODY.md

It names this head, and its mutation claims hold as written. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 prepr.sh BODY.md`: rc 1, with one refusal, `pr-body`, one error line: the box under `## Contribution licence` is unticked. The code-keyed steps were skipped by rule. The red history was not read here.

## Notes

Note: test-gap: 1. The survivor the builder left unexamined is reachable. With the raise check reading the table at main's tip, in place of `base_table`, all 101 cases pass. I added one step to swap E: after S1 lands, main re-records the row from 190 to 150 (`table(**{key: 150}, recorded_at=<S1's landing>)`, commit, `main_is`). Then the unchanged ratchet refuses S2's growth (rc 1, `190 > 150 (+40)`) and the mutant passes it (rc 0, `ok 190 <= 190`). The shipped rule is right; only the case is missing.
Carry: R12-CLASS-CLOSE-GOV

Note: test-gap: 2. No check covers a list whose targets are all unavailable. With `if target and not kept` turned off, the pin still passes, and the fake would dispatch an empty target list.
Carry: #3800

Note: fidelity: 3. With `return_response=True` and no available target, Home Assistant raises `HomeAssistantError`; the fake returns None. `coordinator.py` calls `weather.get_forecasts` that way, so a test of an unavailable weather entity would see the wrong failure. Before this commit the fake did not raise either.
Carry: #3800

Note: wording: 4. Swap E's name says "not main's lifted number", but the lifted 190 is what the merge-base table holds; its mutant reads the older 150 on main's line.
Carry: R12-CLASS-CLOSE-GOV

Note: body: 5. The licence box must be ticked by whoever submits before a pull request can pass the body check.
Carry: dismissed: submitter's own certification
