Development-record text that the tree contradicted is corrected: dimension briefs, role pages, rules, `CLAUDE.md`, the two development READMEs, `HANDOVER.md`, the September plan page (dated), harness headers, `ROADMAP.md`, `SECURITY.md`, nine release-note bodies and three readings in `tools/audit/archscore/ABOUT.md`. One harness patches the function where it now lives (`boost_freeze_fold_walk.py`). No production code changes. Policy paths are touched, so the owner's approving review is needed.

## Head

`1e6cf57f7fbf8eee350e545ae11f445fd44c98ff`

## Mutation proof

n/a: text only, except the one harness hook. The finder scripts of round 13 are the measure, run at `origin/main` and at this head:

- `D5/s2/claims.py`: every listed harness row read `CONTRADICTED` at main; at this head its quote is in no unit.
- `D5/s5/claims.py` and `D5/s4/c1.py` on the listed files: false units at main, none at this head.
- `D6/s5/run_checks.py`, run one file at a time at this head, still counts: `tools/audit/archscore/ABOUT.md` 21, `CLAUDE.md` 1, `ratchet-budgets.md` 1, `RULINGS.md` 1, `HANDOVER.md` 1. Each is under Forward-carry. Files this branch does not change are counted by the script too and are not listed here.
- `D6/s7/claimcheck.py`: the units left are named under Forward-carry (measured before origin/main was merged in, not re-run).
- `boost_freeze_fold_walk.py` ran to exit 0 with the hook on `fabric_learning`.

## Null control

At `origin/main` the same scripts report the units as contradicted, e.g. `python3 dev/audit/rounds/round13/D6/s5/run_checks.py --file dev/README.md` (scripts on `handoff/audit-r13-find-B13`).

## Figures

none

## Red checks

none. The red history of the range was not read here (box lint).

## Forward-carry

- `fix-review.md` "steps 1 to 17" and `CLAUDE.md`'s Delivery-status sentence: lines `r13-policy-standin` and `r13-bug-cause-review` change. Carry: R13-POLICY-standin
- `HANDOVER.md`, the mold-floor ruling (2026-11-01): it says the away status and the savings view say when the floor limits away savings; `_fold_away` publishes no mold-floor term. The ruling is kept as recorded. Carry: R13-AWAY-TIME
- `tools/audit/archscore/ABOUT.md`: the 21 units the script still counts, in the per-counter history; only the three readings named above are corrected here. Carry: R12-CLASS-CLOSE-GOV
- `standing-merge.md` Track S and `orchestrator.md` name code-owned policy, as `batch_build.py` `serial_reason` does; `merge_fastpath.py` `file_class` does not. The page keeps its wording. Carry: R12-CLASS-CLOSE-GOV
- `D6.md` says it runs before D5's comment pass; D5 and D6 seats are dispatched together and no tool orders them. The page keeps its wording. Carry: R12-CLASS-CLOSE-GOV
- `orchestrator.md` `docs/decisions/0010`: beside a line those branches change. Carry: R13-POLICY-standin
- `fixer.md` `docs/decisions/0011`, and the `tools/audit/briefs/**` and `tools/audit/README.md` globs in two rules: `policy_lint.mjs` keys on the old spellings, so the change refuses the lint. Carry: R12-CLASS-CLOSE-GOV
- `RULINGS.md` 2026-11-15 card on delivery rows: the record job merges on its own guard. A ruling is quoted verbatim; code and ruling disagree. Carry: R13-POLICY-standin
- The plan page's sentences are dated by a note at its top and not rewritten one by one. Carry: dismissed: dated record, entries stand as written

## Friction

none

## Approval

Pending: the owner's approving review is needed before merge.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none.
