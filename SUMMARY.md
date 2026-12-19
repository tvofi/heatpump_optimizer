STATUS: FINAL

# R12 pre-intake verifier: D13, lens 2 of 3 (V2 independent)

- **Baseline:** `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree.
- **Input:** `r12pre/find/D13-k1` (5 findings), `-k2` (2) and `-k3` (8). All 15 were examined.
- **Method:** for each finding,
  - the finder's harness was re-run, baseline and perturbation, plus its null control, and both readings are quoted in `verdicts.jsonl`;
  - an independent harness, written by this seat with its own metric definition, measured the claim. These harnesses are under `harness/`.
  - Then the method was attacked: contention, grid (dropping every 2nd and 3rd cell), the null control, reachability, and severity.
- **Machine:** load1 0.40–2.97, thread_factor (nproc) 4. Every reading is a count, or derives from GitHub API timestamps, so none depends on timing.
- **Security/privacy findings dropped:** 0.

## Verdicts

| id | verdict | severity (finder → vote) | one line |
|---|---|---|---|
| D13-k1-1 | confirm | medium → medium | The production `fetchPullsBySha` returns ok=false at stamp 62a4f29, on both the live API and a 3-commit fixture; the fixture without the stamp gives ok=true. Re-run: 0 → 571. |
| D13-k1-2 | confirm | medium → low | `ghGet` makes one curl call and no retry. One 502 in 150 reads takes `fetchWindow` from 50 to 0. The loss is intermittent and a re-run recovers it. The live 5xx rate is unmeasured. |
| D13-k1-3 | **refute** | medium → low if upheld | The facts reproduce: 15 PRs have the verdict line only below line 1. But D13.md output 1 defines a verdict by its first line, and the instrument's 477 equals the finder's own independent 477. The perturbation substitutes a different metric definition. |
| D13-k1-4 | confirm | medium → low | Production `prClass` over git titles: 386 untyped, which include all 275 group-id titles. The line computes the key it names. The brief asks the seat for the four-lane split, not this line. |
| D13-k1-5 | confirm | low → low | Production `enumerateMerges` in subject mode counts 1 merge (the stamp); 571 first-parent subjects read `Merge pull request #N`. |
| D13-k2-1 | confirm | medium → medium | The independent parse gives 48 of 149 blocked verdicts untaught, across 25 words. Driving bus.sh `mechanical_block` shows exact-word matching. The "27 mechanical spellings" bucket is a judgement call; a strict count is 12. 11 untaught blocks fell at round ≥3, where the class gates dispatch. |
| D13-k2-2 | confirm | medium → low | Split reproduced through the CLI `--normalize-friction-keys` and `frictionResolves`; the layout.json moves predict 18 of 18. The 49 "missing path" entries all land on one key, the canonical legacy path, so they are neither split nor lost. The documented rule is broken for 2 entries in the window. |
| D13-k3-1 | confirm | medium → medium | All 151 CI push runs have distinct, sha-bearing names. Keyed by workflow path the rate is 4/151 = 0.026; keyed by name it is 0. |
| D13-k3-2 | confirm | medium → low | 0 delivered check runs are named `record`, against 226 named `governance / record`. The exclusion is inert, but it changes no number in this window: `record` never failed at a merge commit. |
| D13-k3-3 | confirm | medium → medium | Keyed by workflow path, 20 merges fail: 14 through CI and 6 only through nightly or selftest-absorb runs. |
| D13-k3-4 | confirm | medium → medium | One pending gate has since finished, so the reading is now 26 measured merges and 6/26 = 0.231, against the finder's 25 and 0.24. Correction: 14 of the 90 cancelled merges are counted as failures, so cancelled runs distort the numerator as well as the denominator. |
| D13-k3-5 | confirm | high → medium | The conclusion of the last finished scheduled Nightly predicts nightly-status at 115 of 115 runs, so the check is diff-independent. Only 31 of the 44 bodies answer a red that was actually at that head; 13 carry pre-emptive template text. The check is non-required and correctly reported a real six-day Nightly failure, so the cost is a distorted metric rather than a review round. |
| D13-k3-6 | confirm | medium → medium | 357 rows: 245 skipped, 112 executed. Means 3.08 against 0.97; 19 heads have no executed run. |
| D13-k3-7 | confirm | medium → medium | Selected by workflow path: 18,222 s + 13,326 s = 31,548 s per merge, share 0.215. Side effect: body_rounds also moves from 3.07 to 4.07 under the finder's mode. |
| D13-k3-8 | confirm | low → low | sweep-self is a textual twin of `sweep` but adds only 13.1 s per merge; arch-score (267.9 s) carries the whole move. "As budget-raise-gate.yml" describes the file's shape, not a governance role, so classifying arch-score is a judgement call. |

**Totals:** 14 confirm, 1 refute (D13-k1-3, which goes to the judge), 0 void. Severity votes lowered on 6 findings: k1-2, k1-4, k2-2, k3-2, k3-5, k3-8.

## Re-run notes
- **k1:** `run_stats.sh` refuses to run when origin/main is not the baseline, so it was re-run from a local clone with HEAD and origin/main both pinned to the baseline.
- **k3:** the finder's commands do not build `runs/p*.json`. The 7 pages of main push runs (606 in the window, matching the finder) were fetched separately.
- **k2:** window.json was regenerated and gives the finder's population: 243 commits, 197 merges, api_failures=0.
