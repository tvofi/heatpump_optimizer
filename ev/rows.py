"""The eight price rows pinned at the head, each put into the joined tree, against the three #5188 checks as tests/features.py states them."""
import importlib, os, shutil, sys
ROOT, TMP = sys.argv[1], sys.argv[2]
sys.path[:0] = [ROOT + "/tests/hastub"]
text = open(ROOT + "/tests/features.py").read()
a = text.index("# #5188: no subscription on the first home")
b = text.index('    f"{_g8_null}",\n)\n', a) + len('    f"{_g8_null}",\n)\n')
block = text[a:b]
src = open(ROOT + "/custom_components/heatpump_optimizer/price_model.py").read()
M = [("nothing", None, None),
     ("price_placeholders RETURN_DEL", '        return {k: v for k, v in (("status", self.status), ("homes", self.homes)) if v}', "        pass"),
     ("_tibber_subscription BOOLOP choice", "    if 1 not in held and len(held) > 1:", "    if 1 not in held or len(held) > 1:"),
     ("_tibber_subscription CMP_BOUND", "    if 1 not in held and len(held) > 1:", "    if 1 not in held and len(held) >= 1:"),
     ("_tibber_subscription GUARD_OFF several", "    if 1 not in held and len(held) > 1:", "    if False:"),
     ("_tibber_subscription BOOLOP home", '        if isinstance(home, dict) and (s := home.get("currentSubscription"))', '        if isinstance(home, dict) or (s := home.get("currentSubscription"))'),
     ("_tibber_subscription GUARD_OFF homes", "    if not homes:", "    if False:"),
     ("_tibber_subscription RETURN_DEL", "    return next(iter(held.values()), None)", "    pass"),
     ("the old rule: only the first home is read", "    return next(iter(held.values()), None)", "    return held.get(1)", "    if 1 not in held and len(held) > 1:", "    if False:"),
     ("prices_from_tibber_payload GUARD_OFF", "    if isinstance(subscription, PriceFailure):", "    if False:")]


class R:
    n = 0; bad = []
    @classmethod
    def check(cls, name, ok, detail=""):
        cls.n += 1
        if not ok: cls.bad.append(name[:70])


shutil.rmtree(TMP, ignore_errors=True); shutil.copytree(ROOT + "/custom_components/heatpump_optimizer", TMP + "/heatpump_optimizer", ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, TMP); sys.dont_write_bytecode = True
import heatpump_optimizer.price_model as pm  # noqa: E402
for name, old, new, *more in M:
    assert old is None or src.count(old) == 1, (name, src.count(old))
    open(TMP + "/heatpump_optimizer/price_model.py", "w").write(src if old is None else src.replace(old, new).replace(*(more or ("", ""))))
    importlib.invalidate_caches(); pm = importlib.reload(pm)
    R.n, R.bad = 0, []
    try:
        exec(compile(block, "features.py #5188", "exec"), {"_g8_pm": pm, "R": R})
        end = f"{R.n} checks, {len(R.bad)} FAIL {R.bad}"
    except Exception as err:  # noqa: BLE001
        end = f"raises {type(err).__name__} after {R.n} checks"
    print(f"{name:45s} {end}")
