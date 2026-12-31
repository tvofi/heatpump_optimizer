`tests/harness_headers.py` refuses `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` when it costs more than half of its 480 s CPU bound. That is 128 s on one hosted runner and 352 s on another with the same harness and engine, so the check went red by the runner it drew. The 240 s are now seconds of the reference host: the check multiplies them by the runner's own probe (`HPO_PROBE_S`), read through `host_probe.runner_speed_factor`, the function `tests/gate_lock.py` scales its waits with.

Which reading of the rule moves (tests/ is owned): "at most 50% of its CPU bound" is read in the reference host's CPU seconds instead of the CPU seconds of whichever runner the job drew.

What stays: a run without a probe (a developer's box) keeps 240 s; no runner is held to less than before; the kernel's kill bound (480 s), the 60 s bound of the other harnesses and every RESULT comparison are untouched. No budget file is raised and no check is dropped. An invalid probe, or one past host_probe's own maximum of 2.5 times the reference, widens nothing. The widening ends at 1.9: the slowest runner in the logs probed 41.879 s against 22.40 s, 1.87 times. Below 2 the grade also stays under the kill bound.

**What the probe does not explain.** It takes the spread over 12 runs from 2.76 times to 1.49 times. The rest is one host class: the EPYC 7763 costs this harness 190 to 192 reference seconds, every other class 128 to 155. So the check still sees growth unevenly: a growth of this harness is refused from 1.25 times on a 7763 and from 1.55 to 1.88 times on the others. On main the EPYC 9V45 and the Xeons refuse from 1.50 to 1.88 times and the slower hosts from 0.68 to 1.18 times. A growth of exactly 1.5 times on today's cost is therefore refused on the 7763 only; on main the fast runners let it pass as well. No single limit separates 1.5 times the cheapest class (193) from the dearest class as it is (192), so a tighter one would only bring the false reds back.

## Head

0edfebe9de8dd5ea08636970ed8f422d0fd0b600

## Mutation proof

Each line of the fix broken by hand in a throwaway tree, harness runs stubbed; the reds beyond the unbroken tree's:

- the verdict reads `bound * CPU_HEADROOM` again (the revert): "one harness passes on a fast and a slow runner, and at 1.5 times its cost fails on both".
- the impossible-probe guard removed: "a missing, zero or absurd probe widens nothing" (1000 s gives 456).
- the cap removed (576), or set to 2.2 (528): "the widening stops at the cap, under the bound the kernel kills at".
- always widened to the cap: the 1.5 times check, the absurd-probe check and "an unrecorded run past half its bound still fails the headroom (null control)".

## Null control

A harness of 190 reference seconds, the dearest class's cost, passes at factors 1.0, 1.32 and 1.84; at 1.5 times that cost it is refused at all three. Replayed over 24 logged runs, main refuses the frontier in 5 and this head in 0; the 192 grades of the other harnesses in those logs do not change.

## Figures

n/a: read from job logs of ci.yml with `gh api`, which no committed instrument prints. Per run of `tests / fast (3.14)`: the frontier's `cpu=` line and the `host_probe:` line of the same job. "ref" is CPU * 22.40 / probe. The 12 runs since the n-zone engine reached main:

| run | host | probe s | CPU s | ref s | main | head |
|---|---|---|---|---|---|---|
| 52949111142 | EPYC 9V45 | 21.679 | 127.8 | 132.1 | ok | ok |
| 52964032212 | EPYC 9V45 | 22.634 | 137.4 | 136.0 | ok | ok |
| 52957790049 | Xeon 6973P-C | 25.125 | 155.2 | 138.4 | ok | ok |
| 52900488582 | Xeon 6975P-C | 26.153 | 159.6 | 136.7 | ok | ok |
| 52940660780 | EPYC 9V74 | 29.576 | 204.0 | 154.5 | ok | ok |
| 52906850103 | EPYC 9V74 | 29.944 | 204.4 | 152.9 | ok | ok |
| 52924545343 | not logged | 36.748 | 213.2 | 130.0 | ok | ok |
| 52900190657 | not logged | 37.121 | 212.9 | 128.5 | ok | ok |
| 52930275652 | not logged | 37.227 | 216.6 | 130.3 | ok | ok |
| 52956819839 | EPYC 9V74 | 39.015 | 262.5 | 150.7 | red | ok |
| 52912209828 | EPYC 7763 | 41.077 | 352.1 | 192.0 | red | ok |
| 52971666786 | EPYC 7763 | 41.295 | 350.8 | 190.3 | red | ok |

Raw: 127.8 to 352.1, coefficient of variation 0.327. Reference: 128.5 to 192.0, 0.144. The 12 older runs are kept apart because the engine changed between them: the 7763 cost 262 to 266 s before and 351 to 352 s after.

At this head on a cloud Xeon at 2.60 GHz with one other suite running: probe 42.359 s, frontier 348.0 CPU s against 454 s, all 123 checks pass. Unprobed on the same box the frontier cost 410.2 s and is refused at 240 s, as on main.

The closure of tests/harness_headers.py gains tests/host_probe.py and tests/ci_ratchet.py, the only new reads in a `tests/derive_closures.sh --single` recording.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
