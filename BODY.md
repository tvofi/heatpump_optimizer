R11-REINTAKE-dhw-seeds (D0-s1-01, verified medium, class P4). Stopped under the orchestrator ruling on mandate 6893738184 (option 1, variant m): m closes the finder cells on all four kernels and turns `tests/optimality.py` red on all four, at #921's stop-rule check (the cell's shipped objective 106.468952 -> 107.265778, Haswell) and at the D0-s1-01 section's wood-coil-unsensed row (+0.056). The question, the per-kernel figures and a six-set two-zone table are in BLOCKED.md on refs/heads/handoff-wip/r11-reintake-dhw-seeds-r3.

- `optimizer._space_starts` serves both space paths. The DHW path passes `dhw=(headroom, G)`, G the guess energy inside the headroom as main computed it. Two zones: [guess, PR(G), PR(0.2 E), PR(0.35 E), all-off], E the thermostat's demand cut to the headroom. One zone: main's [guess, PR(G), headroom/2, PR(0.35 G), all-off]. Five starts on both.
- `tests/stress.py` and `tests/stress_budgets.json` byte-identical to origin/main; no budget raised.

## Head

`dbfa6e50d5963e715c1ffec69bb7a2f1f3029a10`, merge base `7c3931e760`. It is not a handoff head: the seat stopped by the stop channel.

## Mutation proof

n/a: stopped before the handoff. Probes run at this head (`mutant_run.py --probe --diff 7c3931e760...HEAD`, the #224 stage 3 block of tests/features.py through features_block.py) print PROOF on every `_space_starts` mutant drawn; they are in BLOCKED.md.

## Unpinned sites

- none pinned yet: the four stale `_space_starts` pins are deleted, and `mutation-autofix` pins the rewritten lines once a set is ruled. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator ruling)

## Null control

`env_drift.py --all 7c3931e760` (Haswell): NO UNCLAIMED DRIFT over 56 scenarios with no claim. The flat-fee null control block of tests/features.py: ok on SkylakeX, Haswell, Sandybridge and Nehalem (`cloud-setup.sh --kernels`, red on none).

## Figures

All figures are in BLOCKED.md on refs/heads/handoff-wip/r11-reintake-dhw-seeds-r3, with their commands.

## Red checks

- `tests / mutation` at dbfa6e50d596: red by construction on the 7 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- Variant m reddens `tests/optimality.py` (#921 stop rule, wood-coil-unsensed) on four kernels; no measured five-start two-zone set closes both finder cells without regressing one of them. The stop file on refs/heads/handoff-wip/r11-reintake-dhw-seeds-r3 asks for a ruling between three options. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator ruling)

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
