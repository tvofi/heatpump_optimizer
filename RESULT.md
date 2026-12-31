Fix review: blocked 12b9456800e8289e0aa52a8afc2672ef95ec4d27

# review-r13-ci-time-3

**Do not merge `tools/ci/blocks.py` yet.** When the script has been edited, which is the normal pull request, four lanes and `join` can all be green while the whole script is red. I showed this on the real `tests/features_plan.py`. No CI job uses the program yet, so nothing is broken today.

**The three notes of the earlier review are closed correctly.** They can merge now as a change of their own.

Range read: `34f4e108b4..12b9456800`. That is main joined at `5414289cc4`, then five commits of the builder (8 files, 935 lines added, 898 of them `blocks.py`). It merges cleanly with main `1af297f6c8`. All programs in `harness/` are mine.

## The result that blocks

I added two lines to the first section of `tests/features_plan.py`. They set `freq_control.FREQ_WATCHDOG_TICKS` to 4 and never put it back.

| run | result |
|---|---|
| the whole script | red: 1 of 690 checks fails ("freq watchdog: ...") |
| four lanes from the recording of the unedited script | all exit 0, no failing check |
| `join` | "4 lanes are the whole of tests/features_plan.py", exit 0 |

Two clock values were set to "not compared", as the builder's twin recording does. I set them by hand and made no twin. Without that, lane 4 and `join` refuse, but only for the clock value `_uf_plan`. The planted fault is never named.

**Null control:** the unedited script gives 690 checks whole and 690 in lanes, none lost and none new. Only that clock value differs.

## Findings that block

1. **A new side effect outside the script reaches no other lane.** `tools/ci/blocks.py:511` and `:567`: statements that every lane must run come from the recording only. A statement the head adds is in no recording. `:244` also drops imported modules from what a statement writes. The body says an edited statement "is linked to everything it can reach"; that is not so for a repository attribute or an environment variable.
   Smallest repair I see: a lane goes red when an edited statement leaves something outside changed. Not tried.
   Carry: R13-OWNER-CI-TIME
2. **After any edit, `join` no longer looks for lost checks.** `:668` empties the list of expected checks as soon as the script's text differs. I took all 690 check lines out of the receipts of the edited script: `join` found 0 faults. The same on the recorded text: 690 faults. In small scripts a check in an unedited section vanished in silence, one that fails in the whole run included. The body lists "a lost check line" as refused, without this limit.
   Smallest repair I see: keep comparing the sections the head did not touch. Not tried.
   Carry: R13-OWNER-CI-TIME
3. **State kept inside a repository module is not seen, even without an edit.** `:314` notes only which object a module attribute is, not what it holds. A table filled by an earlier section is therefore no link, and the later check passes on an empty table with no input difference. `tests/case_select.py:438` already includes a container's length and members.
   Carry: R13-OWNER-CI-TIME
4. **A receipt does not say what was run.** `:489` holds the script's text, but not the tree, the recording, or whether `--no-inputs` was given. `join` accepted lanes made from two versions of the code under test, and lanes that compared no inputs. The `closures` receipts do carry the tree.
   Carry: R13-OWNER-CI-TIME
5. **The selftest leaves much of the program unwatched.** The builder's 29 mutants are red here too. Of my 17, 16 survive. The most important: `join` always exits 0; a section counts as ended after its first statement; an early `sys.exit(0)` counts as an end. I did not check whether each of the others changes behaviour. List: `harness/mutants.txt`.
   Carry: R13-OWNER-CI-TIME

## Your five questions

- **(a) Lose, double or reorder a check?** Lose: yes, findings 1 to 3. Double: a section in two lanes is refused, but an extra check line inside a section is not. Reorder: no, a lane keeps the script's order. A section that grows is cut normally, and a script that raises half way is red.
- **(b) Does a lane that ends early read green?** With `sys.exit(0)` it is red. With `os._exit(0)` the lane itself exits 0 and writes no receipt; `join` then refuses the missing lane. If an old receipt lies at the same path, `join` accepts it. A fresh runner has none.
- **(c) Joined whole, and one missing?** A missing lane, a lane twice, and a section in no lane or two are refused. What was in the lanes is less certain, see findings 2 and 4.
- **(d) The saving.** This change alone saves nothing. For the second change the builder's replay gives 15.7 % and 9.0 %, both with ranges that start at 0 %. I could not repeat it, because its cached GitHub answers are not published. On the runs that have real `coverage` logs it gives 6.4 % (0 to 25.3) and 18.4 % (6.4 to 29.2).
  **My judgement: not worth its cost as it stands.** The price is 898 lines, a recording of 2.5 MB kept fresh, a twin made in another hour, and three leaks to repair first.
- **(e) A simpler way?** Yes, probably. `tests/case_select.py` (1811 lines) already cuts these scripts by section and records what each needs, including module tables, random state, logging and locale. `blocks.py` is a second program for the same task and sees less of that. Its gain is finer cutting: the builder puts the older tool's lanes at 93 % of the script. Try statement-level links inside `case_select.py` before adding a second program.
  Carry: R13-OWNER-CI-TIME

## The three notes

- `tests/closure.py`: selftest green (188); with the refusal removed, only the new case is red.
- `tests.yml`: `HEAD` is now set before its use in the dispatched arm. Read, not run.
- `ci-autofix.md`: the sentence is there, and its generated copies match.

## My harness

| file | what it shows |
|---|---|
| `attack.py`, `attack.txt` | 19 small cases through the command line; 9 are silent. The controls behave as they should |
| `real_plant.sh`, `real_plant.txt`, `real_plant_lanes.txt` | the plant on the real script; the second log is with the clock values settled |
| `whole_vs_lanes.py`, `.txt` | the null control on the real script |
| `mutants.py`, `mutants.txt` | my 17 mutants |

**Not run:** `tests/features.py`, `tests/entities.py`, the full gate, and anything on GitHub.
