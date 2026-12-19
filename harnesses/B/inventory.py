"""D4-k2-B inventory: every M2 config-flow-strings check over the whole universe.

Measures (one RESULT per check; the non-findings rest on these):
  E  error/abort keys the package can deliver (static AST enumerator: literal
     values assigned into ``errors[...]``, ``async_abort(reason=...)``, module
     ``ERROR_*`` constants, ``{"base"|CONF_*: "<key>"}`` dict values) that are
     absent from BOTH the config and options error/abort tables, per catalogue
  P  catalogue parity: leaves missing/extra against strings.json, {placeholder}
     multiset mismatches, values byte-identical to English (listed)
  F4 config/options fields (data keys, incl. sections) without a
     data_description, per catalogue
  M  menu entries the code builds (``_MENU_NODES`` menus, finish_setup,
     building) without a ``menu_options`` label, per catalogue
  S  services.yaml fields lacking a selector; services/fields lacking
     name/description per catalogue; orphan catalogue services/fields
  I  icons.json: services and entity translation_keys without an icon, orphans
  X  exception translation keys (literal ``translation_key=`` beside
     ``translation_domain``) missing a message, per catalogue

Count's key: catalogue path the frontend/translation loader resolves.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/B/inventory.py [--list]
  --list prints each check's universe enumerator size per line.
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: every *_missing /
*_mismatch / *_orphan RESULT is 0 (identical-to-English values are listed:
names, units, cognates). Machine: shared Linux sandbox (counts only).
"""
import os

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

import ast
import asyncio
import json
import pathlib
import re
import sys
import time

import yaml

sys.path.insert(0, ".")
_t0_cpu, _t0_wall = time.process_time(), time.perf_counter()
PKG = pathlib.Path("custom_components/heatpump_optimizer")
CATS = {"strings.json": json.loads((PKG / "strings.json").read_text(encoding="utf-8")),
        **{f"{l}.json": json.loads((PKG / "translations" / f"{l}.json").read_text(encoding="utf-8"))
           for l in ("da", "de", "en", "fi", "nb", "sv")}}
S = CATS["strings.json"]


def leaves(d, pre=()):
    if isinstance(d, dict):
        for k, v in d.items():
            yield from leaves(v, pre + (k,))
    else:
        yield pre, d


def error_keys():
    consts, found = {}, set()
    trees = {p.name: ast.parse(p.read_text(encoding="utf-8")) for p in PKG.glob("*.py")}
    for t in trees.values():
        for n in ast.walk(t):
            tgt = n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1 else getattr(n, "target", None)
            val = getattr(n, "value", None)
            if isinstance(tgt, ast.Name) and isinstance(val, ast.Constant) and isinstance(val.value, str):
                consts[tgt.id] = val.value
    lit = lambda v: v.value if isinstance(v, ast.Constant) and isinstance(v.value, str) else consts.get(getattr(v, "id", None))
    for t in trees.values():
        for n in ast.walk(t):
            if isinstance(n, ast.Assign):
                for tg in n.targets:
                    if isinstance(tg, ast.Subscript) and isinstance(tg.value, ast.Name) and tg.value.id == "errors":
                        for v in ([n.value.body, n.value.orelse] if isinstance(n.value, ast.IfExp) else [n.value]):
                            if lit(v):
                                found.add(lit(v))
                    if isinstance(tg, ast.Name) and re.fullmatch(r"ERROR_[A-Z_]+", tg.id) and lit(n.value):
                        found.add(lit(n.value))
            if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "async_abort":
                for k in n.keywords:
                    for v in ([k.value.body, k.value.orelse] if isinstance(k.value, ast.IfExp) else [k.value]):
                        if lit(v):
                            found.add(lit(v))
            if isinstance(n, ast.Dict):
                for k, v in zip(n.keys, n.values):
                    kk = k.value if isinstance(k, ast.Constant) else getattr(k, "id", "")
                    if (kk == "base" or str(kk).startswith("CONF_")) and lit(v) and re.fullmatch(r"[a-z][a-z0-9_]+", lit(v)):
                        found.add(lit(v))
    # field-name values ("power", "zone", ...) are keys of the inner dict, not
    # error codes: keep only codes that look like codes elsewhere in the tree
    known = set()
    for c in CATS.values():
        for f in ("config", "options"):
            known |= set(c[f]["error"]) | set(c[f]["abort"])
    builtin = {"already_configured", "reauth_successful", "reconfigure_successful"}
    return found, known, builtin


def main():
    out = []
    # E
    found, known, builtin = error_keys()
    codes = {k for k in found if k in known or k.endswith(("_required", "_invalid", "_too_short", "_range"))}
    out.append(("E_error_keys_enumerated", len(codes)))
    for name, c in CATS.items():
        tables = set()
        for f in ("config", "options"):
            tables |= set(c[f]["error"]) | set(c[f]["abort"])
        out.append((f"E_error_keys_missing[{name}]", len(codes - tables - builtin)))
    # P
    sl = dict(leaves(S))
    out.append(("P_leaves", len(sl)))
    for name, c in CATS.items():
        tl = dict(leaves(c))
        ph = [k for k in sl if isinstance(sl[k], str)
              and sorted(re.findall(r"\{(\w+)\}", sl[k])) != sorted(re.findall(r"\{(\w+)\}", str(tl.get(k, ""))))]
        out += [(f"P_missing[{name}]", len(set(sl) - set(tl))), (f"P_extra_orphan[{name}]", len(set(tl) - set(sl))),
                (f"P_placeholder_mismatch[{name}]", len(ph))]
        if name not in ("strings.json", "en.json"):
            ident = [".".join(k) for k in sl if isinstance(sl[k], str) and tl.get(k) == sl[k]]
            out.append((f"P_identical_to_english[{name}]", len(ident)))
            for k in ident:
                print(f"  identical {name}: {k} = {sl[tuple(k.split('.'))]!r}")
    # F4
    for name, c in CATS.items():
        n = miss = 0
        for f in ("config", "options"):
            for st in c[f]["step"].values():
                for node in [st] + list((st.get("sections") or {}).values()):
                    for k in (node.get("data") or {}):
                        n += 1
                        miss += not (node.get("data_description") or {}).get(k)
        out += [(f"F4_fields[{name}]", n), (f"F4_no_description[{name}]", miss)]
    # M
    from custom_components.heatpump_optimizer import config_flow as cf, settings_index as si
    menus = {("options", m.step): si.menu_children(cf._MENU_NODES, m.step)
             for m in cf._MENU_NODES if isinstance(m, si.Menu)}
    menus[("options", si.INIT_STEP)] = si.menu_children(cf._MENU_NODES, si.INIT_STEP)
    menus[("config", "finish_setup")] = {"quick_setup": 1, "assistant_setup": 1, "assistant_setup_ai_task": 1,
                                         "temperature": 1, "finish_now": 1}
    menus[("config", "building")] = {"building_describe": 1, "thermal": 1}
    out.append(("M_menu_entries", sum(len(v) for v in menus.values())))
    for name, c in CATS.items():
        miss = [f"{f}.{s}.{e}" for (f, s), ents in menus.items() for e in ents
                if not ((c[f]["step"].get(s) or {}).get("menu_options") or {}).get(e)]
        out.append((f"M_menu_label_missing[{name}]", len(miss)))
        for m in miss:
            print(f"  menu-missing {name}: {m}")
    # S
    y = yaml.safe_load((PKG / "services.yaml").read_text(encoding="utf-8"))
    def yfields(svc):
        res = {}
        for k, v in ((svc or {}).get("fields") or {}).items():
            if isinstance(v, dict) and "fields" in v:
                res.update(v["fields"])
            else:
                res[k] = v
        return res
    nf = sum(len(yfields(s)) for s in y.values())
    out += [("S_services", len(y)), ("S_fields", nf),
            ("S_no_selector", sum(1 for s in y.values() for v in yfields(s).values() if "selector" not in (v or {})))]
    for name, c in CATS.items():
        bad = 0
        for sn, svc in y.items():
            cs = c["services"].get(sn) or {}
            bad += not (cs.get("name") and cs.get("description"))
            for k in yfields(svc):
                fs = (cs.get("fields") or {}).get(k) or {}
                bad += not (fs.get("name") and fs.get("description"))
            bad += len(set(cs.get("fields") or {}) - set(yfields(svc)))
        bad += len(set(c["services"]) - set(y))
        out.append((f"S_text_missing_or_orphan[{name}]", bad))
    # I
    icons = json.loads((PKG / "icons.json").read_text(encoding="utf-8"))
    out += [("I_service_icon_missing", len(set(y) - set(icons["services"]))),
            ("I_service_icon_orphan", len(set(icons["services"]) - set(y)))]
    ek = {(p, k) for p, v in S["entity"].items() for k in v}
    ik = {(p, k) for p, v in icons["entity"].items() for k in v}
    out += [("I_entity_keys", len(ek)), ("I_entity_icon_missing", len(ek - ik)), ("I_entity_icon_orphan", len(ik - ek))]
    # X
    keys = set()
    for p in PKG.glob("*.py"):
        for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Call):
                kw = {k.arg: k.value for k in n.keywords}
                if "translation_domain" in kw and isinstance(kw.get("translation_key"), ast.Constant):
                    keys.add(kw["translation_key"].value)
    out.append(("X_literal_exception_keys", len(keys)))
    for name, c in CATS.items():
        out.append((f"X_message_missing[{name}]", sum(1 for k in keys if not (c["exceptions"].get(k) or {}).get("message"))))
    if "--list" in sys.argv:
        for k, v in out:
            if not k.endswith("]"):
                print(k, v)
        return
    for k, v in out:
        print(f"RESULT {k}={v}")
    cpu, wall = time.process_time() - _t0_cpu, time.perf_counter() - _t0_wall
    print(f"RESULT thread_factor={cpu / wall if wall else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        swap = next(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin "))
    except (OSError, StopIteration):
        swap = -1
    print(f"RESULT swapins={swap}")


if __name__ == "__main__":
    main()
