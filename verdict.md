Fix review: blocked e5f88abab7 reader-left: closeout.py step_in_main still reads the moved round 9-11 state folders and HANDOVER.md still sends readers there
pending-ci: gate

Head e5f88abab74bde78f86341b06af95b36127ffbc9, body 625c75e1389053438f06dfe03396366859744fd3 (names that head). Reviewed diff: the one commit over its parent 7c9b851d86; the commits below it belong to #4924 and were not reviewed here. Round 1.

## The four proofs asked for

| # | Proof | Result |
|---|---|---|
| 1 | Only the agreed files are deleted | Holds. Three deletions: `web-decomp-stage.js`, `codeql-triage-poll.sh` and its instrument page. The ruling carried on R12-OWNER-STATELESS-DOCS names exactly these. The commit message names ab7f45c2ad. |
| 2 | Rounds 9 to 11 moved with unchanged text | Holds. The git tree ids are equal before and after: round9 d80aed15b7 (3 files), round10 7a80619cf7 (7), round11 e4e65b538a (5). `origin/main` fa4cebecc8 holds the same three trees. |
| 3 | Every still-owed item has an owner on the live roster | Holds, at roster 87d982abd8. The 15 files cite 1006 distinct numbers, 196 of them open now. 195 are in `issues` or `fixes` of a group that is not closed; the other is #3394, the record itself, as the body says. |
| 4 | No reader of the old paths is left | **Fails**: finding 1. |

On proof 3, groups as well as numbers: round 10's last roster has no open group. Round 11's has one, R11-CLOSEOUT-CLEANUP (finding 1). Round 9's shows 12 open; eight have a merge commit naming them, R9-UX-6 has a delivery row (2119), and R9-CLOSURE-BRANCHES was absorbed by R10-CLOSEOUT-CLEANUP. For R9-RC-ORPHAN-HANDOFF I found the root-cause record and no merge naming the group; R9-DEFER-1793's issue is no longer open.

## Blocking

1. **`tools/audit/seat/closeout.py` line 239 reads `dev/programme/round{n}/state/<doc>` and was not changed.** The ruling on the group's roster row says the folders move "with tests/layout.json and the location in closeout.py edited along". Only `tests/layout.json` was edited, and the body does not say the other half was left.
   Measured by calling `step_in_main` of the head's `closeout.py` on both trees, with `brief_lint` stubbed to pass and no doomed refs:

   | Roster | Parent | Head |
   |---|---|---|
   | wave-r11 | no problem | 4 problems, `state doc dev/programme/round11/state/... is not in ...` |
   | wave-r10 | no problem | 4 problems |
   | wave-r9 | 1 problem | 4 problems |

   Round 11 is live: R11-CLOSEOUT-CLEANUP is still `carries-open` on `handoff/audit-r11-roster` (15aa12f44c), and its `next_step` is the closeout run, dry plan then `--apply`. After this merge that run stops at its first step. The tool's self-test passes at the head because it builds its own `round10` folder, so no check sees this.
   `dev/programme/HANDOVER.md` line 188 also still says the round-10 state documents "are mirrored under `dev/programme/round10/state/`", which no longer exists.
   To clear it: one place in `closeout.py` that says where a round's state documents live, accepting the living folder or its archive for any round number and naming no round; a self-test arm with the documents in the archive (red before, green after) and the existing missing-document arm still red; and the HANDOVER line pointed at `dev/archive/rounds/round10/state/`.
   Carry: R12-OWNER-STATELESS-DOCS

## Notes

2. Note: layout: `tests/layout.json` places only `phases.json` under `dev/programme/round*/`. When round 12's state documents are mirrored to `dev/programme/round12/state/`, as `closeout.py` requires, no category will hold them. The parent had the same gap, so this is not a regression.
   Carry: R12-CLOSEOUT-CLEANUP
3. Note: stale-record: `tools/ci/selftest_closures.json` still lists directories under `dev/programme/round9`, `round10` and `round11`. These are recorded reads, not readers.
   Carry: dismissed: the self-test absorb job re-records this table
4. Note: body: the body says "No folder stays behind" but not that `closeout.py` keeps the old location. It should state what was done there.
   Carry: R12-OWNER-STATELESS-DOCS

## What was run

- Mutation proofs, all three reproduced at the head: the `DRIVEN` row put back gives `FAIL every DRIVEN entry has its script`; the `round9/**` glob put back is reported as matching no tracked file; the line dropped from `tests/case_closures.json` without renumbering fails the `case_select.py` self-test.
- `tests/case_closures.json`, decoded independently: 615 to 614 files, only `web-decomp-stage.js` gone; all 330 index lists resolve to the same paths less that one.
- Pass on parent and head: `case_select.py --self-test`, `check-wave-script.mjs`, `layout.py` (report mode), `brief_lint.mjs`, `closeout.py --self-test`, `plan_page.py --self-test`, `selftest_scope.py --self-test` (186 checks). At the head also `structure.py` and `policy_lint.mjs`, exit 0. The one more `dead` layout finding is the one the body names.
- Remaining mentions of the deleted tools, outside history and records: three rows of `dev/audit/config/rotation.json`, which record what a past round did not reach.
- `git merge-tree` against `origin/main` fa4cebecc8: no conflict.
- Combination matrix and plant comparison: no row applies. The commit changes no file under `custom_components/`, no golden or claim file, no budget, and not `VERSION` or `RELEASE_NOTES.md`.

Not run or not read here: `tests/entities.py` as a whole and the gate (left to CI); `env_drift.py --all`, which had not finished when this was written (the diff reaches no fixture); the red history of the range (the box's lint leaves it unchecked); `carry_audit.py`, since this handoff came with no review packet. The `step_in_main` call and the roster cross-check are this reviewer's own instruments, not a finder's.

RESULT: blocked, one finding; proofs 1, 2 and 3 hold, proof 4 fails.
