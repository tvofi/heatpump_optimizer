"""cProfile of one solve of each red scenario, in the tree at the working directory."""
import cProfile, io, os, pstats, sys
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import stress as S
combos = {c["label"]: {k: v for k, v in c.items() if k != "label"} for c in S.sweep_combinations()}
for label in ["shoulder/1z/space", "flat/1z/dhw", "light_new/winter"]:
    S.build_case(**combos[label])
    p = cProfile.Profile()
    p.enable(); run = S.build_case(**combos[label]); p.disable()
    for key, n in (("cumulative", 12), ("tottime", 12)):
        out = io.StringIO()
        st = pstats.Stats(p, stream=out).strip_dirs().sort_stats(key)
        st.print_stats(n)
        print(f"##### {label} [{key}] evals={run['solver_evals']} steps={run['solver_simulate_steps']}")
        print(out.getvalue())
