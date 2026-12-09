CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-hotfix-guardpins-buffer-heading, at head 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab. Never send push notifications. Seat key: group=- role=fixer dimension=- model=sonnet seat=fixer-r11-hotfix-guardpins-buffer-heading
Fetch 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-hotfix-guardpins-buffer-heading before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-hotfix-guardpins-buffer-heading, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-hotfix-guardpins-buffer-heading, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-hotfix-guardpins-buffer-heading, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-hotfix-guardpins-buffer-heading <body.md>`, which pushes refs/heads/handoff-body/r11-hotfix-guardpins-buffer-heading; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-hotfix-guardpins-buffer-heading`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-hotfix-guardpins-buffer-heading names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-hotfix-guardpins-buffer-heading and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-hotfix-guardpins-buffer-heading and refs/heads/handoff-wip/r11-hotfix-guardpins-buffer-heading-body.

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
HOTFIX, main red. Main 84b68dc994 is red on tests / fast (3.14, 4/4): run 48415691644, job 148708005882.

Failure:
```
tests/guard_pins.py line 6458, in _topology_pins
    and "Mixing valve" in one_sec["Buffer tank: 35 L"],
KeyError: 'Buffer tank: 35 L'
```

Cause: #4196 (merge 1d75d73a31, R11-SEAM-product-text) changed render_text_summary in custom_components/heatpump_optimizer/topology.py. A buffer the model does not run as a store now heads its section "System water: <V> L" instead of "Buffer tank: <V> L":
```
t(("Heat pump tank" if two_tank else "Buffer tank") if buf["is_store"] else "System water")
```
guard_pins' one-zone fixture builds a non-store buffer, so the section key the pin reads no longer exists. Production behaviour is the intended change, so this is a stale test pin.

Fix, on a new branch cut from origin/main:
1. Update the pin in tests/guard_pins.py `_topology_pins` (the "a throttling valve is named with its mode and its slots" entry). It must read the heading the fixture now renders. Derive the key from the render: look up the section whose heading starts with the buffer's label for that fixture. Do not hard-code another literal if a derived key is as short.
2. Keep the pin's meaning: the mixing valve is listed under the buffer's section.
3. Add a null control. With the buffer flipped to a store, the heading reads "Buffer tank: 35 L". Assert both arms, so the is_store branch of #4196's change is pinned.
4. Mutation proof: revert the is_store conditional locally. The pin must fail. Restore it.
5. Run `python3 tests/guard_pins.py` to exit 0. Run hotfix prepr scoped only: PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1. Do not raise or re-record any budget.
6. Run the pre-handoff mutation pin and the sentence check from the preamble.
7. Hand off at handoff/r11-hotfix-guardpins-buffer-heading, with a handoff-body for a new PR. The title is "R11-HOTFIX-GUARDPINS-BUFFER-HEADING: guard_pins reads the System water heading for a non-store buffer". The body names main's red run and #4196 as the cause, with `## Head` naming the full sha.

Note: R11-D12-BUFFER-LABEL-P2 (fixer in flight) also edits topology.py. Keep this hotfix to tests/guard_pins.py only.
