STATUS: FINAL

# R12 pre-intake verifier — D13, lens 3 of 3 (V3 reach and class)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree and per-slice clones (origin/main pinned to the baseline in the clones only). Input: `r12pre/find/D13-k1` (5), `-k2` (2), `-k3` (8) = 15 findings. Every harness, perturbation and stated null control was re-run; both readings are quoted in `verdicts.jsonl`. Every number is a count or ratio from API data (contention-immune); load1 during the runs was 0.3–3.2.

## Verdicts

| id | verdict | severity (finder → assessed) | class |
|---|---|---|---|
| D13-k1-1 | confirm | medium → medium | bug |
| D13-k1-2 | confirm | medium → low | bug |
| D13-k1-3 | confirm | medium → medium (narrowly) | bug |
| D13-k1-4 | confirm | medium → low | hygiene |
| D13-k1-5 | confirm | low → low | bug |
| D13-k2-1 | confirm | medium → medium | bug |
| D13-k2-2 | confirm | medium → medium | bug (guard arm) |
| D13-k3-1 | confirm | medium → medium | bug |
| D13-k3-2 | confirm | medium → low | bug (latent) |
| D13-k3-3 | confirm | medium → medium | bug |
| D13-k3-4 | **refute** | medium → not earned | definition |
| D13-k3-5 | confirm | high → medium | bug |
| D13-k3-6 | confirm | medium → medium | bug |
| D13-k3-7 | confirm | medium → medium (weakly) | bug / possibly hygiene |
| D13-k3-8 | confirm | low → low | hygiene |

Totals: 14 confirm, 1 refute, 0 void. Security or privacy findings dropped: 0.

## Reach (lens 3)

- k1-1 and k1-5 reached real CI: the v10.4.10 stamp-push `governance / record` job (152056574435) printed the same skip line, `STATS: 1 merged` against 4 first-parent merges, no histogram, and exited 1.
- k1-2: 0 of 25 recent real record-job logs hit an HTTP 5xx. CI windows hold 1–3 merges, so the defect shows only on round-sized audit windows. Severity lowered to low.
- k1-4: 0 of the 19 untyped no-verdict merges belongs to an exempt class, so the bucket conflates nothing the line exists to separate. Severity lowered to low.
- k3-2: `governance / record` failed at 0 of 116 merge commits, so the broken exclusion changes nothing in the window (0.172 = 0.172). Severity lowered to low.
- k3-4 refute: 14 of the 20 merge-keyed failures come from merges whose merge-commit gate was cancelled, so cancelled-gate merges are measured, not counted as non-failures. The `measured-only` arm drops 14 observed failures along with 64 denominator merges. It goes to the judge as disputed.
- k3-5: the diff-independence is real (1 switch against 60 under shuffle). Most of the 44 `## Red checks` answers are not owed under `policy_lint.mjs` (nightly-status is a `MAIN_STATE_REPORTERS` member; 11 owed), and the red reports a real nightly failure on 6 consecutive nights. Cost exceeding catch is not measured, so severity drops to medium (an instrument that cannot compute its metric: 0.681 against 0.293).
- k3-3: the 6 foreign merge-commit failures are 5 scheduled and 1 dispatched Nightly run. None of them tests the merged diff.

## Seam-rule gaps noted

- k1-2: the `ghGet(` grep misses the default-parameter callers `confirmGapMerge` and `fetchPullsBySha`.
- k2-1: a third posting path, `tools/audit/seat/cloud_relay.sh:260`, is not named.
- k2-2: the same alias split covers dimension briefs (15 aliased, 8 not); the rule names only roles.
- k3-1: the same keying appears in `dev/audit/rounds/round4/D11/d11_own_D11-05.py:77`.
- k3-5: `governance / delivery-status` has the same diff-independent shape.

## Harness notes

- k3: `d13_collect.py` does not fetch the `runs/p*.json` push-run pages that `d13_dora.py` reads. They were fetched separately (`actions/runs` branch=main event=push, 606 runs, 7 pages). One merge-commit gate drifted live (None → success), so the measured-only arm now reads 26 merges and 0.231.
- k1: `run_stats.sh` needs origin's URL to be a github.com URL (`repoSlug`).
- k2-2: the finder's perturbation moves only the guard arm. A verifier one-line perturbation (`policyKeyIndex` values through `locate()`) moves the missing-path arm 7 → 0.
