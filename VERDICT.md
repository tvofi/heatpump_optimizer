Fix review: merge c500c49c800df7ab93022bc1b86ec2d1206b9735

bus-nonce: a9a8d84efa2400e8873fa927f2352956

Round 1. Merging still needs the owner's approving review: the diff edits `dev/governance/roles/fixer.md`, which is policy.

Note: body: the `## Head` section still carries a second paragraph naming 69c672fc and its old base, and "3 files" omits the delivery row `dev/programme/delivery/4838.md` (4 files in the three-dot diff). The +5/-4 count is right for the three named files.

Note: body: the 3 local `bus.sh --self-test` failures the body reports are not present on Linux; CI at this head and my second local run both print 271 checks, 0 failed.

Note: policy: the `fixer.md` paragraph is dated "(tvofi, 2026-11-09)", and the `bus.sh` comment says the set is "exactly" carry 11's and holds classes "a script or a rebase closes". A class-ratchet red can need a code change, and I found no written ruling for "Option B #3" in `dev/programme/RULINGS.md` or the governance files. The owner's review of this diff is what decides that the class is exempt from the three-round rule.

## Findings

- The `bus.sh --self-test` check "null control: a dead holder's lock is taken over and released (P354)" failed once at the head, in 1 of 7 local runs, while four self-tests and other checks shared 4 cores. The diff does not touch the lock, and the check passed in the three mutant runs beside it, in the re-runs of base, head and merge, and in CI at this head. Cause not established. Carry: dismissed: one unreproduced failure under self-inflicted load, outside this diff, green in CI at this head

## Evidence

RESULT ci: `classify` prints GREEN with no pending and no red context (ev/classify.txt).
RESULT merge: `git merge-tree --write-tree origin/main c500c49c800df7ab93022bc1b86ec2d1206b9735` exits 0 against main 7aaeca63 (ev/merge_tree.txt).
RESULT self-test: `bus.sh --self-test` gives 270 checks, 0 failed at base c6dc0116; 271, 0 failed at the head (second run); 271, 0 failed on the head merged with main (ev/bus_selftests.txt, ev/ci_bus_selftest.txt).

Mutants, each reverting one added site (ev/mutant_*.diff). All four are killed:

| site reverted | what fails |
|---|---|
| `bus.sh` MECHANICAL_CLASSES | the fixer.md parity check, and the class-ratchet-red fourth-round dispatch |
| `web-fix-wave.js` VERDICT_CLASSES | the bus.sh membership check, and `review_strength.py --self-test` (untaught key) |
| `web-fix-wave.js` VERDICT_CLAUSES | `review_strength.py --self-test` (missing key) |
| `fixer.md` paragraph | the bus.sh parity check |

`check-wave-script.mjs` stays at 310 passed under both web-fix-wave.js mutants, so it does not pin this class; the checks above do.

parseVerdict, driven by my own probe (ev/parse.mjs, ev/parse.txt): class-ratchet-red reads as `other` at base, as itself at the head, and as `other` under the VERDICT_CLASSES mutant. introduced-red and unknown-class-x read the same at all three.

Null controls: fourth rounds after root-cause-unanswered, preflight-mismatch, proof, nosuchclass, and harness after three ci-red blocks all still refuse at the head.

Class population: a search for the sibling class words found the set in `bus.sh`, the two `web-fix-wave.js` literals and `fixer.md`, all in the diff. `review_packet.py` lists signal names, not verdict classes. No script at this head emits class-ratchet-red.

Figures re-derived at the head: fixer.md 312 lines and 5202 tokens (base 5196), corpus 72274, role fixer 6268, always-loaded 3610, 14 mechanical classes, 310 wave-script checks, 148 review_strength checks, rules_sync ok. No budget file changes (ev/quick_wt.txt, ev/quick_base.txt).

Not applicable: no finder's harness is named, and the diff touches no `custom_components/`, `tests/`, VERSION, claim or golden file, so the D12 matrix, drift and visual steps have nothing to read.

The review packet's one refusal, head-ready, came from this session's GraphQL block, not from the head; classify over REST reads GREEN.
