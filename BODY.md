archscore: `hub_solve_writes` ends within a minute on batch D2's tree, and a value written twice hides no literal copy.

This is 40ec1fc4 (`handoff/r12-archscore-c15-memo`, merge verdict given), commit b3333e06 (the hub writes), a merge of main fa4cebec, whose two closure ledgers the merge driver joined as sets, and commit 7d02d97e (the literal copies). It lands before batch D2 or with it. Batch F takes 40ec1fc4 and does not need this one.

## Hub writes on batch D2

**Cause.** `hass.async_add_executor_job(_run_in_process, fn, args)` was read as handing `_run_in_process` every value of the call, itself among them. Its `fn` then held two callables, so each job was read together with every other, and the walk below them was repeated each time one grew.

**A value moves on D2's tree (f040aad2): 4 to 0.** Four false counts go; the tree did not change. They were `charge_offset_space_k` and `charge_offset_dhw_k`, each through `_current_state` and `_thermal_params`, at `thermal_model.py:1207` in `ThermalParameters.from_config`. That line writes `params = cls(**values)`, a new object. The hubs reached its `config` argument from other jobs. The orchestrator accepted 0 on two conditions the reviewer checks: that line writes no hub on any of D2's call paths, and a hub write inside a job given to `_run_in_process` or to `async_add_executor_job` still reads 1.

**What it gives up.** Outside code that calls `f(f)` of its own accord is not followed; `ABOUT.md` says so. A callable given behind itself, `run(f, f)`, is.

**Also here.** A dataclass whose own `__setattr__`, property setter or descriptor default calls what it is given reads 1 again, as at f407f540; at 40ec1fc4 it read 0.

## Literal copies

This closes D7-s1-06. Its first repair, in c3b76bfd536, was taken out of batch F because red-team cases 58, 58b and 58c, which came with #4862, were paid under it.

**Cause.** `literal_clone_copies` joined `v or v`, `v and v` and `v if c else v` only after it had judged a literal's size and read the constants in it. So `(m or m).X` was not read as the constant `m.X`, and a copy was lost. The longer spelling also lifted small calls over the six-node minimum (`len((X or X))` counts, `len(X)` does not), and copies were added. Under main's counter the second error hid the first: the three cases read WORSENS on the pin (172 copies to 175, in `literal_clones` run on the root). Under batch F's the loss showed: 172 to 171.

**Repair.** The arms are joined first. The pin reads 172 before and after each spelling, so the honest verdict of the three cases is NULL, and `expected.json` records it. The recording was confirmed by the orchestrator. The gate calls a NULL admissible, as it does for every case that raises nothing; it pays 0.0000.

**Proof that the record is not made to fit.** New case `rt_73_literal_receiver_self` respells only the receiver, `(topology or topology).FLAG_DOMAINS`, at two places. Main's counter reads 172 to 171, which is paid. This one reads 172 to 172, NULL.

**Kept from c3b76bfd536.** A declaration written twice counts as two copies whatever holds the calls inside it. Main's counter reads 6 through a keyword, and 4 inside an operator or a conditional. The count of today's tree is 88 with either counter.

## Head

7d02d97e931f057a7ad031c0afaaba842b19333f

## Mutation proof

`hub_forwarders` in `tests/arch_score.py`, 41 checks, all pass. Eight hand-made mutants of `common.py`, each run against it, each fails a row: the callable is handed to itself; every argument of `partial` is taken for its callable; the partial mark is dropped in a call by outside code; and the dataclass rule ignores `__setattr__`, a property setter, a descriptor default, a metaclass, or a decorator. The second and third survived at 40ec1fc4. One further survivor there was a redundant condition, now removed.

`literal_same_arms`, three new checks. Two of them fail on main's `literal_clones.py`, the third is a null control. Three mutants, each fails a check: the arms are joined only after the constants are read; the size is judged on the longer spelling; only a direct child belongs to its copy.

## Null control

All 25 values on main fa4cebec are the same with main's own tool and with this head's. On main 659aa761 they are the same for f407f540 and for this `common.py`. A write planted in `solve_pipeline.py` on batch F's tree still moves the value from 0 to 1. Four rows hold that a hub write inside a job, given to the executor or to a forwarder it runs, reads 1.

## Figures

`hub_solve_writes` alone, processor time and peak memory, on one Mac under load, at `common.py` sha256 f112b46bbdccc04e, which the merge of main leaves as it is:

| tree | f407f540 | 40ec1fc4 | here |
|---|---|---|---|
| batch D2 f040aad2 | 4, 38 s, 430 MB | 4, 316 s, 702 MB | 0, 33 s, 296 MB |
| batch F c19f3a29 | 0, 133 s, 436 MB | 0, 13.5 s, 252 MB | 0, 15 s, 245 MB |

- ddc3ea51dd7 (batch F before its part P3): 0, 15 s, 229 MB.
- Whole vector on main 659aa761: 80 s of processor time and 849 MB, against 60 s and 729 MB at 40ec1fc4 and 89 s and 783 MB at f407f540, one run each.
- Whole vector on main fa4cebec: 88.8 s and 757 MB with main's own tool, 86.5 s and 688 MB with this head's, one run each. This change does not shorten the arch-instrument job on main; the cost it removes is on trees that hold batch F or batch D2.
- Red-team cases on the pin: `rt_11_params_kwargs_bag` NULL and `rt_72_hub_partial_forwarder` WORSENS (74 to 81), as recorded. At this head the thirteen literal cases read as recorded once 58, 58b and 58c are NULL.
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
