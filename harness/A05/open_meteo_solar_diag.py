#!/usr/bin/env python3
"""A05 D5 harness: open_meteo.SolarDiagnostics's docstring says it is ``OpenMeteoClient.diagnostics``
and that tests/open_meteo.py "executes this module with const.py alone, so it can import no other
package module". Execute both claims.

Run from the tree root: PYTHONPATH=tests/hastub python3 <this> --root .
Key 1 (named_class_exists): whether open_meteo, imported, has an attribute named as the docstring
names the class (the token before ``.diagnostics``) with a ``diagnostics`` method.
Key 2 (loads_with_const_alone): open_meteo.py executed in a throwaway package holding only
const.py beside it, as the docstring states; 1 if the module loads.
Null control: the docstring's other statement, "Defined here, not in payload.py", holds
(payload.py defines no SolarDiagnostics class).
"""
import argparse, importlib.util, os, re, sys, types
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root); sys.path.insert(0, os.path.join(root, "tests/hastub")); sys.path.insert(0, root)
pkg_dir = os.path.join(root, "custom_components/heatpump_optimizer")
src = open(os.path.join(pkg_dir, "open_meteo.py"), encoding="utf-8").read()
doc = src.split("class SolarDiagnostics")[1].split('"""')[1]
named = re.search(r"``(\w+)\.diagnostics``", doc).group(1)
from custom_components.heatpump_optimizer import open_meteo
exists = int(hasattr(getattr(open_meteo, named, None), "diagnostics"))
pkg = types.ModuleType("constonly"); pkg.__path__ = []; sys.modules["constonly"] = pkg
def load(name):
    spec = importlib.util.spec_from_file_location(f"constonly.{name}", os.path.join(pkg_dir, f"{name}.py"))
    mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod); return mod
load("const")
try:
    load("open_meteo"); loads = 1; why = ""
except ImportError as err:
    loads = 0; why = str(err)
payload_src = open(os.path.join(pkg_dir, "payload.py"), encoding="utf-8").read()
print(f"RESULT named_class={named}")
print(f"RESULT named_class_exists={exists}")
print(f"RESULT loads_with_const_alone={loads}")
print(f"RESULT unresolved={2 - exists - loads}")
print(f"RESULT null_not_in_payload={int('class SolarDiagnostics' not in payload_src)}")
print("import error:", why)
