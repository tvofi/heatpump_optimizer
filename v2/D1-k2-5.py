"""V2 for D1-k2-5. Real __init__.async_migrate_entry then EntryConfig.from_mapping
on the migrated entry (the parse async_setup_entry runs, __init__.py:322).
_one_of fields found by introspection: a field whose parse returns its default for
a string outside every plausible choice and keeps a member (probe by closure).
Metric: per (field, bad value in {['x',1], {'d':1}, 'garbage'}, stored version in
{1, 4, 7}): migrate returned True AND from_mapping raised. Also the healthy entry."""
import asyncio, sys
from dataclasses import fields
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
from harness import FakeEntry, FakeHass
import heatpump_optimizer as integ
from heatpump_optimizer import entry_config as ec
one_of = [f for f in fields(ec.EntryConfig) if f.metadata and
          getattr(f.metadata["parse"], "__qualname__", "").startswith("_one_of")]
print("one_of fields:", len(one_of), [f.name for f in one_of])
def run(field, value, version):
    e = FakeEntry(data={}, options={} if field is None else {field: value}); e.version = version; e.minor_version = 1
    h = FakeHass()
    ok = asyncio.run(integ.async_migrate_entry(h, e))
    try: ec.EntryConfig.from_mapping({**e.data, **e.options}); err = None
    except Exception as x: err = type(x).__name__
    return ok, err, (e.version, e.minor_version)
print("healthy", [run(None, None, v) for v in (1, 4, 7)])
res = {}
for f in one_of:
    for label, val in (("list", ["x", 1]), ("dict", {"d": 1}), ("text", "garbage")):
        for v in (1, 4, 7):
            ok, err, ver = run(f.name, val, v)
            res.setdefault(label, []).append((f.name, v, ok, err, ver))
for label, rows in res.items():
    bad = [r for r in rows if r[2] and r[3]]
    print(f"RESULT v2_{label}_migrated_true_then_parse_raised={len(bad)} of {len(rows)} fields_raising={len({r[0] for r in bad})} errs={sorted({r[3] for r in bad})} stamped={sorted({r[4] for r in rows})}")
