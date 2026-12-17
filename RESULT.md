head=7f2fb81fcfd5f6461b08281472fe2dc09d6d097c
target=7f2fb81fcfd5f6461b08281472fe2dc09d6d097c
main=d42a3b30101a6147b61f17f05038748840878869
merged-tree=5c9b4842b9b006cea724c8a253d6a93ce7d948ef
run.sh rc=1 MODE: SCOPED -- 36 script(s) run, 6 scoped out.
selftests rc=1 (83 scoped steps + launch + unread, replayed from the merged worktree; only prepr failed: 2 FAIL lines)
structure rc=0
policy_lint rc=0 brief_lint rc=1 (first run rc=124 under load at 220 s; re-run alone rc=1)
closure-no-copies rc=0
VERDICT: FAIL

owed-reds rc=0 (printed only). stress.py did not fail.
## run.sh: tests/doc_claims.py FAILED (1 of 473), reproduced alone (rc=1):
FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet) [REFUSE tests/features_model.py: long units 0 -> 1; new: "The sensor's pump heat cost is the chart's heat price wherever the ..."; REFUSE scope total: long units 2259 -> 2260]
## brief_lint (merged tree) rc=1: TOTAL: 2 error(s) across 44 file(s); same lint on origin/main is rc=0 (TOTAL 0). Errors:
116:== dev/programme/carries/carry-4001.json ==
117:  ERROR   [carry-4001.json carry 0 control] carry: names no path to the harness or command that re-establishes it; a bare figure or section name is not an enumerator
118:  ERROR   [carry-4001.json carry 1 control] carry: names no path to the harness or command that re-establishes it; a bare figure or section name is not an enumerator
## selftest prepr rc=2 (606 passed, 2 failed). FAIL lines (may be environment: a commit's check run unreadable offline; not compared to main):
  FAIL a red on an ancestor commit is named on the cold read (got 3:the check runs at 441c1646924fdb3bf329b19bb325a0d7be257993 could not be read, so the ancestry reds are UNCHECKED this run, not confirmed empty:488, wanted 0:closures:520)
  FAIL and on the warm read, from the kept lines (no answered red lost) (got 0:closures:34, wanted 0:closures:1)

TOKENS input_tokens=181 output_tokens=31329 cache_creation_input_tokens=140232 cache_read_input_tokens=3727934 turns=92
METER started=2026-12-17T12:48:51Z finished=2026-12-17T14:22:03Z wall_s=5592 logs_bytes=2881934 model=claude-sonnet-5-5
