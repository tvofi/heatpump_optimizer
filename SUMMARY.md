STATUS: FINAL

# R12 pre-intake verifier — D5, lens 3 of 3 (V3 reach and class)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktrees. Input: `r12pre/find/D5-k1` (51), `-k2` (45), `-k3` (178) = 274 findings.
Per finding: harness re-run, perturbation re-run, null control re-run (readings quoted in `verdicts.jsonl`), then lens 3: reach on a real reader path / real Home Assistant, severity earned by consequence, class, and the claim against the cited lines.
Verdicts: `confirm`, `refute` (goes to the judge, does not kill), `void` (harness does not move under its own perturbation).

## Tally (verdicted 274 of 274; pending 0)

| verdict | count |
|---|---|
| confirm | 271 |
| refute | 3 |

| slice | confirm | refute | void |
|---|---|---|---|
| k1 | 50 | 1 | 0 |
| k2 | 44 | 1 | 0 |
| k3 | 177 | 1 | 0 |

Security/privacy findings dropped from output: 0.
Findings where the lens-3 severity differs from the finder's: 6.

## Refuted and void

- D5-k1-29 — refute: The claim that no file of that name exists anywhere is contradicted: git ls-files at the baseline lists dev/audit/rounds/round3/D2/window_size_sweep.py, a pre/post sweep matching the comment's description. The C2 defect survives only as a stale directory prefix (tools/audit/round3 -> dev/audit/round
- D5-k2-43 — refute: The doc promises at :9-11 only that a measured figure 'says so', and the cited text does: 'in the validation scenarios', 'on the winter scenario', 'measured, it costs about 5%', 'measured at roughly +34%', and the comfort table is introduced as 'a one-off measurement on the author's house... cold Ja
- D5-k3-118 — refute: The only counted '95-word sentence' at L10-14 is a lead-in plus a four-row aligned table ('condition -> owed to ...'), which the harness joins into one sentence because rows carry no terminal punctuation; every prose sentence in the docstring is under 40 words, so C5 is not violated by my reading.
