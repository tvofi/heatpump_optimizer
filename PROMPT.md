CLOUD DESIGNER seat for tvofi/heatpump_optimizer, topic r11-nightly-cold-rank, at head d1adf2a41311aacebc7b934aadd71fc076bbb1be. Never send push notifications. Seat key: group=- role=designer dimension=- model=claude-opus-5-5 seat=designer-r11-nightly-cold-rank
The base is d1adf2a41311aacebc7b934aadd71fc076bbb1be (`git fetch origin d1adf2a41311aacebc7b934aadd71fc076bbb1be`); name it in the note.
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
DESIGN RE-CUT (orchestrator ruling, item 109): R11-NIGHTLY-COLD-RANK, design/r11-nightly-cold-rank eba2f64b5f0a36f0f298794d39e7a6fe816a2d54, approved at design-verdict 880b787751. Base: origin/main d1adf2a41311aacebc7b934aadd71fc076bbb1be or later. P1 is merged as #4208 (00464f7d). P2 is PR #4183 (branch fix/r11-nightly-slow-lane).

The stop to resolve: the P2 fixer built the design's P2 shape on handoff/r11-nightly-slow-lane-4183-coldrank 45822d096a. In that shape:
- the in-stage rank is deleted;
- `_OFF` becomes an arm that `_lowest_arm` runs first (first=None);
- `_solve_space` returns `_lower_bound_start` on it undescended;
- `_better_objective(descended, off)` ranks the two, and a tie goes to the descended plan.
The fixer then stopped under design.md P2 step 6 and the design verdict's first note: a shipped all-off arm that publishes a zero-power build (P1's site table rows :4171, :4189-4192 or :492) is a stop. The measurement is in handoff-wip/r11-nightly-slow-lane-4183-coldrank f6d394e4 BLOCKED.md (read it in full, together with db992cb3).
- Natural run: P1's checks are green on every kernel (SkylakeX, Haswell, Sandybridge and Nehalem).
- Forced run: when `_better_objective` is forced to ship the all-off arm, a zero-power build is published.
verdict/4183 is `blocked` at 7544061f (defect); read it in full.

The re-cut note must:
1. Decide P2's shape so the all-off arm can never publish a zero-power build at any P1 site, or show with a harness that the forced predicate is unreachable under the objective. A tie-break alone is not proof. Name the invariant and the check that pins it (a test in P1's `_wf_*` pairing style, run on all four kernels).
2. Keep measured optimality (D0). Do not narrow seeds or starts. Price any CPU cost against tests/replay.py and tests/stress.py budgets, and never raise a budget in the design.
3. State exactly which parts of 45822d09 the fixer keeps and which it changes, so the fixer resumes from that ref (fixer.md) and does not rebuild.
4. Carry the D12 combination matrix (features generalize to all setups: wood coil on and off, DHW on and off, buffer and no buffer, and each kernel), with a null control.
5. Keep P1 as merged.
Write the note as design.md and push it with `bash tools/audit/seat/bus.sh push-design r11-nightly-cold-rank <design.md>`. Never write production code. A design review follows, and the fixer runs only after `Design review: approve`.
