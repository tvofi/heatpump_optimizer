# ciproxy-4859-e540d13d-derive result

head=e540d13d5d9fa5a1593565dce98add951037d180
target=e540d13d5d9fa5a1593565dce98add951037d180
main=d46b45d398089621ed95b75472d37d67034498f9
tree=d26c197cc42437396eb0a97aaf503444e4dde821

Measured as a merge of main into the head: merge commit 084fbf91d5804c5422c76a68cd177f89a78deed3, tree d26c197c.
Python 3.14.7 (CI uses 3.13). `coverage` 7.18.0 installed from tests/requirements-coverage.txt after a first run failed on the missing module.

## Commands (rc)

- structure.py: rc=0
- class_ratchet.py: rc=0 (control check: a deliberately broken import is refused, rc=1, as intended)
- closures derive (derive_closures.sh --record-only, full arm, GOLDEN_REF=HEAD^1): rc=0
- closures check (closure.py check): rc=0
- closures no-copies (closure.py no-copies): rc=0
- coverage instrument (coverage_tree.sh fast, full arm, after installing coverage): rc=0, wrote coverage.json
- coverage summary (closure.py coverage-summary): rc=0 (the summary's own note: reused 0 of 31 script measurements)
- mutation table (mutation_table.py --base d46b45d3 --max 0): rc=0
- prelude (prelude.py --changed-from, selftests selection): rc=1, KeyError GITHUB_EVENT_PATH. The prelude reads a live GitHub event and calls the API; this off-CI seat has neither. NOT RUN for the selftests the diff selects.
- selftests selected by the diff: NOT RUN (see prelude)

## FAIL lines

- prelude.py: KeyError GITHUB_EVENT_PATH (needs a CI event; not reproducible here)
- coverage instrument, measured under the tracer: tests/golden.py exit=1 (174s); tests/entities.py exit=1 (1450s). CI tolerates non-zero script exits in the instrument (`|| true`), so coverage.json is still written; these two scripts are recorded here as failing under coverage.
- class_ratchet.py: none (the CONTROL line is an expected refusal, not a failure)

## Verdict

Not a pass: the prelude selftests step is NOT RUN, and prelude.py returned rc=1.

VERDICT: INCOMPLETE
