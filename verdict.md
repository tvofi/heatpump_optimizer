Fix review: merge 53f92a2280653d393d994bda81f21808ef3d0fd1

bus-nonce: 2dca2552af0b7be09e7a3f718ed70da4

Round: second review round (later round over reviewed head 8bbcf1534368b937e77f6fddb27e7c8e2f2755dc). The packet's `## Review scope` reads `full` because no verdict ref names the reviewed head, so the whole three-dot diff was in scope. The delta is 6b7742c74e (final delta pass P835 to P848, plus the `gates_finders false` lines).

## Findings

- Note: figure: the final delta pass's kill-criterion line says "0 of 17 for W51". `python3 tools/audit/seat/loop_ledger.py`, run in a worktree at 20d2f3a9e5, prints `hotfix share 0 of 18 merged (0%)` for 2026-W51. W50's `5 of 64` and `k none (no countermeasure)` both match. The denominator probably depends on when the read runs. The arm is unmet either way (0%), so no ruling changes. Carry: dismissed: the denominator drift does not change P835 to P848 or the kill-criterion conclusion, and the document is a dated snapshot

## Evidence

- Diff (three-dot from merge base 82fd691f54): `dev/programme/delivery/4344.md` (+1) and `dev/programme/triage/r11-roundend.md` (+1190). Nothing under `custom_components/`, no golden or claim file, and no change to VERSION, the manifest or RELEASE_NOTES. Steps 1 (mutation), 2 and 3 (finder's harness and null control), 4 (claims drift) and 16 (actuator release) have nothing to act on. The packet's `## Finder's harness: none named` fits a triage document. (ev/diffstat.txt)
- CI: `merge_train.py classify 53f92a22... --pr 4344` prints `GREEN 53f92a2280653d393d994bda81f21808ef3d0fd1 pending: none red: none`, rc 0 (ev/classify.txt). The digest's one red, `tests / nightly-status`, is not in the `owed-reds` set, so it is neither answered nor a block.
- Merge: `git merge-tree --write-tree origin/main <head>` exits 0 with tree 1f764d74b8, so there is no conflict (ev/merge-tree.txt).
- Role currency: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- The packet refused `head-ready` because classify could not read the live head over GraphQL. classify re-run over REST printed GREEN at this head. The PR's head is 53f92a22 (`gh api repos/.../pulls/4344`).
- carry_audit at the head: `CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)`. figure_lint: 5 resolved, 2 not verified, 0 refused.
- Figures re-derived at origin/main 20d2f3a9e5, which is an ancestor of origin/main:
  - `machinery_ratchet.py --measure` prints nonproduction_merges 404, target 406, merges_past_anchor 321. All three match.
  - Card L5 first-parent change counts since 2026-11-15: prepr.sh 19, bus.sh 10, mutation_table.py 7, stress.py 6, review_packet.py 5, review_strength.py 3, mutant_run.py 3, review_carry.py 1, ci-autofix.md 1. All match.
  - `git show --stat bc53152a0b` (#4255): only `dev/audit/rca/`, `bugclasses.json` and its delivery row, with no `tools/` or `dev/governance/` file. The P816 correction holds.
  - `ci-autofix.md` line 79 reads "The handoff runs `--pin-killed` on its own head". `prepr.sh:686` is `unpinned_line()`. Both match P839 and P840.
  - `dev/audit/rca/r11-tests-red-at-review.md`, `R11-RCA-CLASS-OPEN-AXIS-D12.md` and `r11-class-open-axis/lang_subsets.py` are all in the tree, as the document says.
  - Roster 974f8079f7 `wave-r11-groups.json` holds the body items 01f9fbfa and 5647209b carried to R11-ROUNDEND-PROPOSAL-TRIAGE.
  - REST search for PRs merged 2026-12-18T12:13Z to 2026-12-19T15:00Z returns 13: #4301 to #4354. Matches.
  - P816's base-fresh line: at 88962284d8, `git ls-files | grep -i base_fresh` returns 0 files, the `--grep=base-fresh` log returns 0 commits, and the null control `loop_ledger` returns its two files. Matches.
  - `roster_edit.py set-field` accepts `gates_finders` with values true or false (`SET_FIELDS`, line 490), so the new ROSTER-EDITS block will parse.
- Not re-derived: every figure drawn from out-of-tree inputs (`seat-ledger.md` line numbers, `r11/` proposal files, `red_timing.py` and `stats-A.txt` counts, ciproxy timings), and the owner ruling of 2026-12-19 ~14:45Z, which was given in chat and leaves no in-tree trace. These are recorded as unverified, not verified.
- Opinions check: the delta quotes the owner's ruling only for what it decides, and no sentence offers an opinion of a person.
