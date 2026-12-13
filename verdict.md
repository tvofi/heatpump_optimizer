Fix review: merge c6ee3caf9448e027c8bfe8faf859cdd713101ce7

bus-nonce: 9b312f351b3095a1a48b1d84a50c0a03
pending-ci: gate

Round 2: a later round over the reviewed head ddaa547f289ce76f38c6fa9fe60150315fa2f95e. Scope: delta (review packet `## Review scope`).

## Findings

- Out of scope: `heat_energy.HeatEnergy.observe_mode` (`heat_energy.py:472`) and the flow meter's duty (`flow_meter.py:307`) still take the duty from the mode select's dwell (`observed_duty(signals.mode.key, signals.mode_live)`). They never read the actual-duty role, and they follow an owned write on a select that echoes it. This is the round-1 finding plus the flow-meter site the body's grep returns. The body routes it under `## Forward-carry` to this group, pending an orchestrator ruling. That ruling is the `fixer.md` own-group exception, and the roster entry is in place on origin/handoff/audit-r11-roster (item 886c2ffb). I read this from code and did not measure it. Carry: R11-OUTSIDE-DHW-EVIDENCE-P2

## Evidence

- Head: the PR head read by REST is c6ee3caf9448e027c8bfe8faf859cdd713101ce7, matching `ev/HEAD.txt`. The merge base with origin/main is bc53152a0b. `git merge-tree --write-tree origin/main <head>` exits 0 (385c9208b5, `ev/merge_tree.txt`), so the head merges cleanly.
- Policy currency: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Delta, from `git log --no-merges <reviewed>..<head> --not origin/main`. Production: 3ff8f3c25d, in which `duty_ledger.dhw_evidence` takes `served` first, and `pump_arbiter._observe` passes `pump_signals.read_duty(_reader(inp.hass, inp.config))[0]`. Docs: 59183d27e6. Harness: e10740f4c0 adds `--duty`, and 0cb79e12fc lands the round-1 probe as `dev/audit/harnesses/dhw_duty_entity.py`, along with its closure entry 63d10c0a6b. Tests: 13721cc7b9. Pins: c85c87a943 and the bot's 9a4f749941. Everything else is main merges.
- Round-1 block (`class-open: axis d12 unenumerated (e.g. heat_pump_duty_entity present ...)`): resolved. The landed probe at the head prints `planned=dhw select=DHW_(Hot_Water) assumed=False duty_entity=heating ... actual=space verdict=space-instead dhw_min=0` and `assumed=True duty_entity=hot_water ... actual=dhw verdict=delivered dhw_min=15` (`ev/duty_probe_head.txt`). At ddaa547f28 the same probe gives `delivered` and `unknown` (`ev/duty_probe_ddaa547.txt`). The `duty_entity=None` rows are identical at both ends, which is the null control. The D12 cells the body names for the duty role are each a `block_duty` check: duty present with mode present and absent, and duty present with the DHW set-point present and absent. Rows 1-11 are the absent cells.
- Failing test first: the head's `tests/block_duty.py` over ddaa547f28's tree gives `8 of 282 BLOCK DUTY CHECKS FAILED` (`ev/failing_first.txt`): six on `predicate false` and two on the `dhw_evidence` arity. At the head: `ALL 282 BLOCK DUTY CHECKS PASSED`.
- Step 1 (mutation proof), 7 hand mutants on the delta's production lines (`ev/mutants.txt`, driver `ev/mutants_driver.py`), all killed by `tests/block_duty.py`:
  - M1, the duty branch deleted: 7 failed.
  - M2, `served != "space"`, so defrost and idle count as hot water: 2 failed (precedence, row 14).
  - M3, only `dhw` decides: 6 failed.
  - M4, the climate placed above the duty: 3 failed.
  - M5, `_observe` passes None: 6 failed.
  - M6, `_observe` passes the stamp `[1]`: 2 failed.
  - M7, only dhw and space decide: 2 failed.
- The round-note probe `vacuous_probe.py --head c6ee3caf94 --base bc53152a0b --body <PR body>` prints `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- Step 2 (harness at both ends). I ran the ported `dhw_echoed_mode.py` from the head at ddaa547f28 and at the head (`ev/harness_both_ends.txt`):
  - default: `yes` at both ends (the null control).
  - `--duty heating`: `yes` at ddaa547f28, `no control_flat=space-instead` at the head.
  - `--duty hot_water --assumed`: `no`, then `yes`.
  - `--assumed`: `no` at both ends.
  These agree with the body's figures.
- Step 6 (other configurations): I probed duty × a `both` step × the `Heating + DHW`/`DHW (Hot Water)` select × readback/assumed (`ev/both_step_probe.py`, built by this reviewer; output in `ev/both_step_probe_head.txt`). Duty `hot_water` closes `dhw delivered dhw_min=15`. Duty `heating`/`defrost` closes `space delivered dhw_min=0`, the same as the base's readback `Heating + DHW` row 10. With the duty unset, every row matches rows 4 and 10. No defect was found.
- Kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/block_duty.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels.txt`).
- Step 14: `tests/structure.py` at the head prints `ok module_excess_loc 21561 <= 21561` and `STRUCTURE RATCHET PASSED`. No budget file, golden or claim file is in the three-dot diff. The docstring payment for the +1 line is a correction: the old text named the mode select alone as the ledger's evidence. The new killed_by pins are mutants of this diff's own sites.
- Step 5: VERSION, manifest.json and RELEASE_NOTES.md are absent from the three-dot diff. The two-dot delta shows them only through main's stamps.
- Widening (step 12): the production delta touches `pump_arbiter._observe`, which runs on every observe and control pass. The risk is a throw-away `InputReader` built per pass with `hass=None` in fixtures. That is covered: `tests/features.py`'s `_observe` fixtures carry `hass=None`, and CI's fast lanes run them. Nothing further widened.
- CI: I polled `merge_train.py classify c6ee3caf94 --pr 4258` from 03:40 to 04:16 UTC. The last line is `WAIT c6ee3caf9448e027c8bfe8faf859cdd713101ce7 pending: gate red: none` (`ev/classify.log`). The REST check-runs at 04:17 show `tests / mutation`, `governance / instrument-self-tests`, `tests / coverage` and all four `tests / fast` shards succeeded, `tests / closures` in progress and `tests / coverage-ratchet` queued. Two earlier `gate` runs concluded failure while lanes were pending, and classify reads no red. Hence the `pending-ci: gate` line.
