# R12-TEXT-comments-tests, second third: D5-k3-141 to D5-k3-168

Ground: main 33fe6194ce6a. One finding is one file. PATCH.diff holds the files no branch in flight touches; PATCH-later.diff holds the same kind of edit for files a branch touches, to be applied after that branch. Every edit keeps the number of lines, so no code line moves.

## State at main
- Repaired already, close with the quote: 142 (floor wording), 148 (the CLAUDE.md quote and prev_base..base), 149 (the comment on `_discover()`), 157 (the figures are dated now), 162 (the 0.20x seed sentence).
- Still false, sentence written: 141, 143, 144, 145, 146, 147, 150, 151, 152, 153, 154, 155, 156, 161, 163, 164, 165, 166, 167, 168.
- Long sentences only: 158, 159, 160. Long sentences also remain in 148 to 157, 161, 162 and 165 to 168.

## Long units left at main, by the gate's own measure (tests/comment_ratchet.py)
lane_skip 4, harness_headers 5, harness 1, ha_floor 1, nightly_status 6, ha_contract 9, nightly_ha 15, env_drift 32, manual_plan 5, mutation_table 60, host_probe 1, issue996_count 1, layout 2, open_meteo 2, optimality 12, replay 20, run.sh 14, structure 31, stress 95.

## Traps
- Measure with tests/comment_ratchet.py; `--text-only <ref>` shows that no code changed and no line moved. The finder's own harness for 149 counts frozen headers (36 before and after), and for 150 it reads 0 under a Python without numpy; neither says the sentence is right.
- 154: main's tuple in option_resubmit names six pages and its docstring five. The assistant's removal takes one away; that branch must name setup_check in the docstring.
- 143: the stub's as_utc is not upstream's. Home Assistant's own reads a stamp without a zone in DEFAULT_TIME_ZONE; the stub reads it as UTC. The patch makes the docstring say so. The better repair is code, in a group that may change the stub: `value.replace(tzinfo=DEFAULT_TIME_ZONE).astimezone(timezone.utc)`, docstring "Upstream ``as_utc``: a naive stamp is read in DEFAULT_TIME_ZONE, an aware one is converted." Failing test: under HASTUB_TZ=Europe/Stockholm, `dt.as_utc(datetime(2027, 7, 1, 12))` must be 10:00 UTC.
- 161: a second false sentence in the same docstring: drift.py does import from the package (`from .const import finite_float, typed_number`).
- 168: the check with the literal 255.2 needs a code change, `>= SOLVE_BUDGET_RATIO * 817.7 / 782.11`; failing test: SOLVE_RATIO_WOBBLE at 1.0 must turn it red. r13-stress-guard-wip still carries the literal.
- No branch in flight changes the lines PATCH-later.diff edits (70 files on 30 branches read at 01:43Z, every old text still there).

## Not written
- 152, first paragraph: "run only on `schedule` and `workflow_dispatch`" is not true of nightly-ha, which has a pull-request arm in tests.yml. Read each job's condition in nightly.yml before writing it.
- 160: the row list at layout.py 296 to 299 reads as one sentence; end each row so that the next begins with a capital.
- 151: the table of kinds in the module docstring, rows M to C, likewise, and the item on a guarded import.
