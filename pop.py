"""The sweep's population as the tree in use has it: table, kinds, quick rows."""
import stress

table = stress.load_budget_table()
Q = stress.QUICK
kinds = {lb: stress.solve_kinds(*b) for lb, b in stress.built_plants(stress.sweep_combinations()).items()}
quick = stress.quick_population(kinds, table)
