archscore: `hub_solve_writes` ends within a minute on batch D2's tree. Outside code is no longer read as handing a callable to itself.

This is 40ec1fc4 (`handoff/r12-archscore-c15-memo`, merge verdict given), commit b3333e06 and a merge of main fa4cebec, whose two closure ledgers the merge driver joined as sets. It lands before batch D2 or with it. Batch F takes 40ec1fc4 and does not need this one.

**Cause.** `hass.async_add_executor_job(_run_in_process, fn, args)` was read as handing `_run_in_process` every value of the call, itself among them. Its `fn` then held two callables, so each job was read together with every other, and the walk below them was repeated each time one grew.

**A value moves on D2's tree (f040aad2): 4 to 0.** Four false counts go; the tree did not change. They were `charge_offset_space_k` and `charge_offset_dhw_k`, each through `_current_state` and `_thermal_params`, at `thermal_model.py:1207` in `ThermalParameters.from_config`. That line writes `params = cls(**values)`, a new object. The hubs reached its `config` argument from other jobs. The orchestrator accepted 0 on two conditions the reviewer checks: that line writes no hub on any of D2's call paths, and a hub write inside a job given to `_run_in_process` or to `async_add_executor_job` still reads 1.

**What it gives up.** Outside code that calls `f(f)` of its own accord is not followed; `ABOUT.md` says so. A callable given behind itself, `run(f, f)`, is.

**Also here.** A dataclass whose own `__setattr__`, property setter or descriptor default calls what it is given reads 1 again, as at f407f540; at 40ec1fc4 it read 0.

## Head

6dbbbf1bf527cb35553d464f991454d431c33aa4

## Mutation proof

`hub_forwarders` in `tests/arch_score.py`, 41 checks, all pass. Eight hand-made mutants of `common.py`, each run against it, each fails a row: the callable is handed to itself; every argument of `partial` is taken for its callable; the partial mark is dropped in a call by outside code; and the dataclass rule ignores `__setattr__`, a property setter, a descriptor default, a metaclass, or a decorator. The second and third survived at 40ec1fc4. One further survivor there was a redundant condition, now removed.

## Null control

The whole vector on main 659aa761 is the same line for f407f540 and for this `common.py`. A write planted in `solve_pipeline.py` on batch F's tree still moves the value from 0 to 1. Four rows hold that a hub write inside a job, given to the executor or to a forwarder it runs, reads 1.

## Figures

`hub_solve_writes` alone, processor time and peak memory, on one Mac under load, at `common.py` sha256 f112b46bbdccc04e, which the merge of main leaves as it is:

| tree | f407f540 | 40ec1fc4 | here |
|---|---|---|---|
| batch D2 f040aad2 | 4, 38 s, 430 MB | 4, 316 s, 702 MB | 0, 33 s, 296 MB |
| batch F c19f3a29 | 0, 133 s, 436 MB | 0, 13.5 s, 252 MB | 0, 15 s, 245 MB |

- ddc3ea51dd7 (batch F before its part P3): 0, 15 s, 229 MB.
- Whole vector on main 659aa761: 80 s of processor time and 849 MB, against 60 s and 729 MB at 40ec1fc4 and 89 s and 783 MB at f407f540, one run each. Not measured on fa4cebec.
- Red-team cases on the pin: `rt_11_params_kwargs_bag` NULL and `rt_72_hub_partial_forwarder` WORSENS (74 to 81), as recorded.
- Not run at this head: the whole `tests/arch_score.py`, asked for on a cloud box.

## Red checks

none: no pull request exists for this head, and the red history was not read.

## Forward-carry

- Two partials of one function are not told apart, so a forwarder reads each callable with the arguments of the other: an over-count, stated in `ABOUT.md`. Carry: dismissed: stated as a known limit in the metric ABOUT file and no archscore group can receive it
- The value a partial returns when it bound the hub (`partial(same, hub)().x = 1`) is not followed; three such programs read 0, as they did before c15. Carry: dismissed: older than this change and no archscore group can receive it

## Approval

Pending: no approving review is given on this head.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
