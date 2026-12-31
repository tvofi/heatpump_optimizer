Three notes from the review of the `closures` split.

- `tests/closure.py`: a new selftest case covers the join's refusal of an output folder that already holds a recording.
- `.github/workflows/tests.yml`: a dispatched run whose case is `skip` sets `HEAD` before it uses it. Before, the step stopped at `HEAD: unbound variable`.
- `dev/governance/rules/ci-autofix.md`: one sentence, with its generated copies, says what to do when a `closures-shard` job fails.

The commit is cherry-picked from e9749ccd95. The review at e7190a89ba read that commit and called it closed correctly. `tools/ci/blocks.py` is not part of this change.

## Head

3ed2458768ee7a2e8758b5c4382ce1450415bfcc

## Mutation proof

- `tests/closure.py`, in `shard_join`: `if out_dir.is_dir() and any(out_dir.glob("*.json")):` changed to `if False and out_dir.is_dir() and any(out_dir.glob("*.json")):`. `python3 tests/closure.py selftest` exits 1 with 1 of 188 pins failed: `the join refuses an output folder that already holds a recording`.
- `.github/workflows/tests.yml`, step `Fast arm -- re-derive the skip case and refuse anything else`: the script of the step was run under `bash -c` as a dispatched `skip` run, with `python` and `git fetch` stubbed. At 0d0f03a973 it exits 1 with `HEAD: unbound variable`. At the head it exits 0.

## Null control

- Unmodified head: `python3 tests/closure.py selftest` passes all 188 pins.
- `tests/structure.py` passes.
- The `rules_sync.mjs --check` run on the generated rule copies is ok.
- Nothing ran on GitHub.

## Figures

`none`

## Red checks

`none`

## Forward-carry

`none`

## Friction

`none`

## Approval

`.github/workflows/` and `dev/governance/rules/ci-autofix.md`, with its generated copies, need the owner's approving review. Pending.

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
