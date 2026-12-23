head=3b9ca3e490caf5870f0bac08ef07622ce790f18a
target=3b9ca3e490caf5870f0bac08ef07622ce790f18a
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=20be70fdd45cbabd0072ddd731be53d39fadcd5d
mutation rc=0 MUTATION TABLE PASSED (partial: 5 evaluated, 0 timed out, 5 not started for the budget, 0 exclusive tails cut)
structure rc=0
policy_lint rc=0
closure-no-copies rc=0
entities rc=1
VERDICT: FAIL

Delta proof: holds. 8e4118e363 -> 3b9ca3e490 (three-dot) is 17 files, all under tests/mutation_ledger/, none imported from main.

Merge: origin/main merged cleanly into the PR head at merged commit b1ea88b6c4a11e2f07fd4e9f7134f6afa85b1348 (no conflicts).

Mutation table (rc 0) is PARTIAL by its own wording: 5 evaluated, 5 not started for the 120-minute budget (NOT RUN debugger.py:160, issues.py:104, services.py:1197, debugger.py:75, wood_fuel.py:477). 27 test files are LAZY/DEFERRED AND NEVER RUN (stress.py DEFERRED). Full table: mutation-table.txt in the seat scratchpad (not pushed).

entities rc=1: `No module named 'homeassistant'` from tests/harness.py:31. The CI fast job (which runs entities.py via tests/run.sh:629) installs tests/requirements-ci.txt, which does not pin homeassistant; the pin is only in tests/requirements-typing.txt:1413 (job typing). The venv used here is the CI venv image and also lacks it. Unresolved whether CI's fast job reaches this import differently; not verified here. Treated as FAIL per the brief.

Last 60 lines of the entities log:
```
Traceback (most recent call last):
  File "<scratch>/wt2/tests/entities.py", line 49, in <module>
    from harness import (
    ...<11 lines>...
    )
  File "<scratch>/wt2/tests/harness.py", line 31, in <module>
    from homeassistant.config_entries import ConfigEntry, ConfigEntryState
ModuleNotFoundError: No module named 'homeassistant'
```

TOKENS input_tokens=166 output_tokens=43537 cache_creation_input_tokens=213535 cache_read_input_tokens=4046131 turns=83
METER started=2026-12-23T07:26:19Z finished=2026-12-23T09:21:34Z wall_s=6915 logs_bytes=46294 model=claude-haiku-5-5
