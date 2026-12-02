# Reviewer-built: reproduces tests/entities.py's two new checks verbatim (head 65aade9c) on a given tree.
import sys, pathlib, importlib
root = pathlib.Path(sys.argv[1]); sys.path[:0] = [str(root / "tests"), str(root / "tests/hastub")]
_mut = importlib.import_module("mutation_table")
_MUT_BODY = pathlib.Path(_mut.__file__).read_text()
_HM_HEAD = _mut._rev(_mut.ROOT, "HEAD")
_HM_GOT = (_mut.head_moved(_HM_HEAD), _mut.head_moved("0" * 40))
_HM_PIN = _MUT_BODY.split("    if args.pin_killed:\n        entries, report, pin_rc", 1)[-1]
a = (_HM_GOT == (None, _HM_HEAD) and "pin_head = _rev(ROOT" in _MUT_BODY
     and 0 <= _HM_PIN.find("head_moved(pin_head)") < _HM_PIN.find("write_budgets(fixed)"))
_SC_PIN = _MUT_BODY.split("    if args.pin_killed:\n        pin_head", 1)[-1]
_SC_CUT = _SC_PIN.find("drivers_for(site[")
_SC_SEL = _SC_PIN.find("closure.select(closure.changed_files(args.base)")
_SC_GOT = _mut.drivers_for("x.py", {"a": ["x.py"], "b": ["x.py"]}, ["a"])
b = ('if args.scope == "changed":' in _SC_PIN and 0 <= _SC_SEL < _SC_CUT
     and "allow = [s for s in allow if s in gate]" in _SC_PIN and _SC_GOT == ["a"])
print("head_moved check", "ok" if a else "FAIL"); print("scoped check", "ok" if b else "FAIL")
sys.exit(0 if a and b else 1)
