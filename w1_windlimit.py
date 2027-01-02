"""The wind from which a night is refused before its step, for houses a calm night would pass: the head's pricing of the told weather."""
import sys, numpy as np
src = open("n1_sample.py").read().split("for arm in (")[0]
sys.argv = ["n1_sample.py", sys.argv[1] if len(sys.argv) > 1 else "40"]
exec(src)
S = N.H["sysid"]
def refused(p, wind, rain=0.0):
    ident = S.SystemIdentification(S.SysIdConfig())
    if not ident.arm(N.T0, plant=p): return "not armed"
    house = S.HousePlant.of_params(p, (wind, rain)); ident._baseline_temp = 21.0
    cop = float(N.H["thermal_model"].ThermalModel(p).compute_cop(0.0))
    kw = ident._size_step_power(p.max_electrical_power, cop, 21.0, 0.0, house)
    if kw is None: return "no step"
    hw = S._declared_night_halfwidth(ident.config, ident._slab_prior, ident._slab_pair, ident._plant, (21.0, 0.0, 0.25), 4, house.delivered_heat(cop, kw), (wind, rain))
    return "" if hw <= S.UA_ADOPTION_HALFWIDTH_BAR else f"+-{np.expm1(hw)*100:.0f} %"
winds = [0, 1, 2, 2.5, 3, 3.5, 4, 5, 6, 8]; first = []
for c in pick:
    p = params(N.H, *c); calm = refused(p, 0.0)
    if calm: print("/".join(map(str, c[:5])), "calm night already:", calm, flush=True); first.append(None); continue
    out = next((w for w in winds if refused(p, float(w))), None); first.append(out)
    print("/".join(map(str, c[:5])), "passes calm; first wind refused", out, "m/s", refused(p, float(out)) if out is not None else "", flush=True)
ok = [f for f in first if f is not None]; print("houses", len(first), "pass a calm night", len(ok), "first refused wind: median", float(np.median(ok)) if ok else None, sorted(ok))
