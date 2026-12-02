Policy: lands the owner's 2026-12-02 ruling ("A, A") on the DX0 advisory-fork flow. A security-and-privacy finding the owner decides to fix may go to a draft GitHub security advisory and its temporary private fork, private until the advisory is published after the fixing release ships (`CLAUDE.md`, "What the repository may carry"). A pull request inside that fork is exempt from decision 0011's authorship rule and `pr-contract`'s author check: the owner authors it, local `tools/pr/prepr.sh` is its gate, a local reviewer seat under the owner's account reviews it under `fix-review.md` (`dev/governance/decisions/0011-app-authored-identity.md`, new section). `dev/programme/RULINGS.md` quotes the ruling and points to both places rather than restating them. This changes what a seat must do, so the owner's approving review gates the merge.

`CLAUDE.md` sits at its exact per-file token cap, so its growth is paid by cutting prose another file already states, not by a raise:
- "Retired `tvofi-seat-author` never writes." — decision 0011 names that account (Context) and states "The retired account makes no GitHub write." (Decision).
- "The order is a fallback chain rather than a menu." — `dev/governance/roles/orchestrator.md` section 8 states "a fallback chain rather than a menu", and the heading's "if you cannot … only then" carries the order.
- "(the owner's call: it binds every seat, the orchestrator hardest)" — the same section's first sentence states it binds every seat.

## Head

441ab49c949743315b735df4b10fb683aed61eaa, measured on origin/main 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 at 2026-12-02T20:29Z.

## Mutation proof

n/a: a policy-text change with no production or check line added; nothing executes the added sentences.

## Null control

At the merge base `node tools/policy/policy_lint.mjs --budgets` reads `CLAUDE.md` at its cap exactly; with the two clauses added and no payment it reads over the per-file cap (see Figures), so the payments are what bring it under, not slack.

## Figures

- `node tools/policy/policy_lint.mjs --budgets`, `CLAUDE.md` row and the five aggregate rows, at the merge base: CLAUDE.md ~3616 tokens, cap 3616; always-loaded ~3616; corpus ~72263.
- Same command, clauses added before any payment: CLAUDE.md ~3659, cap 3616 (over).
- Same command at the head: CLAUDE.md ~3610, cap 3616; always-loaded ~3610 (cap 3349 + band 500); corpus ~72257 (cap 72206 + band 500); role fixer ~6289, role record ~7236, role policy ~10015, each under cap + band.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 1 script(s) run, 36 scoped out`, running `tests/entities.py`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2851 ENTITY CHECKS PASSED`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`; `node tools/policy/brief_lint.mjs`: exit 0.

## Red checks

- `governance / policy-docs`, `FAIL target nonproduction_merges 453 <= 430 + band 5` (`prepr.sh` machinery ratchet): inherited from main 5b5d86ff38, which this diff does not move (it adds no merge and no machinery line); PR #4012 clears it. No cheaper detector is owed: the red is not this branch's.

## Approval

Awaiting the owner's approving review: this changes what a seat must do (`CLAUDE.md`, decision 0011).

## Forward-carry

none

## Friction

none
