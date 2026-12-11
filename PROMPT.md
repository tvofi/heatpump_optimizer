CLOUD DESIGNER seat for tvofi/heatpump_optimizer, topic r11-nightly-cold-rank, at head 2627c50df06cc3ea462b8ab6aedce753c209e4a3. Never send push notifications. Seat key: group=- role=designer dimension=- model=claude-opus-5-5 seat=designer-r11-nightly-cold-rank
The base is 2627c50df06cc3ea462b8ab6aedce753c209e4a3 (`git fetch origin 2627c50df06cc3ea462b8ab6aedce753c209e4a3`); name it in the note.
Output: write the note as design.md in a directory of your own and run `bash tools/audit/seat/bus.sh push-design r11-nightly-cold-rank <design.md>`, which pushes refs/heads/design/r11-nightly-cold-rank; that push is the return signal, and the design/r11-nightly-cold-rank tip is the SHA you hand off. You may push only to that ref. Open no pull request, push no handoff ref and write no delivery row. Your stop channel: a stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) pushes, by the same push-design command, a design.md whose first line is `Design blocked: <the refusing line>`, then the refusing command and its last lines; the dispatcher refuses a design reviewer over it.
Never write to any branch except your return refs.

Brief (snapshotted when this payload was rendered):
STANDING TERMS (identical for every repair seat this round; the per-PR task follows the line PER-PR TASK).
- Contract: dev/governance/roles/fixer.md and CLAUDE.md at origin/main bind you; read both first. Mandate 6893738184 (scope all) is in force.
- Identity: git user.name tvofi, user.email 70032254+tvofi@users.noreply.github.com. You push refs only (handoff/<topic>, handoff-wip/<topic>, handoff-body/<topic> via tools/audit/seat/handoff_push.sh / body_push.sh / bus.sh); never open, edit, close or merge a pull request, never post a comment, never touch the merge train, a ruleset or an approval.
- Start from the PR's live head, not from main: fetch it, then merge origin/main with tools/audit/seat/remerge_main.sh when the task names a conflict or a stale tree. A conflict resolution keeps both sides' intent; never delete working functionality to make a merge or a check pass.
- Budgets: never loosen a *_budgets.json cap quietly. If only a raise is sound, record the payments tried and the archscore dS in the body's `## Raise justification` (CLAUDE.md rule 2, mandate scope all).
- Golden fixtures are claimed, not re-recorded (CLAUDE.md rule 3). Never touch VERSION, the manifest version or RELEASE_NOTES headings.
- If tests/closures.json moves, re-derive with ./tests/derive_closures.sh --single <script> only; never a full derive.
- Proof: scoped prepr (GATE_SCOPE=auto) is enough; CI is the authority. Null control for every claim: the PR's own tests and main's tests both pass at the tree you hand off.
- Body: update the PR body so it names every red check under `Red checks` and every finding item has a valid `Carry:`; push it with body_push.sh under the same topic as the code.
- Comms: heartbeat a handoff-wip/<topic> push at least every 45 min while working; if re-fired, resume from the refs a previous seat left under your topic.
- Before handoff (coordinator, 2026-12-09 20:45Z; first-pass yield 0.58 against the 0.6 bar): run `python3 tests/mutation_table.py --pin-killed --base origin/main` and the 40-word sentence check on tests/features_plan.py (tests/doc_claims.py's comment ratchet), and commit what they pin or shorten.
- Hand off: push handoff/<topic> + handoff-body/<topic>, then stop. Report the handoff sha, the files resolved and the checks you ran in your final message.

PER-PR TASK
DESIGN REVISE (round 1 of this re-cut): R11-NIGHTLY-COLD-RANK. Resume from design/r11-nightly-cold-rank 2627c50df06cc3ea462b8ab6aedce753c209e4a3, your own re-cut note. Do not start over.
Input: design-verdict/r11-nightly-cold-rank 2285a016fb (verdict.md): `Design review: revise 2627c50d class-open`. Read it in full. Steps 1, 2, 4, 5 and 6 passed. Two revise points, both D12 axes left unenumerated:
1. Clamped on/off install with a wood coil. design.md:13-18 and :77-89 claim OFF-SELF-PRICED: the shipped schedule is the loop's last build. But at 45822d096a:5994, `_realize_joint` runs after the arm's plan, and on `clamp_planned_levels` it ships `project_planned_levels...`. Enumerate the clamped axis, and state what is shipped and priced on a clamped install.
2. Wood coil configured but the wood-tank reading absent at the solve. design.md:36 defines "coil present" as `_dhw_coil_wood_forecast` is not None. But dhw_planner.py:812 also returns None when `h.initial_state.wood_tank_temperature is None`. Enumerate that row, and define the behaviour and the check for it.
Carry the verdict's three fixer notes into the note's fixer section as carries:
- coil-goldens: null control and env_drift claims by direction;
- outer-plan-fields: floor_temps, ready_temps, draw_rates, windows_text and the settle read the entry build;
- withdrawal-rate: count, in replay and stress, the coil cycles that withdraw the D0-s3-02 arm.
Keep everything that passed. Update the D12 matrix with both new rows and its null control. Push with `bash tools/audit/seat/bus.sh push-design r11-nightly-cold-rank <design.md>`. Never write production code. The design review re-checks the delta from 2627c50d.
