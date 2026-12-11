CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-hotfix-depgraph-stale, at head 13ff565ec038a724f60cce53b01092b03ed9f7e2. Never send push notifications. Seat key: group=- role=fixer dimension=- model=claude-opus-5-5 seat=fixer-r11-hotfix-depgraph-stale
Fetch 13ff565ec038a724f60cce53b01092b03ed9f7e2 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-hotfix-depgraph-stale before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-hotfix-depgraph-stale, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-hotfix-depgraph-stale, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-hotfix-depgraph-stale, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-hotfix-depgraph-stale <body.md>`, which pushes refs/heads/handoff-body/r11-hotfix-depgraph-stale; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-hotfix-depgraph-stale`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-hotfix-depgraph-stale names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-hotfix-depgraph-stale and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-hotfix-depgraph-stale and refs/heads/handoff-wip/r11-hotfix-depgraph-stale-body.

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
HOTFIX TASK (CI tooling; the CI-tooling freeze does not apply, owner 12-06): R11-HOTFIX-DEPGRAPH-STALE. Base: origin/main 13ff565ec0 or later.
The scheduled `.github/workflows/dependency-graph.yml` job `check` has failed every day since 2026-12-08:
- failing runs: 48723126814 (2026-12-11 05:45Z, at fdb191b0), 48482116119, 48238555749 and 47996570012;
- last success: 47758498926, on 12-07.
The step fetches the repository SBOM (`gh api repos/$GITHUB_REPOSITORY/dependency-graph/sbom`) and runs `python3 -I tools/pr/depgraph.py check --sbom`. Two ecosystems agree (18/18 and 118/118 pinned). The third reads "122 in the graph, 15 missing, 15 stale". The tree pins newer versions than the graph holds:
- bcrypt 5.1.0 vs 5.0.0
- boto3/botocore 1.44.18 vs 1.44.12
- coverage 7.18.0 vs 7.17.5
- cryptography 51.0.0 vs 50.0.2
- grpcio 1.86.0 vs 1.85.4
- hass-nabucasa 2.9.1 vs 2.9.0
- homeassistant 2026.12.0 vs 2026.11.3
- httpcore2/httpx2 2.17.0 vs 2.16.2
- httpx 0.29.0 vs 0.28.1
- pyopenssl 26.5.1 vs 26.4.0
- pyrfc3339 2.1.2 vs 2.1.1
- regex 2026.12.2 vs 2026.11.25
- uv 0.13.12, missing from the graph
So GitHub's dependency graph stopped picking up the manifest that carries these pins after the 12-07/12-08 bump.

1. Root cause, beside the fix (root-cause.md):
   - Find which manifest or lock file carries those pins (requirements*.txt, a constraints file, pyproject, uv.lock).
   - Find why the graph no longer reflects it. Candidates: a file renamed or moved out of the graph's detected paths; a syntax GitHub's parser rejects (hashes, environment markers, -c includes); a dependency-submission action that stopped running or lost a permission; a size limit.
   - Prove the cause with evidence: the commit that changed it, `gh api repos/.../dependency-graph/sbom` contents, and the snapshot submission runs.
2. Fix at the cause so the graph matches the tree again. Do not loosen depgraph.py's check and do not delete the check. If the graph needs a dependency-submission snapshot, use the repository's existing submission path.
3. Proof: `python3 -I tools/pr/depgraph.py check --sbom <fresh sbom>` prints 0 missing and 0 stale, or show the run after merge that will. Add a test or self-test row that would have caught the drift earlier, where one is cheap.
4. Record the cause, the process state and a countermeasure or a recorded refusal in the body (defect-root-cause.md). Run the scoped prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1). Push handoff/<your topic> and handoff-body/<your topic>, then stop. The dispatch seat opens the PR.
