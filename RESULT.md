Design review: approve 22f390a43cb56c0f05c79562dd0f33b61640d4cd

# review-r13-ci-time-2

Reviewed at that SHA, base `dfbf802919`, against the first review (`ced45b7b4f`). My programs and logs are in `harness/`. Runs used Python 3.14 on 4 processors; nothing ran on GitHub.

## In short

- **Approved, with notes 1 to 3 to be put into the text before their part starts.** No test verdict is taken from a lane, so a lost link cannot turn a red test green. That holds only while `fast` is not cut by these blocks, and the design says so for main only.
- **The lanes still lose links, silently.** 7 of my 8 lost-link cases and 5 of 5 small planted edits read green in every lane while the whole script is red. The same happened in a real script: 8 and 9 red checks in the whole run, none in the lanes.
- **Two changed lines in `lane.py` catch 8 of those 12, and both real edits.**
- **31 % on pull requests is right on this data** (my own program: 31.7 %), but it is no safe figure. Resampling whole days gives 25 to 34 %.
- **`tests/features.py` belongs in the plan as a named part.** It gives 36 %. Drop part 1a: it adds nothing to either median.

## Why the lost links do not block

- `fast` gives the test verdict. On pull requests it runs `features_plan.py` whole. It already samples `entities.py` by sections today, with links of its own (`tests/case_select.py`).
- The two lanes that would be cut, `closures` and `coverage`, write down a script's exit status but are not made red by it directly.
- What a lost link can still do is leave a file out of a script's recorded reads. A later pull request could then skip that script until the next full run on main (note 4).

## 1. The first review's points

| point | answered? | my own cases |
|---|---|---|
| 1 lost link | **partly** | see below |
| 2 early end, rc 0 | yes | 3 of 3 refused: end mark false, end mark absent, one check short |
| 3 equal titles | yes | 3 of 3 refused: second missing, first run twice, one shard number twice |
| 4 old contents not read | yes | `git show`, `git diff`, `git log -p`, `git cat-file -e`: red with the host silent, green with it answering; a path that never existed stays green |
| 5 the table | yes | recomputed, section 4 |

**New ways to lose a link** (`harness/links.txt`; the recording is clean, then a production value goes wrong):

| case | whole | lanes, as designed | lanes, repaired |
|---|---|---|---|
| list changed behind a function that holds it | red | **green** | **green** |
| list changed behind an object with `__slots__` | red | **green** | **green** |
| registry filled by an import | red | **green** | **green** |
| registry filled by a call into the module | red | **green** | red |
| module function left patched | red | red | red |
| attribute of an object in a module left patched | red | **green** | red |
| table in a module left patched | red | **green** | red |
| function of the standard library left patched | red | **green** | red |
| control: a plain list | red | red | red |

- So section 2's sentence that only a link created by a production change can slip through is not true.
- The seven scripts tried hold about 120 top-level writes of this kind (into something reached through an imported module).
- The existing recorder in `tests/case_select.py` sees all but the first two (`harness/cs_cases.txt`).

## 2. Rule 4: an edited script is still cut

**Five small edits, each changing what a later block needs:** a new table write, a dropped restore, an environment variable, a new registration, a list filled through an alias. Every lane was green in all five, and none ran whole. With the repair, four go red; the alias stays green.

**A real script,** `tests/features_inputs.py`, four lanes, an edit at the end of its first section:

| edit | whole | lanes, as designed | lanes, repaired |
|---|---|---|---|
| none (control) | 0 red | 0 red | not run |
| empties the flow-unit table | 8 red | **0 red** | 8 red |
| shortens every input's maximum age | 9 red | **0 red** | 9 red |

- Three more edits changed nothing in the whole run, so they prove nothing.
- **Cause:** `into()` leaves out every imported name, and `carry()` treats imports as harmless. "Linked to everything it can reach" is therefore not what the program does.
- **Repair:** `harness/lane-repair.diff`. In this script the largest change to a lane's share is 0.163 to 0.164. Its price for `entities.py` and `features_plan.py` is not measured.

## 3. Stop at the first new FAIL

| planted mutant (`harness/kill/`) | today's rule | stopped run |
|---|---|---|
| moves a number in a planted FAIL line; every real check passes | lives | **killed: false** |
| driver only refuses, exit 2, no check red | lives | **killed: false** |
| real fault whose FAIL line has a planted line's name | killed | killed, at the end of the run |
| real fault, own name | killed | killed |
| crash before the first check | killed | killed |
| no change; a value nobody reads | lives | lives |

- The second row was run on a script without planted FAIL lines (`run2.txt`); the others are the same in both logs or come from `run.txt`.
- A stale pin passes in the same way as the first two rows.
- **Why this does not block.** The first row does not occur today: the 71 planted FAIL lines of `entities.py` have fixed names, the same in two clean runs. The second is already pinned by checks in `entities.py` (#1453, #1521); the fault is in the design's measuring program, which counts any exit status.
- The proof offered for part 5 shows neither, because its 38 pins are all expected to be killed. Note 2 closes both.

## 4. The replay

My program shares no code with the design's (`harness/myreplay.py`). It takes the design's estimates as they are.

| after part | design | mine |
|---|---|---|
| today | 90.7 | 90.7 |
| 1a to 1c | 83.0 | 83.0 |
| 2 | 76.4 | 76.4 |
| 3 | 65.2 (28 %) | 65.2 (28.1 %) |
| 5 | 62.1 (31 %) | 61.9 (31.7 %) |
| main, all parts | 55.1 (40 %) | 55.1 (39.5 %) |

**The range is too narrow.** Heads of one day resemble each other. Resampling heads gives 29 to 33 %; resampling the 21 days gives 25 to 34 %, with 45 % of draws below 30 %. The first quarter of the days (210 heads) saves 24 %, the later ones 31 to 35 %.

**What it assumes that could be false,** one change at a time:

| if instead | saving |
|---|---|
| pins save nothing | 28 % |
| pins save half as much | 30 % (29.7) |
| pins help half of the heads; 290 of 579 change a file with pins, but the replay applies the factor to all | 30 % (30.4) |
| a checkout saves nothing; 0.8 min is an estimate | 28 % |
| a checkout saves 0.4 min | 30 % |
| lanes cost 25 % more, the price of recording `entities.py` | 27 % |
| edited scripts run whole | 25 % |
| pins at half, checkout 0.4, lanes 10 % dearer, together | 28 % |
| the same, with `features.py` cut | 30 % (29.7) |

## 5. Order, and what to drop

**The order is right,** with one change: part 5 goes first only with note 2 in its text. Merging 2 and 3 together is right; part 2 without 3 makes 17 % of heads later.

| left out | pull request | main |
|---|---|---|
| nothing | 31.7 % | 39.5 % |
| **1a** | **31.7 %** | **39.5 %** |
| 1b | 28.2 % | 36.9 % |
| 1c | 30.6 % | 39.5 % |
| 1d | 31.1 % | 13.6 % |
| 3 | 18.2 % | 29.7 % |
| 5 | 28.1 % | 39.5 % |

- **Drop 1a.** It adds nothing to either median once the rest is in, and it edits `tests/closure.py`, which the Home Assistant group is also changing.
- **`features.py`: yes, a named part with its own condition.** It gives 35.7 % (33 to 37 by heads, 28 to 38 by days), and 30.9 % even if pins save nothing. It is the only margin the goal has.

## Notes for the fixer, with the words to put in

1. Section 2, replace rule 3's first sentence: "`fast` is never cut by these blocks, on any event. On pull requests it keeps today's whole scripts and today's section sample; on non-light pushes to main it runs whole scripts. No test verdict is taken from a lane."
   Carry: r13-ci-time
2. Section 3, add: "The first new FAIL only ends the run early. It counts as a kill when the failure was counted by the counter that sets the script's exit status, not when a line of text looks new. A script without such a counter runs to its end. A run that ends without a stop is judged by today's `killed()`, unchanged. Proof, besides the 38 pins: a mutant that only moves a number in a planted FAIL line lives, a driver that only refuses (exit 2) lives, and a stale pin is reported."
   Carry: r13-ci-time
3. Section 2, rule 4, replace the last sentence: "An edited statement, and any statement that writes through an imported module, is linked to every later reader of that module." Add to rule 2: "Admission also plants edits: a table write, a dropped restore, an environment variable, a registration. Whole and lanes must be red on the same checks." Replace "What can still slip through" with: "a link through an alias held by a function or by an object with slots, a registry filled by an import, and a link that only a production change creates. `fast` still judges the test."
   Carry: r13-ci-time
4. Section 2, rule 1, add: "The same job compares the files each whole script read with those its joined lanes read. A file missing from the lanes is red, and the script runs whole until it is admitted again."
   Carry: r13-ci-time
5. The first version built on `tests/case_select.py`; this one adds a second link recorder in `tools/ci/blocks.py` and does not say why. Add: "`blocks.py` takes over the link rules of `tests/case_select.py`, or that file reads its links from `blocks.py`. Two recorders of the same links do not stay."
   Carry: r13-ci-time
6. The input check saw none of the seven green cases, needs a fixed hash seed, and differs in nearly every logged lane. Leave it out, or say which case only it catches.
   Carry: r13-ci-time
7. Section 5, replace row 3b: "3b `tests/features.py` cut. Condition: four lanes give every check line of the whole run, planted faults and planted edits turn the same checks red, and the longest lane is at most 30 % of the script. Until it is merged the goal on pull requests is reached without a margin." The 30 % limit is my proposal; the replay used 26 %.
   Carry: r13-ci-time
8. Section 5, remove part 1a.
   Carry: r13-ci-time
9. Section 4, replace the margin line: "28 to 33 % when heads are resampled, 25 to 34 % when whole days are. Measure the median again two weeks after parts 2, 3 and 5 are in use."
   Carry: r13-ci-time
10. `lane.py`'s receipt has no tree, shard or shard count, and `closing()` stops on it with an exception (KeyError). Use one receipt format, and test the two programs together.
    Carry: r13-ci-time

## Not checked

- The repair's price on `entities.py` and `features_plan.py`, and whether their lanes still give every line with it.
- The 38 pins were not run again, and the lane shares of `cuts.json` were taken as given.
- `features.py` in lanes was not tried; its share is the design's plan.
- Cloud and stand-in CI: the design has no new figures, so this part of the goal stays unmeasured.
- The first two real-script and clean `entities.py` runs shared the machine; I stopped both `entities.py` runs after their last planted line, before their end.
