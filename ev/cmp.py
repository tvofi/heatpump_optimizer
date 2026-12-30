import sys, json
a, b = (json.load(open(p)) for p in sys.argv[1:3])
bad = [n for n in b if a[n] != b[n]]
floats = [sum(v.startswith(("0x", "-0x", "inf", "nan")) for v in a[n]["values"].values()) for n in b]
print(f"compared {len(b)} scenarios, floats each {min(floats)}..{max(floats)}, differing: {len(bad)} {bad[:5]}")
