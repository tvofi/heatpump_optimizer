"""usage: python3 -I rca_register.py <tree> -- seams of bugclasses.json _rca whose shape fields name no (a)-(d)
state with parts_missing not listing it, and rca docs no _rca entry indexes."""
import json, os, re, sys
root = sys.argv[1]; d = json.load(open(os.path.join(root, 'dev/audit/config/bugclasses.json')))['_rca']
bad = []
for k, e in d.items():
    ps = str(e.get('process_state') or '')
    if not re.match(r'^\s*\**\(?[abcd]\)', ps) and 'process_state' not in (e.get('parts_missing') or []):
        bad.append(k); print(f"UNSTATED\t{k}\tstatus={e.get('status')}\tprocess_state={ps[:40]!r}\tparts_missing={e.get('parts_missing')}")
homes = {x for e in d.values() for x in [e.get('in_tree_home')] + list(e.get('doc') or []) if isinstance(x, str)}
mds = sorted(os.path.relpath(os.path.join(r, f), root) for r, _, fs in os.walk(os.path.join(root, 'dev/audit/rca')) for f in fs if f.endswith('.md'))
un = [m for m in mds if m not in homes]
for m in un: print(f"UNINDEXED\t{m}")
print(f"RESULT rca_entries={len(d)} unstated_state_not_declared_missing={len(bad)} rca_docs={len(mds)} unindexed_docs={len(un)}")
