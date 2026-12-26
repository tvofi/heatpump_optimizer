"""ranks.py TREE ONLY: cond.py's rows whose name contains ONLY, with every multi-start and every pair of plans the solve ranks printed on the way."""
import os, sys
J = os.path.dirname(os.path.abspath(__file__))
D = open(J + "/descents.py").read()
D = D.replace("O._multi_start_minimize, O._lbfgsb_run = start, run", """O._multi_start_minimize = start
ranked, shown = O._better_objective, O._combi_flux_exchange


def say(p):
    s, d = getattr(p, "space", None), getattr(p, "dhw", None)
    s, d = (p.power_schedule, p.dhw_power_schedule) if s is None else (s, d)
    t = getattr(p, "walk", None)
    return f"{p.objective_value:.1f}+{p.dhw_breach_cost:.1f} heat {np.sum(s) / 4:.1f} hot {np.sum(d) / 4:.1f} store {max(t[4]) if t else 0:.1f} {p.status[:14]}"


def better(left, right):
    out = ranked(left, right)
    print("  RANK", say(left), "| against |", say(right), "| takes", "right" if out is right else "left", flush=True)
    return out


def exchange(opt, h, planner, space, dhw, *a, **k):
    out = shown(opt, h, planner, space, dhw, *a, **k)
    print(f"  EXCHANGE beside heat {np.sum(space) / 4:.1f}: hot {np.sum(dhw) / 4:.1f} -> {np.sum(out) / 4:.1f}", flush=True)
    return out


O._better_objective, O._combi_flux_exchange = better, exchange""")
exec(compile(D.replace("os.path.dirname(os.path.abspath(__file__))", repr(J)), "ranks", "exec"))
