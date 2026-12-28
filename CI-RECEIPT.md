# CI Receipt: Batch I-2 r7

Status: FAIL
bus-nonce: 931e0106
Target: 21c033c7f2bee6c3894b23543dc502eec4aaa3b3
Ref: handoff/r12-batch-i2-r7

## Checks
| Check | Exit Code | Summary | Log |
| --- | --- | --- | --- |
| `git merge-tree --write-tree origin/main HEAD` | 1 | Content conflict in `tests/features_inputs.py`; `LEDGER-MERGE` resolved `tests/closures.json` | `logs/merge_tree.log` |
| `python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| `python3 tests/closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `python3 tests/guard_pins.py` | 1 | `ImportError: cannot import name 'util' from 'homeassistant'` in `<venv-ci>` | `logs/guard_pins.log` |
| version/release files diff check | 0 | No changes to `VERSION`, `manifest.json`, or `RELEASE_NOTES.md` | `logs/version_check.log` |

## Deferred
- Full test suite / slow mutation runs were skipped to keep this receipt scoped.
