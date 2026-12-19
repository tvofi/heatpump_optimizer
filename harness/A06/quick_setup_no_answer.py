"""quick_setup.derive docstring says a "no" answer writes nothing; count questions whose "no" writes a key."""
import sys, os, re; sys.path.insert(0, os.path.dirname(__file__)); from _common import setup
a, root = setup()
from custom_components.heatpump_optimizer import quick_setup as q
claim = 1 if re.search(r'A "no"\s+answer writes nothing for its key', q.derive.__doc__ or "") else 0
writes = 0
for f in q.FIELD_QUESTIONS:
    yes = q.derive({f: True}); no = q.derive({f: False})
    keyed = {k for k in set(yes) | set(no) if yes.get(k) != no.get(k)}
    if any(k in no for k in keyed if k not in ("radiator_power_fraction",) and not k.startswith(("slab_", "lower_floor", "upper_floor"))):
        writes += 1
print(f"RESULT no_answers_writing_a_key={writes}")
print(f"RESULT docstring_claims_no_writes_nothing={claim}")
print(f"RESULT contradiction={writes * claim}")
