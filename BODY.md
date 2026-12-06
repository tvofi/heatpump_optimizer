Mutation-test debt for `custom_components/heatpump_optimizer/device_prefill.py` (R11-MUTPIN-device-prefill). The module's one unpinned site at the merge base is now pinned: kill rate **1/1** sites in scope, 0 equivalent, 0 gap. It is the mutpin box's drain at 004f30d3f5 (`seats/device_prefill` of 8c3e7032fe), applied with `mutation_table.apply_drained` against this tree, which re-keyed the anchor unchanged (`resolve GUARD_OFF 8dd2bd23`, `old` `        if source is None:`). The site did not move and no other PR pinned it between the box's head and the merge base: the base's `--list GUARD_OFF` draws it UNPINNED at `device_prefill.py:256`, the line the box drained. The survivor register holds no device_prefill.py row at either end, and the box left no survivor (`survivors.txt` empty, `DRAIN: measured, 1 anchor(s) to record, 0 site(s) left for a human verdict`).

What the pin rests on: GUARD_OFF turns `resolve`'s `if source is None: continue` into `if False:`, so a device record from a platform with no `_SOURCES` table reaches `table, signature, separator = source` and raises `TypeError: cannot unpack non-iterable NoneType object`. `tests/config_flow_steps.py`'s `options_device_prefill` block seeds the device with `platform="some_other_integration"` and asserts "a device from an integration with no table is read by name, and the page lists every role that came from a name and names no source"; under the mutant `async_step_modbus_prefill` → `resolve_with_fallback` → `resolve` raises before that check, rc 0 → 1. That script owns the options-flow device pre-fill, so the pin sits in the behaviour's own driver. The diff adds the ledger record only; the killing check predates it.

D12 combination matrix: the diff changes no `custom_components/` or `www/` line, so no axis's behaviour changes and every golden is untouched by construction. The pinned line reads only the entity registry's platform per record; it reads no buffer, secondary heat, mixing valve, DHW, control surface, optional sensor, emitter, zone or cooling key. Its two rows are a tabled platform (`tuya_heat_pump`, the same block's earlier checks) and an untabled one (`some_other_integration`, the killing check).

## Head

d0a41c4aec98f28e4858fb26fbecbb22000a8661, merge base 8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a (= origin/main at 2026-12-06T10:26Z).

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/config_flow_steps.py'`, the spec's `old` being `if source is None:` with its two following lines (so it occurs once) and `new` the same with `if False:`. At the head:

```
mutant_run: per-mutant timeout 98s = max(60, 3 x max(tests/config_flow_steps.py recorded 32s, this host's baseline 23.8s))
SURVIVED NULL
KILLED resolve_GUARD_OFF_256
```

The same spec and command at the merge base 8a9c9a5e54 print `SURVIVED NULL` / `KILLED resolve_GUARD_OFF_256`: the killing check predates this PR, so what is alive before is the ledger's reading, not the mutant (`mutation_table.py --list GUARD_OFF` draws the site `UNPINNED` at the base and `pinned` at the head). The mutated run's failure, by hand (`sed` on line 256, then the script): rc 1, the traceback ending in `device_prefill.py`, line 258, in resolve — `TypeError: cannot unpack non-iterable NoneType object`, raised from `options_device_prefill` at its `some_other_integration` submit.

## Null control

The NULL mutant (no edit) SURVIVED at both ends, so the kill is the edit's. The unmutated `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` is rc 0 (inside mutant_run's NULL run), with the untabled-platform check `ok`.

## Figures

- device_prefill.py unpinned sites, base 1 → head 0: `python3 tests/mutation_table.py --list <OP> | grep 'heatpump_optimizer/device_prefill.py' | grep -c UNPINNED`, run per operator: GUARD_OFF 1 → 0; BOOLOP, CLAMP_DROP, CMP_BOUND, CONST, RAISE_DEL and RETURN_DEL read 0 at both ends. Sites listed for the module: 12 at both ends (BOOLOP 2, GUARD_OFF 5, RETURN_DEL 5). A rule that missed the site would read 0 at the base.
- Kill rate: 1 killed / 1 in scope (in scope = the base's UNPINNED device_prefill.py rows over every listed operator); 0 equivalent, 0 gap.
- Survivor register rows for device_prefill.py: `grep -c heatpump_optimizer/device_prefill.py tests/mutation_survivors.json` reads 0 at the base and the head; no `tests/mutation_ledger/survivor_triage/device_prefill.py/` exists at either end.
- Scope: `python3 tests/closure.py select --diff 8a9c9a5e54` prints `MODE: SCOPED -- 1 script(s) run, 39 scoped out`, naming `tests/entities.py` (`ALL 2896 ENTITY CHECKS PASSED`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
