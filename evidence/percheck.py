import sys, json, importlib, types
sys.path[:0] = ['tests/hastub', 'tests', '.']
import guard_pins as gp
mod = gp.sysid_mod
orig_src = open(mod.__file__).read()
base = gp._sidM_pins()
assert all(base.values()), base
for spec in sys.argv[1:]:
    for m in json.load(open(spec)):
        src = orig_src.replace(m['old'], m['new'], 1)
        assert src != orig_src
        code = compile(src, mod.__file__, 'exec')
        saved = dict(mod.__dict__)
        try:
            exec(code, mod.__dict__)
            res = gp._sidM_pins()
        finally:
            mod.__dict__.clear(); mod.__dict__.update(saved)
        failed = [k.split()[0] for k, v in res.items() if not v]
        print(m['name'][:60], '->', failed)
