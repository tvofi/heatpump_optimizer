import json, sys, re
U = json.load(open('c3work/units.json'))
f = sys.argv[1]; lo = int(sys.argv[2]) if len(sys.argv)>2 else 0; hi = int(sys.argv[3]) if len(sys.argv)>3 else 10**9
for u in U:
    if not u['file'].endswith('/'+f): continue
    if not (lo <= u['line'] <= hi): continue
    t = re.sub(r'\n\s*#:? ?', ' ', u['text']) if u['kind']=='comment' else u['text']
    t = ' '.join(t.split())
    print(f"[{u['id'].split('#')[1]} L{u['line']}] {t}")
