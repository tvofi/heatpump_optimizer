STATUS: FINAL

# R12 pre-intake verifier — D13, lens 1 of 3 (V1 reproduce: verifier.md steps 1, 3 and the perturbation)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktrees, one per slice. Input: `r12pre/find/D13-k1` (5), `-k2` (2), `-k3` (8) = 15 findings. Security/privacy findings dropped: 0.
Each finder harness was re-run as its header states. The finding's own perturbation and a null control were then run, and the method was attacked.
All metrics are deterministic counts over cached or live GitHub REST data, so CPU contention cannot move them. Each verdict records load1 and thread_factor = nproc(4)/load1.

## Verdicts
| id | verdict | severity finder -> verifier | re-run / perturbation |
|---|---|---|---|
| D13-k1-1 | confirm | medium -> medium | classified_merges 0 -> 571 (stamp-skip); also 0 live; null window 62a4f29..: 28/58 |
| D13-k1-2 | confirm | medium -> medium | one injected 504: 0; with retry 571; retry with no fault: 571 |
| D13-k1-3 | confirm | medium -> low | coverage 477 -> 492. The brief defines a verdict by its first line, so the instrument computes the metric as defined; the gap is a missing row for verdicts after line 1 (15/571) |
| D13-k1-4 | confirm | medium -> medium | (untyped) 19/386 -> 13/111 + group 6/275; population 571/477 unchanged |
| D13-k1-5 | confirm | low -> low | header 1 -> 571 (subject-fallback) |
| D13-k2-1 | confirm | medium -> medium | untaught_verdicts=48 words=25 of 149 blocked. Teaching one word drops the count by exactly that word's count; null word keeps 48 |
| D13-k2-2 | confirm | medium -> medium | bare_resolved 11 -> 0 under BRIEF_FILE widening; null dir keeps 11. Count correction: 53 entries / 25 PRs keyed under tools/audit/briefs/, not 49/22 |
| D13-k3-1 | confirm | medium -> medium | cfr_tests 0.0 -> 0.026 (workflow key); cfr_any 0.026 both |
| D13-k3-2 | confirm | medium -> low | fixture 0.181/0.181 -> 0.172/0.181. The bare name `record` appears 0 times in the window, so the exclusion changes no reported number this window |
| D13-k3-3 | confirm | medium -> medium | merge-keyed CFR 0.172 -> 0.121 (6 merges via Nightly/selftest-absorb); head-keyed 0.681 both |
| D13-k3-4 | confirm | medium -> medium | 0.172 -> 0.231 over 26 merges (finder 0.24 over 25; +1 merge, PR 4337, finished after the finder collected). Of the 90 cancelled-gate merges, 14 already count as failures, so the claim holds for 76 |
| D13-k3-5 | confirm | high -> high | head CFR 0.681 -> 0.293 without nightly-status. Conclusions switch 1 time in time order vs 60 shuffled; diff-dependent checks switch close to their shuffled count |
| D13-k3-6 | confirm | medium -> medium | body_rounds_mean 3.07 -> 0.97 (executed only); null holds at 3.07 |
| D13-k3-7 | confirm | medium -> medium | CI s/merge 18,222 -> 31,548; governance share 0.188 -> 0.215; 98.5% of the added seconds from the merge-commit ci.yml push run (116/151 cancelled) |
| D13-k3-8 | refute (-> judge) | low -> low hygiene | share 0.188 -> 0.203 reproduces, but arch-score carries the whole move (268 of 281 s/merge). The cited arch-score.yml line compares job shape and does not classify arch-score as governance; the instrument's rule names GOV files and arch-score is not among them. The finder's own null control (a code-gate job) moves the share more. The sweep-self half holds and moves the share by 0.000 |

Totals: 14 confirm, 1 refute, 0 void. Severity lowered on 2 (k1-3, k3-2).

## Method notes
- k1: run_stats.sh requires origin/main == baseline, so it was run in a private `--shared` clone with origin/main pinned to the baseline. The stub was spot-checked against live REST (/pulls/4291, /commits/62a4f29/pulls, reviews of #4354 #4298 #4338) and matched.
- k3: d13_dora.py reads `runs/p*.json`, which d13_collect.py does not write; the verifiers fetched them from REST `actions/runs` (push, main, window): total_count 606 in 7 pages, the same as the finder. This is a reproducibility gap in the harness, not in the finding.
- k2: window re-fetched live: commits=243 merges=197 api_failures=0. Both harness outputs are byte-identical to the finder's m3.txt / m6g.txt.
