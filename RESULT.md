# RESULT: ciproxy-job-cycle-surface-p1-closures-r2

VERDICT: INCOMPLETE
head=e99f8edad0a8fa456d93d75e94181a2c191a00bd
target=e99f8edad0a8fa456d93d75e94181a2c191a00bd
base=37b1d71b55b40c929bc026e57fbfbebca4f203ed
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=42f254fa5bdc586ee8bb42f6e69b1abf9322c857
stage=after tests/layout.py

## Commands and rc (NOT RUN = never started)
- head:layout: 1
- base:layout: 0
- head:dst_checks: NOT RUN
- base:dst_checks: NOT RUN
- head:backtest: NOT RUN
- base:backtest: NOT RUN
- head:harness_headers: NOT RUN
- base:harness_headers: NOT RUN
- head:class_ratchet: NOT RUN
- base:class_ratchet: NOT RUN
- head:entities: NOT RUN
- base:entities: NOT RUN
- head:features: NOT RUN
- base:features: NOT RUN
- head:stress: NOT RUN
- base:stress: NOT RUN
- closures:derive: NOT RUN
- closures:merge: NOT RUN
- closures:diff: NOT RUN

## Failures (rc other than 0)
### head:layout rc=1
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
    |   ok   self-test: negative: the new path cited: counts (0, 0, 0, 0), want (0, 0, 0, 0); enumerated 231 of 231 listed
    |   ok   locate .claude/workflows/agreement.mjs with ['.claude/workflows/agreement.mjs', 'tools/policy/agreement.mjs']: .claude/workflows/agreement.mjs
    |   ok   locate .claude/workflows/agreement.mjs with ['tools/policy/agreement.mjs']: tools/policy/agreement.mjs
    |   ok   locate .claude/workflows/agreement.mjs with neither: .claude/workflows/agreement.mjs
    |   ok   guard self-test: null: the base tree unchanged: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a doc gains a citation of a landed path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line naming the new path too: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line through the move map: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the same line marked as building the old tree: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command whose marker names another path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command whose marker names a longer path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .claude/rules copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .cursor/rules copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation in a generated .agents/skills copy: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command with an unkeyed marker: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a stale command beside a locate of another path: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: prose naming the marker: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the old path as the move map's own argument: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the citation under a historical prefix: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: an old citation kept while the file changes: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a second copy of an old citation: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file renamed with its old citation: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of a planned path: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a nested file sharing a retired top-level name: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: the retired top-level name itself: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of a directory the moves emptied: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file re-added in a directory the moves emptied: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file outside every category: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file in its category: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file in two categories: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a file citation inside an emptied directory, counted once: {'new-reference': 1, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file under a planned move: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a file re-added at a landed path: {'new-reference': 0, 'unswept': 0, 'placement': 1}
    |   ok   guard self-test: a move landed, a citation left: {'new-reference': 0, 'unswept': 1, 'placement': 0}
    |   ok   guard self-test: a move landed and swept: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a ref namespace's name is not a citation of its emptied parent: {'new-reference': 0, 'unswept': 0, 'placement': 0}
    |   ok   guard self-test: a citation of the moved tree under a ref namespace is still swept: {'new-reference': 1, 'unswept': 1, 'placement': 0}
    |   ok   gitignore self-test: rule 'config/': 2 finding(s), want 2
    |   ok   gitignore self-test: rule '/config/': 0 finding(s), want 0
    | layout self-test: ok
### head:dst_checks rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:dst_checks rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### head:backtest rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:backtest rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### head:harness_headers rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:harness_headers rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### head:class_ratchet rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:class_ratchet rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### head:entities rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:entities rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### head:features rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:features rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### head:stress rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### base:stress rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### closures:derive rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### closures:merge rc=NOT RUN
    | -- every FAIL line with the 3 lines after it --
    | -- first failing line (FAIL|Error|Traceback|assert) with 10 lines before and after --
    | (none matched)
    | -- last 40 lines --
### closures:diff rc=NOT RUN
    | (no log)

DONE
