## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=ciproxy-57c-r4-t2-s3 model=flash
- Role/Topic: `fixer` / `ciproxy-57c-r4-t2-s3`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/ciproxy-57c-r4-t2-s3`, `refs/heads/handoff-body/ciproxy-57c-r4-t2-s3`

---

# ciproxy-57c-r4-t2-s3 (single-seed shard of `ciproxy-disinfection-57c-form5`)

Override any generic fixer return ref: push ONLY to `refs/heads/ciproxy/disinfection-57c-form5-r4-t2-s3` (read-only otherwise: no PR, no other push, no repairs, nothing re-recorded).
Reason for sharding: `ciproxy-disinfection-57c-form5-r3` completed `T1-seed0.log` cleanly (~20 min wall time per seed with `--jobs 2`) before hitting unexpected termination on the serial 8-run job.

Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`.
Always check Python >= 3.12 with numpy (if not, `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`).
Never block a single shell call > 240 s: start the simulation in background and wait in ~120 s intervals until exit.
Never install `homeassistant`.

## Setup

1. `git fetch -q --unshallow --tags origin; git fetch -q origin main refs/heads/handoff/r12-owner-disinfection-cycle refs/heads/probe/d2-form5`
2. Two detached checkouts outside each other:
   - `H` at `2c4d51f60e0283d16a77a14e8c31b80d39da5e40` (the harness)
   - `T2` at `270a5ff064f180664d48b41365ca7895a426ceb7`
   If either commit/tag cannot be fetched, write `RESULT.md` ending in `VERDICT: SETUP-REFUSED` and push `refs/heads/ciproxy/disinfection-57c-form5-r4-t2-s3`.
3. Save the script below as `/tmp/p57.py` and run `cd H && python3 -I /tmp/p57.py` (must print `PATCHED`; otherwise write `VERDICT: SETUP-REFUSED` with the assertion).

```python
import re,sys
p="dev/audit/harnesses/disinfection_cycle.py"; s=open(p).read()
def sub(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
sub('    async def go():\n        nonlocal short,under,T,R,hotm,spm,rmin,rsum,cred,first,peak\n',
'''    seed=int(os.environ.get("HPO_SEED","0"))
    if seed:
        import numpy as np
        g_=np.random.default_rng(seed)
        co._prices=[{k:(v*(1+1e-6*g_.uniform(-1,1)) if isinstance(v,float) else v) for k,v in p.items()} for p in co._prices]
    from heatpump_optimizer.const import DEFAULT_DHW_WINDOWS as W_
    hm=lambda x:int(x[:2])*60+int(x[3:5])
    wins=[tuple(hm(y.strip()) for y in part.split("-")) for part in W_.split(",")]
    c=dict(missed_in=0.0,missed_out=0.0,tank_starts=0,pump_starts=0,bill=0.0,opens=[]); was=[False,False]
    async def go():
        nonlocal short,under,T,R,hotm,spm,rmin,rsum,cred,first,peak
''')
sub('            hotm+=tank; spm+=space; ',
'''            at=t.hour*60+t.minute; inside=any(a<=at<b for a,b in wins)
            c["missed_in" if inside else "missed_out"]+=max(low-T,0)/60
            if any(at==a for a,b in wins): c["opens"].append([m//1440,at,round(T,2),low])
            c["tank_starts"]+=bool(tank and not was[0]); c["pump_starts"]+=bool((tank or space) and not was[1]); was[:]=[tank,tank or space]
            price=next(v for v in co._prices[min(m//60+2,len(co._prices)-1)].values() if isinstance(v,(int,float)))
            c["bill"]+=price*(tank or space)/60
            hotm+=tank; spm+=space; ''')
sub('return name,dict(on=','return name,dict(seed=seed,windows=W_,**{k:(v if k=="opens" else round(v,3)) for k,v in c.items()},on=')
sub('return name,dict(seed=seed,','return name,dict(outlet_read=co._ctx._thermal_params.pump_max_outlet_c,seed=seed,')
open(p,"w").write(s); print("PATCHED")
```

4. Verify import check:
   `PYTHONPATH="$PWD/tests:$PWD/tests/hastub" python3 -c "import plants, homeassistant; print('ok')"`

## Run the ONE single-seed simulation

From `H` (in background, polling every ~120 s):
```bash
PYTHONPATH="$PWD/tests:$PWD/tests/hastub" HPO_SEED=3 python3 dev/audit/harnesses/disinfection_cycle.py --tree <T2_DIR> --hours 168 --only "disinfection off" --jobs 2 > T2-seed3.log 2>&1
```

Verify:
- `rc == 0`
- `T2-seed3.log` is non-empty, contains **2 rows** (the two 57 C pump houses), and has **no `ERR`** and **no `Traceback`**.

## Result & Push

Write `RESULT.md` containing:
- tree label (`T2`) & resolved commit SHA
- harness SHA (`2c4d51f60e0283d16a77a14e8c31b80d39da5e40`)
- `seed=3`
- `python3 --version`, `numpy.__version__`
- `rc` and `windows`
- for both rows: `missed_in`, `missed_out`, `outlet_read`, `opens`, `water_short`, `tank_starts`, `pump_starts`, `bill`, `peak`.
Judge nothing. Replace host paths and check with `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py` (or check `RESULT.md` and `T2-seed3.log`).
Last line `VERDICT: PASS` only if `rc == 0` with 2 rows and no `ERR`/`Traceback`, else `REASON: ...` immediately above `VERDICT: FAIL`.

Commit `T2-seed3.log`, `dev/audit/harnesses/disinfection_cycle.py`, and `RESULT.md` on top of `2c4d51f60e0283d16a77a14e8c31b80d39da5e40`, push to `refs/heads/ciproxy/disinfection-57c-form5-r4-t2-s3`, and mark `status/ciproxy-57c-r4-t2-s3.json` `done`.
