Removes two tools nothing uses and archives the round 9-11 state documents (owner, 25 December). Based on the head of #4924, which also changes `tests/closure.py` and `tests/closures.json`.

- Deleted `.claude/workflows/web-decomp-stage.js`, and `tools/audit/seat/codeql-triage-poll.sh` with its instrument page, plus their rows in the wave-script check, the closure records and `INSTRUMENTS.md`. ab7f45c2ad is the last commit that holds them.
- Moved `dev/programme/round9`, `round10`, `round11` (15 files, 100% rename similarity) to `dev/archive/rounds/`.
- `tests/case_closures.json` refers to files by position, so dropping one entry renumbers the later references; every entry resolves to the same paths as before, less the deleted one.
- `tools/audit/seat/closeout.py`: step 1 read a round's state documents only from the living folder, which the move empties. `state_doc_paths()` is now the one place that says where they live, `dev/programme/round<N>/state/` or `dev/archive/rounds/round<N>/state/`, for any round number. A self-test arm moves the documents to the archive; the missing-document arm is unchanged and passes. `dev/programme/HANDOVER.md` points at the archived round-10 documents.
- `ROADMAP.md`, the beatd instrument page and `dev/archive/README.md` now say what the tree holds.

Open items in the moved documents: every open issue or pull request they name is on the round-12 roster (`handoff/audit-r12-roster`), except #3394, the delivery-status record itself, which they cite as the place to post and not as work to do. No folder stays behind.

`tests/layout.json` keeps `dev/programme/round*/phases.json` for the current round. On this head no file matches it, so `tests/layout.py` reports it as one more `dead` finding (report mode, exit 0) until the current round's phases file lands.

## Head

19889418b74263b871034e922b1dbd77d62ee308

## Mutation proof

- A `web-decomp-stage.js` row put back into `DRIVEN` in `tools/policy/check-wave-script.mjs`: `FAIL every DRIVEN entry has its script no such file: web-decomp-stage.js`.
- The glob `dev/programme/round9/**` put back into `tests/layout.json`: `tests/layout.py` reports `category dev/programme: glob matches no tracked file: dev/programme/round9/**`.
- The line deleted from `tests/case_closures.json` without renumbering: `tests/case_select.py --self-test` fails `the committed table indexes only inside its own files`.

- `closeout.py` without the repair, with the new self-test arm: `closeout self-test: 58 checks, 1 failed` (the archive arm). With it: 58 checks, 0 failed.

## Null control

On the base, `tests/case_select.py --self-test` passes (89 checks), and `tools/policy/check-wave-script.mjs` passes at this head with no row put back.

## Figures

none

## Red checks

none

At this head: `closeout.py --self-test` 58 checks 0 failed, `tests/layout.py` exit 0.

The following was measured before the `closeout.py` repair. Local gate (`GATE_SCOPE=auto`, which ran in full mode) on the commit before the `case_closures.json` renumbering, three scripts red:

- `tests/entities.py`: one check of 3401, the case-runner self-test above. Fixed; that self-test passes at e5f88abab7. The whole of `entities.py` was not re-run.
- `tests/golden.py`: run without `GOLDEN_MODE=drift` on a non-canonical box. Re-run at e5f88abab7 in drift mode: no unclaimed drift, 57 scenarios.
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
