"Before" is the kernel at 7cff53f5ae, "after" the same with `prototype/round2.patch`. The designer's `mysolve.py` and `houses.py` ran the whole solves; `EDIT`, `BUDGET` as they describe.
`fuzz.py <tree> <first> <last> <out.json>`, then `--cmp a b`: random houses, equality to the bit. `mut.py`: the same with one bound never asked, must differ.
`blas.py <tree> <litres> <two tanks 0|1> [pin]`: BLAS threads at each batch of a whole solve; set no thread variable, or `OPENBLAS_NUM_THREADS=4` for a four-core machine.
`pace.py <tree> <r> [units] [seconds ...]`: what `work.py` asks of a shortened solve after one kill.
