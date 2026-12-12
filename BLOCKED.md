Question: the brief's premise does not hold at main. `ci_predict.py --self-test` prints "0 failed" at every main commit measured; the five failures come only from PR #4255's tree, which `governance / wave-script` refuses too. Should this hotfix stand down (the repair is #4255's: register or unshare its grammar), or is a hermeticity change to the self-test's wave-script plant wanted (that changes what the five cases measure, which the brief forbids without a ruling)?

Refusing command: `python3 -I tools/pr/ci_predict.py --self-test` (venv-ci python3, OPENBLAS_CORETYPE=Haswell).

## Measurements (seat fixer-r11-hotfix-cipredict-selftest, 2026-12-12)

| tree | sha | last line |
|---|---|---|
| main, the brief's head | 34f1196f9e2e | `ci_predict self-test: 0 failed` |
| main, the brief's "c38f80355b16 and later" | c38f80355b16 | `ci_predict self-test: 0 failed` |
| main, the base of ciproxy 4255 | b6d3339453a3 | `ci_predict self-test: 0 failed` (null control) |
| CI merge of PR #4255 head ac21fcb4 into b6d33394 | ba1314c3bec6 | `ci_predict self-test: 5 failed` (the five cases the brief names) |

Bisect: nothing to bisect on main, since no main commit measured fails. The one tree that fails differs from its passing base b6d33394 only by #4255's diff.

Cause: #4255 adds `dev/audit/rca/r11-class-open-axis/d12_reach.py` and `lang_subsets.py` (commit c641590c8b), which share the regex grammar `\+(\d+)(?:,(\d+))?`. That grammar is not registered in `tools/policy/agreement.mjs`'s `SHARED_GRAMMARS`. The self-test's wave-script plant clones the tree it runs in, so each of the five cases sees one extra `AGREEMENT UNREGISTERED` line for that pair:
- the red case reads `unregistered=2` where it expects `=1`;
- the four null controls read rc 1 where they expect rc 0.

At ba1314c3, under the base's copy, every failing case prints:

    PREDICT governance / wave-script AGREEMENT UNREGISTERED  "\\+(\\d+)(?:,(\\d+))?" in tools/audit/rca/r11-class-open-axis/d12_reach.py, tools/audit/rca/r11-class-open-axis/lang_subsets.py

CI agrees: run 49001561187 (CI code pr=4255, sha ba1314c3), job `governance / instrument-self-tests` prints `ci_predict self-test: 5 failed`, and in the same run `governance / wave-script` fails on "Refuse two readers of one concept that disagree". So the self-test red is a second symptom of #4255's own AGREEMENT refusal, not a main break. CI does not run the ci-predictor step on main pushes: it shows `skipped` in the `CI code pr=-` runs for c38f80355b, b6d3339453 and 06ec32cd4e.

## What was not done

- No code, no handoff/ or handoff-body/ push, no PR.
- #4255's head is frozen and is not this seat's to edit.
- The five cases' expectations were not edited (the brief forbids it).
- A hermetic plant (the self-test discounting AGREEMENT refusals that the real tree already carries) would change what the four null controls measure, so it waits for a ruling.
