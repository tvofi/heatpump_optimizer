# Big Batch Mutation Run — Shard 6/6 (`5870f5178e`)

Status: REFUSED TO START

## 1. Exact Command Run and `N` (`merge-base`)

- Target commit: `5870f5178e` (`5870f5178e5576d7df64f197f8991f18435b4ff5`)
- `N` (`git merge-base origin/main 5870f5178e`): `a5b4956115a9a399e00bf0a157b2f22779569653`
- Interpreter: Python `3.14.7` (pinned CI venv; `/opt/hpo/venv-ci/bin/python` not present)
- Command:

```bash
N=$(git merge-base origin/main 5870f5178e)
PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  "$PYTHON" tests/mutation_table.py --scope changed --base "$N" --pin-killed --shard 6/6 > /tmp/pins5-6.log 2>&1
```

## 2. Exact Unpiped `rc`

`rc=1`

## 3. Entire Output of `/tmp/pins5-6.log` (Tool Refused to Start)

```text
MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
    - custom_components/heatpump_optimizer/pump_arbiter.py:_effective BOOLOP 87562848: disposition names no site the inventory generates (old pin '                            inp.params.one_store and inp.params.combi_read_lower_probe,')
    - custom_components/heatpump_optimizer/tank_memory.py:TankMemory.async_fallback BOOLOP ec2bf716: disposition names no site the inventory generates (old pin '        buf_id = None if (params.one_store and not params.combi_read_lower_probe) else config.buffer_tank_temp_entity')
    - custom_components/heatpump_optimizer/tank_memory.py:TankMemory.stand_in.level BOOLOP 37f30354: disposition names no site the inventory generates (old pin '                if params.one_store and params.combi_read_lower_probe:')
    - custom_components/heatpump_optimizer/tank_memory.py:TankMemory.stand_in.level BOOLOP fcc66bd7: disposition names no site the inventory generates (old pin '                if params.one_store and not params.combi_read_lower_probe:')
    - custom_components/heatpump_optimizer/tank_memory.py:TankMemory.stand_in.level GUARD_OFF 37f30354: disposition names no site the inventory generates (old pin '                if params.one_store and params.combi_read_lower_probe:')
    - custom_components/heatpump_optimizer/tank_memory.py:TankMemory.stand_in.level GUARD_OFF fcc66bd7: disposition names no site the inventory generates (old pin '                if params.one_store and not params.combi_read_lower_probe:')
    - custom_components/heatpump_optimizer/tank_memory.py:tank_levels BOOLOP f51c7e04: disposition names no site the inventory generates (old pin '    if combi and (not read_lower or dhw.entity_id is None or buffer.entity_id is None or dhw.entity_id == buffer.entity_id):')
    - custom_components/heatpump_optimizer/tank_memory.py:tank_levels GUARD_OFF f51c7e04: disposition names no site the inventory generates (old pin '    if combi and (not read_lower or dhw.entity_id is None or buffer.entity_id is None or dhw.entity_id == buffer.entity_id):')
    - custom_components/heatpump_optimizer/valve_store.py:_settled_groups CMP_BOUND 8d344196: disposition names no site the inventory generates (old pin '        open_ua = np.where(water > zones.node(air, slab), ua, 0.0)')
```

## 4. Counts

- Pool status: empty / not constructed (tool refused to start due to ledger vs deterministic inventory disagreement)
- Sites driven: `0`
- Killed: `0`
- Surviving: `0`
- Not run: `0`

## 5. Verbatim Survivors and Sites Not Run

- Survivors: none (tool refused to start)
- Sites not run: none (tool refused to start)
