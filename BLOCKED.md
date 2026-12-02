# BLOCKED: R11-CARRY-MACHINERY-CHECK (fixer-r11-carry-machinery-check)

Question: `tools/pr/prepr.sh` at code head 26dc8bf513b7815cc67cd9ab824ab1b333257d38 refuses only on the machinery ratchet's target arm. Every non-production pull request is refused there while main's window reads `nonproduction_merges` 454 against target 430 + band 5 (`python3 -I tools/audit/machinery_ratchet.py --measure --head origin/main` at 95e30c6d40: 295 merges past anchor b3831ff64eca, 48 down per 290). This group's diff is all machinery (tests/ci_ratchet.py, tools/audit/seat/review_packet.py, tools/audit/seat/unread.py, one harness, closure data). Per ratchet-budgets.md, the only remedies open to it are a recorded exemption (a proof of over 20% improvement in CI time, completion time, right-first-time or tokens, which this change does not carry) or the owner's raise. Does the owner exempt or admit this pull request past the target, or hold it until production merges bring the window under 435?

State at the code head (handoff-wip/r11-carry-machinery-check, parent of this commit):
- Every carry is built with a self-test arm or dismissed with a number. The body is at the seat's BODY.md, and prepr's pr-body step passes it at 26dc8bf5.
- Self-tests: `python3 -I tests/ci_ratchet.py --self-test` 78 checks / 0 failed; `python3 -I tools/audit/seat/review_packet.py --self-test` 140 / 0. Eight hand mutants were all killed. Scoped gate: entities, doc_claims and structure.py are all green.
- The one other prepr refusal, `ci predict` `SELF-TEST READS UNDER-SCOPED tests/entities.py: tools/audit/seat/unread.py`, is being repaired by `./tests/derive_closures.sh --single tests/entities.py` on Linux (about 41 min). It lands on this ref before any handoff.

prepr refusal line, verbatim:
  REFUSE   machinery ratchet      [27s]  ok nonproduction_merges 454 <= 478 + band 5; ok churn_per_kilo_product_lines 27955 <= 34898 + band 3636; FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290);
