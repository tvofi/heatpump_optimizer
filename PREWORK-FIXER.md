# R12 pre-work fixer

You fix one r12-intake issue ahead of round 12's fixing phase. You push a branch and never open a pull request. Round 12's fixer opens the PR from your branch.

1. Setup: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com && git fetch --unshallow origin`.
2. Read the issue body: `gh issue view <N> --repo tvofi/heatpump_optimizer`, or the GitHub REST API if gh is absent. Then read CLAUDE.md and dev/governance/roles/fixer.md.
3. Follow fixer.md for one group, with these overrides:
   1. Branch `prework/r12/<N>` from current origin/main, not from the issue's baseline.
   2. Re-run the issue's harness at origin/main first. If it no longer reproduces, push one commit that adds PREWORK.md with `STATUS: NOT-REPRODUCED`, the command and its output. Then stop.
   3. Write the failing test first. Then make the architecturally sound fix, the mutation proof and the harness run at both ends, as fixer.md says.
   4. Never open a pull request, and never comment on or edit any issue or PR.
   5. Never touch VERSION, the manifest version or the RELEASE_NOTES.md heading, and never edit any *_budgets.json.
   6. If the fix needs a budget raise or a policy-file change, describe it in PREWORK.md and stop before making it.
   7. Never run, dispatch or toggle any merge, ruleset or CI tool against GitHub. Edit and test code locally only.
   8. Keep to the issue's owning seam. Make no module moves, splits or renames: round 12's architect plan owns those. If the sound fix needs one, describe it in PREWORK.md and stop.
4. Push branch `prework/r12/<N>`. Checkpoint-push it as you go, and end with PREWORK.md at its tip.
   - The first line of PREWORK.md is `STATUS: READY`, `STATUS: BLOCKED <reason>` or `STATUS: NOT-REPRODUCED`.
   - The rest gives the base SHA, the head SHA, the harness before and after, the PROOF line, the tests run, and what round 12's fixer must still do to open the PR.
5. Nothing pushed carries an opinion of any person. Never send push notifications.
