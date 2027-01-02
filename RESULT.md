Fix review: request-changes 387f073caf9c9e6bc56fbd9117f550cf445e0aee

# R13-CHECKS-SAY-RED, first review, over main 33fe6194ce6a

The repair holds on what the finders measured, and it puts no new red on main or on the healthy branches tried. Two of the
faults planted for this review stay green, each against a sentence of the body or of a check's own name. Both are small.

## Changes requested

1. **A status lost in a pipe is still green for most programs.** `tests/entities.py:_lost_status` is named "no workflow step
   pipes a program's status away", and the body says "a pipe without `pipefail` is refused in every workflow". `_PIPED` knows
   five words: python3, node, bash, git, timeout. Planted in the real file: the required job `tests / typing` with
   `.venv-typing/bin/python tests/typing_ruler.py --mypy --emit ... | tee x`. Its step has no `pipefail`, so the job is green on
   a red ruler, and the check is green too. Accepted the same way: `npm test | tee y`, `gh api x | tee y`, `./tests/run.sh | tee y`,
   `env X=1 python3 a.py | tee y`, `if python3 a.py | tee y; then`, and `python3 a.py | tee y  # pipefail` (the word is looked for
   anywhere in the step). Null: `python3 a.py | tee y` is refused, and today's workflows are clean: a scan for any program left of
   a pipe finds 13 lines without `pipefail`, all of them base64, tr, sed, a case arm or a report.
   Wanted: any program left of a pipe but a named few (echo, printf, those encoders), an interpreter by path, `pipefail` read from
   a `set` line and not from a comment, and the typing step as a plant.
2. **The wrapper judges its own self-test.** `tools/ci/selftest_step.sh` is the shell of the step that runs
   `selftest_step.sh --self-test`. Planted: the last line of `judged()` made `exit 0`. That step prints
   `selftest_step self-test: 25 checks, 18 failed` and exits 0; `selftest_scope.py --self-test` prints `176 checks, 2 failed` and
   its step exits 0; a step whose program exits 1 exits 0. From a plain shell the same self-test exits 1. So one line can turn
   every self-test step green, and the step that would say so is among them. The shape stood on main; this branch rests the
   tally, and the self-test steps of the other workflows, on that one file.
   Wanted: the wrapper's self-test (and `selftest_scope.py`'s, which drives it) started once by a plain `shell: bash`, with that
   step named as the one exception in `_untallied`.

## Second reader's open points

- `11/12 passed` at exit 0 reads as good: confirmed, and so do `FAIL b` rows with no summary, and a failed count that is not the
  last line. **Not blocking.** A program must have lost its own exit status first, which main passes as well; rows holding FAIL
  cannot be refused, since good self-tests print planted ones; and the body claims only "a last line that counts a failure". One
  tool prints that form, `agreement.mjs` ("SELF-TEST 11 of 12 probes held").
- Finding 6, the control for "no version edit" in `prepr.sh`: **not blocking, already on main.** Its self-test there drives an edited
  VERSION, a manifest edit hidden by an attribute and by a textconv, and a passing control, and asks for the refusal's words.

## Finder harnesses, base and head

| harness | base | head | null |
|---|---|---|---|
| s3/tally.py | 40 of 146 | 2 of 149, both the harness's own doing: it empties the wrapper itself, and it stubs `bg_wait`, which `prepr` is judged by | unedited steps pass |
| s3/mutation_green.py (dropped argument taken out at the head) | 4 of 4 | 0 of 4 | a green baseline goes on |
| s3/train_mandate.py (commit repinned) | 3 of 5 | 0 of 5 | unedited rc 0, a live mandate admitted |
| s1/verdicts.py --with-controls (commit repinned) | 3 of 3 with a control | 0 of 3 | green input accepted |
| s6/hook_verdicts.py, its five mutations run through prepr's own rows | not run | 0 of 5 unheld | 20 of 20 rows pass unedited |
| s6/rot_absent.py, all fixtures deleted, prepr's own rows run | not run | 0 of 20 hold, 20 of 20 once put back | the same |
| s7/nightly_fail_open.py | 6 lanes | 0 | --nofault 0 and 0 |

Also planted: `policy_lint.mjs` made to exit 1 with another text. All 20 refusal rows go red, so none is held by just any red.

## Faults planted for this review, in real checks at the head; each green again once taken out

| fault | result |
|---|---|
| a required job whose command is `true` (wave-script), or whose program is piped away (coverage, fast) | red |
| a self-test step taken out of the wrapper | red |
| `self_test()` returns 0 at once: `codescan_wait.py`, `size_durations.py`, `prune_refs.py` | red, NO TALLY |
| `budget_raise_gate.py` drops `main()`'s status at its entry line | red in `entry_exits.py` |
| `role_pack.py` stops with another text before its refusal | red in `entry_exits.py`: the green command is asked first |
| the typing ruler piped | **green**, change 1 |
| the wrapper's `judged()` exits 0 | **green**, change 2 |
| `tools/ci/gate.py` drops `main()`'s status at its entry line | **green** in its self-test, `refusal_sites.py` and `entry_exits.py`; `tests/entities.py`, run with this fault and the one above in the tree, had passed its rows on the gate and the wrapper with no red when this was written; see notes |
| a required command kept but dead: `false && ...`, `... || true`, `else echo ...`; `if: false` on the job | green in `_req_defects`; the last is caught by `gate.py`, which reads a skipped required job as red |

## The falling list

Red: a new refusal in `shards.py` with no arm; the same with its entry added to the list (RISE); an entry added for nothing; a new
tool with a refusal and no self-test, also when it writes itself on `no_control`; the list file deleted.
Green: a new refusal in a tool already on `no_control` (`app_mint.sh`; printed and counted, as documented); and, **printed
nowhere**, a new refusal in a function named `assert_owner`, or in a file whose name holds `selftest`, `_fixture` or `_mutant`.

## Null control

- main with this branch: `refusal_sites.py check` rc 0 (10 touched, 9 held, 1 in a tool with no control).
- A card branch (4 files) and a text branch (117 files), each merged on the head: `refusal_sites.py check`, `selftest_wiring.py --check`,
  `entry_exits.py --self-test` all rc 0, the list unmoved.
- A docs branch that also edits `bus.sh` and `review_packet.py`: wiring and exits rc 0; `refusal_sites.py` rc 1 on three refusals that
  branch writes in those two tools. One has no arm, which is the new rule at work. The other two were not driven, as `bus.sh`'s self-test
  passed 900 s on a loaded box; on GitHub that step takes 3 to 4 minutes, so this is not counted as a red.
- `brief_lint.mjs`, which now reads the newest roster too: rc 0 on the tree, and rc 0 with the roster branch's file.
- The mutation lane, red now on a red or timed-out baseline: 31 finished lanes of pull requests, 27 green and 4 red, hold no
  INCONCLUSIVE one, so none would have turned.
- No required check added, so none is owed in return.

## Workflows, line by line

No trigger and no permission changed, no `continue-on-error` added, no job made skippable. The new step that grades the audit scopes
only warns, on main's record job. The nightly record refuses a night without the gate's decision.

## Body

The issue list, the code-owned paths and the figure 991 match the change. No file under `custom_components/`, no VERSION, manifest,
notes heading, budget or claim file moves. Two sentences to mend with the changes: the pipe sentence of part 2, and `0 of 149` for
`s3/tally.py`, which with the finder's own harness reads 2 and a reason.

## Notes

- Note: entry-line: about 150 Python tools hand `main()`'s status over in the `__main__` line, which `refusal_sites.py` leaves to
  `entry_exits.py`, and that table has rows for ten programs; `gate.py`, the one required check, is not among them. Main has the same gap. Carry: R13-OWNER-PROPOSAL-TRIAGE
- Note: hidden-by-name: 29 files with 110 refusals are left out by name, `selftest_scope.py` (17), `selftest_wiring.py` (2) and
  `gen_device_fixtures.py` (9) among them; neither the docstring nor the output says so. One sentence and a printed count would do. Carry: R13-OWNER-PROPOSAL-TRIAGE
- Note: dead-command: `_req_defects` reads that a command stands there, not that it can fail. Carry: dismissed: the finding was an
  emptied job, which is now red, and a reader of a code-owned workflow sees `|| true`
- Note: time: the self-test job took 49 to 68 minutes in three recent runs against a limit of 75, and `check` may use 25 more; a diff
  that touches refusals in `bus.sh` or `merge_train.py` can meet that limit. Carry: R13-OWNER-CI-TIME
- Note: carry-route: three carries name `#4731`, an issue and not a group. Carry: dismissed: the issue is open and lists its members
- Note: fix-review.md: the duty it drops needs the owner's approving review, which the body names as pending. Carry: dismissed: the
  review on the pull request is that step

## Not run

The builder's whole gate. `s1` and `s4` to `s5` enumerators beyond the rows above. The workflows themselves on GitHub.

RESULT requested_changes=2 count
