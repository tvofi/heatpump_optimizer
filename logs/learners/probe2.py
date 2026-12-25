exec(open('<box>/w3/ledger_takeout.py').read().replace('for n, (name, edits)', 'for n, (name, edits) in []:#'))
TRACE.append(1)
for i in range(500):
    case(base, i, "zero", "normal")
    if not TRACE: print("first raising case", i); break
