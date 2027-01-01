import sys, datetime as dt
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gitpkg
OLD, NEW = sys.argv[1], sys.argv[2]
gitpkg.mount_dir(OLD, "tests/hastub")
gitpkg.mount_pkg("old_hpo", OLD); gitpkg.mount_pkg("new_hpo", NEW)
import importlib
for name in ("old_hpo", "new_hpo"):
    T = importlib.import_module(name + ".tariff")
    S = importlib.import_module(name + ".store")
    tar = T.CapacityTariff(window_minutes=60, peaks_averaged=1) if "peaks_averaged" in T.CapacityTariff.__dataclass_fields__ else None
    tz = dt.timezone.utc
    for poison in (float("nan"), float("inf"), 1e300, None, "x", "48.0", [48.0]):
        tr = T.PeakTracker()
        t0 = dt.datetime(2027, 1, 2, 17, 0, tzinfo=tz)
        for i in range(6):                       # 17:00-17:25, 8 kW, one sample each five minutes
            tr.observe(t0 + dt.timedelta(minutes=5 * i), 8.0, tar)
        d = tr.as_dict(); d["window_sum"] = poison
        direct = T.PeakTracker.from_dict(dict(d))
        clean = S._sanitize({"grid": d}) if hasattr(S, "_sanitize") else None
        row = []
        for src in (d, (clean[0] if isinstance(clean, tuple) else clean or {"grid": d})["grid"]):
            b = T.PeakTracker.from_dict(dict(src))
            st = (b._window_sum, b._window_samples)
            for i in range(6, 12):
                b.observe(t0 + dt.timedelta(minutes=5 * i), 8.0, tar)
            b.observe(t0 + dt.timedelta(minutes=60), 1.0, tar)
            row.append((st, [round(p, 3) for p in b.peaks]))
        print(name, repr(poison), "direct:", row[0], " through the store:", row[1])
