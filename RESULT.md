Design review: approve 099ac6131426e10b9c76e8e4b10d0e54195f29ae

Group R13-GATE-writer-reviewer, step 1b, second version. `D:` names a section of DESIGN.md. Read against main 5009cc8a38.

**In short.** All six blocking points are answered in the note, in the code as it is on main. I built the hook change and the tool changes on a copy of main and ran the real hook: every path gives the hash. I found no fault that needs a third note. Ten notes for the fixer follow; notes 1 to 4 bear on whether the count is right and can end, so they belong in the first pull request.

**Open:** does a review by a helper of the writer's session count? `decision: owner`. By the orchestrator's settlement under mandate 7995383668 it is needed before the second pull request, not before this fixer starts.

## The six points

| point | answered | how I checked |
|---|---|---|
| 1, hash frozen in the setup file | yes | `cloud-setup.sh` is out. The real `session-start.sh` with the spike's lines gives this session's hash on `OK` and on `n/a`, replaces an older session's hash, and `--env-lines` ends with the hash |
| 2, tools that commit as plain `tvofi` | yes | `bare_names.py`: 9 lines in 6 files on main, 0 with the change. A separate search for commits and name settings found no further tracked tool. Note 1 is about a copy outside the repository |
| 3, `update_pr.sh` and the base name | yes | its merge, then the row commit, then its own name check, with the changed tools: accepted for `tvofi` and `hpo-fixer`, with and without a session id |
| 4, a helper's review | yes | 8 tries, all as the note says; a plain line of the same session wins over `helper` |
| 5, the end | yes | `none` is in and the orchestrator ends it (D:3). Note 4: `report` cannot yet show `unread` |
| 6, `web-fix-wave.js` | yes | it merges with a merge commit, never a squash, so `report` sees it. Its question comes with the second pull request |

The first review's notes a to e and g are answered where the designer's table says; f was dismissed there.

## Notes for the fixer

1. **A second copy of `hpo_exec.sh`.** `tools/audit/seat/agy_dispatch_brief.py` (71) and `tools/policy/platform_antigravity.md` (20) also offer `${HPO_PLUGIN_ROOT}/scripts/hpo_exec.sh`. That copy is not in this repository, so neither the change nor the class test reaches it. If it sets plain `tvofi`, its commits read `missing` and the two days do not end. Line 71 is in your table already: drop the second path there and in line 20, or show that the copy calls the repository's script. I could not see the copy.
Carry: R13-GATE-writer-reviewer
2. **`report` can say `pass` where the answer is `same`.** A commit with a plain author, a hashed committer and no `seats.py` in its tree is set aside whole, and the committer's hash goes with it. Tried: the committer then reviews, and `report` says `pass`. D:2 counts author and committer. Set a commit aside only when neither name has a hash.
Carry: R13-GATE-writer-reviewer
3. **A verdict without a `Seat:` line is hidden by another one that has it.** With two at one commit, or two in one comment, the answer is `pass`. D:2 says `missing` when the verdict names no session. Add the case, and answer `missing`.
Carry: R13-GATE-writer-reviewer
4. **One failed read ends the whole `report`.** It exits without its `REPORT` line, so "0 `unread`" can never be quoted. One of my six parallel live reads failed this way, with no reason and no number; it passed when repeated. Try again once, then count that pull request as `unread` and go on.
Carry: R13-GATE-writer-reviewer
5. **Programs started outside a session.** With no session id the tools keep plain `tvofi`, and that commit reads `missing`. Check how the relay and the merge train are started, since they run `update_pr.sh` and `remerge_main.sh`. I did not find out.
Carry: R13-GATE-writer-reviewer
6. **The class test misses some spellings:** `env["GIT_AUTHOR_NAME"] = "tvofi"`, `--author "tvofi <...>"` with a space, a name passed through another variable, and `printf -v`. No tool on main uses them to set a seat's name. Its exception for `cloud_dispatch.py` also covers every later line there that holds `SEAT_NAME`; tie it to the five lines.
Carry: R13-GATE-writer-reviewer
7. **The hook's own self-test needs one word.** It copies `env_lines` and `toolchain` by name into a clean shell. Without the new function beside them, 1 of its 33 checks fails.
Carry: R13-GATE-writer-reviewer
8. **`update_pr.sh` (124) is dead.** Nothing uses `G`. Delete the line; the name its merge gets comes from `pr_args.sh` (65).
Carry: R13-GATE-writer-reviewer
9. **`HPO_SEAT_ID` takes any text.** `fixer-tariff-1` and `fixer-tariff-2` give one hash, because only 8 characters count. Refuse a value that does not start with 8 hex digits.
Carry: R13-GATE-writer-reviewer
10. **A helper's verdict beside an independent one** at the same commit answers `helper`. That is right while it only counts. The second pull request must say whether the independent verdict is then enough; put it to the owner with the open question.
Carry: R13-GATE-writer-reviewer

## What was run

- `spike/seats.py --self-test`: 35 cases, 0 wrong, the 22 among them; each of the 9 removed parts turns at least one wrong
- the first review's 15 sequences on the new spike (`harness/sequences.out`): 11 as wanted, and the same 4 differ as the note says
- `spike/tools_on_main.sh`: same output as `spike/tools_on_main.out`
- `harness/breaks.py <spike>`: my tries on `helper`, on several verdicts, on the names and on `report`; 3 not as wanted (notes 2 and 3)
- `seats.py ask` live for #4967, #5021, #5041, #5048, #5051 and #5054: the same answers as `spike/live.out`
- the real hook with the change, in a copy of main
- self-tests of nine tools. On main all pass, under the plain name and under a hashed one. With the change, four end red: `delivery_row.sh` and `hpo_exec.sh` in one check each that expects the plain name, as the note says; `update_pr.sh` only because it runs `delivery_row.sh`'s; the hook for note 7. `update_pr.sh`'s own run with a code commit passes its checks up to the push. `cloud-setup.sh`, `handoff_push.sh`, `pr_args.sh`, `plan_audit.py` and `ref_privacy.py` stay green
- a look at 12 `design/*` refs: only `design/r13-gate-three-v3` names the same files, and 1b replaces its step 1

**Not run:** `spike/replay.py`; `seats.py report` on the last 20 merges; `update_pr.sh`, `open_pr.sh` and `handoff_push.sh` from start to end against GitHub; a real new session start; anything on a local machine or in an Antigravity seat; the remaining `design/*` and handoff refs.

Token count: not reported by this seat's harness.
