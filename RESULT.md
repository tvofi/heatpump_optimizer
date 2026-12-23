main=ed93672c04138000de371b57df5c5c09f228bab3
batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
run: main rc=1 wall=631 s solver CPU=112.1 s reference CPU=1.7 s ratio=66.73x
run: batch rc=0 wall=1015 s solver CPU=125.8 s reference CPU=1.9 s ratio=65.05x
FAIL (main, verbatim, log line 70): FAIL a real per-call regression read once inside the kernel doubt band is re-solved on both trees and confirmed by the rule the sweep applies (round-5 D9-07)  [no worktree to re-solve ['winter/1z/space'] in: origin/main IS this commit (ed93672c0413). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.; per-call-cost fired []]
FAIL (main, verbatim, log line 71): FAIL ...and one whose single reading is over the factor -- the nightly null's 2.13x (#1947) -- takes the same real re-solve and is confirmed on the medians, not waved through  [no worktree to re-solve ['winter/1z/space'] in: origin/main IS this commit (ed93672c0413). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.; per-call-cost fired []]
FAIL (main, verbatim, log line 147): FAIL this tree's solver work has a baseline to be judged against  [no baseline was captured, so the checks below compared nothing: origin/main IS this commit (ed93672c0413). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.]
FAIL (main, verbatim, log line 148): FAIL the baseline capture carries simulate counts, kernel seconds and solve CPU this meter can read (#1229, round-5 D9-07, R10 D9-s3-01)  [no baseline was captured (origin/main IS this commit (ed93672c0413). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.)]
FAIL (main, verbatim, log line 153): FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
FAIL (main, verbatim, log line 155): FAIL production calls were captured on this tree and the baseline  [no capture, so the production-call check compared nothing: origin/main IS this commit (ed93672c0413). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.]
FAIL (main, verbatim, log line 156): FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: there was no baseline at all, so nothing could be judged: origin/main IS this commit (ed93672c0413). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.. The check above says the same thing; this one is here because a comparison that did not happen must not read as a comparison that agreed]
main summary line 268: 7 of 124 STRESS CHECKS FAILED
batch summary line 225: ALL 133 STRESS CHECKS PASSED
box: Intel(R) Xeon(R) Processor @ 2.10GHz, 4 cores
load before main (1-min): 0.66 ; load before batch (full /proc/loadavg): 2.41 2.87 1.67 1/183 2181
note: the main and batch runs differ in CHECK counts (124 vs 133); the main run was made without GOLDEN_REF=HEAD^1, so its baseline checks compared nothing.
run: main (pair 2) rc=1 wall=818 s solver CPU=144.4 s reference CPU=2.2 s ratio=66.14x
run: batch (pair 2) rc=0 wall=1072 s solver CPU=144.3 s reference CPU=2.1 s ratio=67.38x
pair 2 FAIL lines, main (verbatim, same seven as pair 1, log lines 70, 71, 147, 148, 153, 155, 156): see pair 1 above; summary line 268: 7 of 124 STRESS CHECKS FAILED
pair 2 batch summary line 225: ALL 133 STRESS CHECKS PASSED; no FAIL lines
pair 2 load before main (full /proc/loadavg): 0.56 2.41 2.32 4/184 3648
pair 2 load before batch (full /proc/loadavg): 2.22 3.19 2.84 1/178 4426
ratio spread: pair 1 batch/main = 65.05/66.73 = -2.5%; pair 2 batch/main = 67.38/66.14 = +1.9%
VERDICT: SAME
