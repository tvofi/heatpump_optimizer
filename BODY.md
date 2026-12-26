Removes two tools nothing uses and archives the round 9-11 state documents (owner, 25 December). Based on the head of #4924, which also changes `tests/closure.py` and `tests/closures.json`.

- Deleted `.claude/workflows/web-decomp-stage.js`, and `tools/audit/seat/codeql-triage-poll.sh` with its instrument page, plus their rows in the wave-script check, the closure records and `INSTRUMENTS.md`. ab7f45c2ad is the last commit that holds them.
- Moved `dev/programme/round9`, `round10`, `round11` (15 files, 100% rename similarity) to `dev/archive/rounds/`.
- `tests/case_closures.json` refers to files by position, so dropping one entry renumbers the later references; every entry resolves to the same paths as before, less the deleted one.
- `ROADMAP.md`, the beatd instrument page and `dev/archive/README.md` now say what the tree holds.

Open items in the moved documents: every open issue or pull request they name is on the round-12 roster (`handoff/audit-r12-roster`), except #3394, the delivery-status record itself, which they cite as the place to post and not as work to do. No folder stays behind.

`tests/layout.json` keeps `dev/programme/round*/phases.json` for the current round. On this head no file matches it, so `tests/layout.py` reports it as one more `dead` finding (report mode, exit 0) until the current round's phases file lands.

## Head

e5f88abab74bde78f86341b06af95b36127ffbc9

## Mutation proof

- A `web-decomp-stage.js` row put back into `DRIVEN` in `tools/policy/check-wave-script.mjs`: `FAIL every DRIVEN entry has its script no such file: web-decomp-stage.js`.
- The glob `dev/programme/round9/**` put back into `tests/layout.json`: `tests/layout.py` reports `category dev/programme: glob matches no tracked file: dev/programme/round9/**`.
- The line deleted from `tests/case_closures.json` without renumbering: `tests/case_select.py --self-test` fails `the committed table indexes only inside its own files`.

## Null control

On the base, `tests/case_select.py --self-test` passes (89 checks), and `tools/policy/check-wave-script.mjs` passes at this head with no row put back.

## Figures

none

## Red checks

none

Local gate (`GATE_SCOPE=auto`, which ran in full mode) on the commit before the `case_closures.json` renumbering, three scripts red:

- `tests/entities.py`: one check of 3401, the case-runner self-test above. Fixed; that self-test passes at this head. The whole of `entities.py` was not re-run.
- `tests/golden.py`: run without `GOLDEN_MODE=drift` on a non-canonical box. Re-run at this head in drift mode: no unclaimed drift, 57 scenarios.
- `tests/stress.py`: two `winter/tariff+cycle` timing budgets exceeded on this box. The diff from the base changes nothing under `custom_components/`. It was not re-run on the base.

## Forward-carry

none

## Friction

none

## Approval

n/a: this change edits no policy file. The ones the lint sees against `main` (`CLAUDE.md`, `.claude/rules/defect-root-cause.md`) come from #4924, the base of this head, and their approval is asked there.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
