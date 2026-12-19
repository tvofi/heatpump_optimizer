import importlib, json, os, sys
def setup():
    root = os.path.abspath(sys.argv[sys.argv.index("--root") + 1]) if "--root" in sys.argv else os.getcwd()
    for p in (os.path.join(root, "tests", "hastub"), root):
        sys.path.insert(0, p)
    os.chdir(root)
    en = json.load(open("custom_components/heatpump_optimizer/translations/en.json", encoding="utf-8"))
    m = lambda n: importlib.import_module(f"custom_components.heatpump_optimizer.{n}")
    return root, en, m
