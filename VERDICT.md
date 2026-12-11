Fix review: blocked 9c0110ab69ecb5f657052ddf3ba25730fa66d69c class-open: flat two-zone DHW first space solve ships 108.632169 while the guess-energy 0.20x seed reaches 108.459112 on Haswell at base and head; the race drops that seed as Nehalem-only

bus-nonce: c05b515badf6016a0cdb2736bb099e9c

Round 1 of this reviewer seat on #4240.

## Block

class-open (fix-review.md step 6). The finder's harness, `dev/audit/harnesses/r11_d0_solver_basins.py probe winter_typical winter_moderate flat`, run under `cloud-setup.sh` (OPENBLAS_CORETYPE=Haswell, a kernel class CI's runners load), prints for the two-zone `flat` cell:

- at base 9fcab2c0e8: `CELL flat prod=108.632169 ncand=5`, `seed guessdeep ... refined=108.459112 d=-0.173058` (ev/finder_probe_base.log:23,33)
- at head 9c0110ab69: `CELL flat prod=108.632169 ncand=7`, `seed guessdeep ... refined=108.459112 d=-0.173058` (ev/finder_probe_head.log:27,39)

The same basin also shows in my mutant m4 (reference argument replaced by `init_base`, so the 0.20x seed is anchored on the guess's energy), where production ships `dhw_seed_gap[flat] f_prod=108.459112` (ev/optimality_mutant_m4.log:131).

So on the pinned kernel the DHW path's first space multi-start still misses a basin that one of the harness's own seeds reaches, by 0.173 objective units. That seed is the guess's energy at `_DEEP_LOW_ENERGY_START_FRACTION`, a start the space-only path already carries on two-zone installs (`_space_only_starts`: `energy * f for f in fractions`) and the DHW path does not. This is the D0-s1-01 class: the DHW path lacks a seed the space-only path has, and a basin is missed because of it.

The diff narrows the race in `tests/optimality.py` so that it adds only the thermostat seeds. Its comment gives the reason: "Wider anchors (the clipped schedule, the guess's energy at 0.20x) win basins on the Nehalem kernel alone, so they pin no fix". The body says the same ("Disclosed self-correction ... so that wider race read red by kernel alone"; K3). On Haswell that premise is false for the guess-energy 0.20x seed. The clipped schedule (`ref`) does not win on Haswell (+0.118517), which is consistent with the body. So the seam is dispositioned on a premise the harness refutes on the pinned kernel. A narrowed race passing at the head therefore does not show that the class is closed. The section title ("brackets the thermostat and guess anchors") still says the race covers the guess anchor, but the challenger no longer adds it.

To clear the block, do one of these:
- add the seed, or otherwise close the seam, and put the guess's 0.20x anchor back into the challenger. That changes the start count the `## Raise justification` and the `stress.py`/replay re-scales were derived from, so those need re-deriving;
- or disposition this seam with its Haswell measurement, not as Nehalem-only, and route it under `finding-propagation.md`.

## Findings

- Note: mutation-proof-stale-line: `vacuous_probe.py` at the head prints `C LINE-REVERT UNMEASURED: custom_components/heatpump_optimizer/optimizer.py:6007`. The body's `## Mutation proof` names the same mutant at `optimizer.py:5963` (85b82cc057). The main merge 2a16a42e82 moved it, and `--rekey-body` re-keyed only `## Unpinned sites`. At the code head 4f14cda4a2 the probe reads `PASS -- rule A 0, B 0, C 0`. I ran the mutant at 6007 (m1): it is killed, `TypeError: ... missing 1 required positional argument: 'objective_batch'`, a positional-shift kill, as the body discloses. Reason-bearing kills are m3/m4 below. Not vacuous; the body line needs re-keying. Carry: dismissed: the next head's body re-keys the line, and the mutant is measured killed here
- Note: claim-file-stale-comment: `tests/golden/claimed_drift.txt` at the head carries a comment-only `# R11-SEAM-product-text: ...` block. Main's v10.3.1 stamp (13ff565ec0) emptied it, and the driver merge e75805fad3 carried it back. It holds no fixture name, so `env_drift.py` reads it as a comment. Paperwork only. Carry: dismissed: the next stamp empties the list
- Follow-up: the raise (`tests/replay.py` owner `cpu_ratio`, `stress.py` ratios and DHW rows, the replay job's `timeout-minutes`) is priced on a seven-start set. I did not judge it, because the block above may change the start set. A re-cut re-derives it, and the next reviewer judges the payments then. Carry: dismissed: re-derived by this PR's next head, judged at its review

## Evidence

- RESULT head: ev/HEAD.txt = 9c0110ab69ecb5f657052ddf3ba25730fa66d69c; the worktree was checked out at that SHA. Role contracts unchanged against main (`git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty).
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc 0 against origin/main 1a856f0080 (ev/merge_tree.txt). No conflict.
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- RESULT optimality at head (Haswell): `ALL 94 OPTIMALITY CHECKS PASSED`, 4m54s. Every `dhw_seed_gap` reads +0.000000 (ev/optimality_head.log).
- RESULT mutants (`tests/optimality.py`, hand-applied in `git archive` copies; diffs in ev/mutant_m*.diff):
  - m1 LINE_REVERT optimizer.py:6007 (`init_base,`): killed, TypeError (positional shift).
  - m2 `if two_zone` -> `if True`: killed only by `the DHW path's thermostat 0.35x seed is a two-zone start only`. That is a structural pin, and on Haswell no behavioural check sees it; the body's K1 places the behavioural red on Nehalem only.
  - m3 both thermostat seeds deleted: killed. winter_typical gap +0.758088 and winter_moderate +0.230915 fail, matching the body's N1 to the digit.
  - m4 reference replaced by `init_base`: killed (winter_typical +0.740660, winter_moderate +0.230915, and the ftol check).
  - m5 `if two_zone` -> `if False` (two-zone loses the 0.35x seed): killed (winter_typical +0.758088, plus the structural pin).
- RESULT finder's harness (`r11_d0_solver_basins.py probe winter_typical winter_moderate flat`, Haswell), base -> head. winter_typical prod 88.534453 -> 87.776365 (refrank0.35 d -0.758088 -> 0). winter_moderate 107.087218 -> 106.856303 (refrank0.2 d -0.230915 -> 0). flat 108.632169 -> 108.632169, with guessdeep d -0.173058 at both ends (the block). The base's winter_typical guessdeep d -0.017428 is closed at the head.
- RESULT goldens: `GOLDEN_MODE=drift python3 tests/env_drift.py --all 9fcab2c0e8` rc 0. `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56`. May-drift moved: shoulder_two_zone, tariff_plus_two_zone, winter_two_zone_dhw, as the body's G1 states (ev/env_drift_all.log).
- RESULT mandate: 6893738184 on #3394 reads `IN FORCE` (scope all, until 2026-12-15T12:00Z) through `merge_pr.sh`'s `mandate_in_force` reader at origin/main.
- RESULT CI: `merge_train.py classify 9c0110ab69 --pr 4240` still reads `rc=3 WAIT ... pending: gate red: none` at 08:58:10 UTC (ev/classify_last.txt). A blocked verdict does not wait on it. `review_packet.py` refused head-ready: classify was unreadable through GraphQL at render, and the REST-backed loop above read WAIT.
- Not re-derived: R1/R2 (owner replay, about 12 CPU-minutes a run), S1-S3 (stress re-scale), F1-F5 and K1-K3 (Nehalem/other-kernel probes, scratch drivers not in the tree). These are unverified by this seat.
