import json,sys
for l in open(sys.argv[1]):
    d=json.loads(l); r=d["r"]
    if isinstance(r,str): print(d["tree"],r[:300]); continue
    print(f"{d['tree']:5s}{r['arm']:5s}{str(r['store_max']):5s}{r['kind']:9s}{r['zones']} {r['climate'][7:]:5s}{r['prices']:15s} cost {r['cost_adj']:7.2f} raw {r['cost']:7.2f} kwh {r['kwh']:6.1f} cold {r['cold_Kh']:6.2f} tap {r['tap_Kh']:5.2f} st {r['starts']:3d} loop {r['loop_min']:4d} hot {r['loop_hot_min']:4d} asked {r['loop_hot_asked']:4d} wL {r['w_max_loop']} w {r['w_max']} low {r['low_max']} plan {r['plan_peak']} solve {r['solve_s']}")
