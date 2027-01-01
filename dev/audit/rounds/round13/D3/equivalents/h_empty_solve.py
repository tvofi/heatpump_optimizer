exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"h_tariff_solve.py")).read().split("run(\"default")[0])
for h in (0,1):
    run(f"horizon {h}h",datetime(2026,1,15,0,45),horizon=h,peak_threshold_kw=1.0)
