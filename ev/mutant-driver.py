import subprocess,sys,pathlib
p=pathlib.Path("tools/ci/gate.py"); orig=p.read_text()
M=[("M1 fast for every run","(fast if r is me else","(fast if True else"),
("M2 owes only listed shards","shards.owed_fast(r[\"jobs\"])","[k for k in r[\"jobs\"] if k.startswith(\"tests / fast (\")]"),
("M3 other run owes no fast job","[x.split(\" / \", 1)[1] for x in shards.owed_fast(r[\"jobs\"])]","[]"),
("M4 verdict loop reads me","        for n in owes(src, unit):","        for n in owes(me, unit):"),
("M5 source pick reads me","js = [r[\"jobs\"].get(f\"{unit} / {n}\") for n in owes(r, unit)]","js = [r[\"jobs\"].get(f\"{unit} / {n}\") for n in owes(me, unit)]"),
("M6 fresh reads me","        names = owes(r, unit)\n","        names = owes(me, unit)\n"),
]
for name,a,b in M:
    assert orig.count(a)==1,(name,orig.count(a))
    p.write_text(orig.replace(a,b))
    r=subprocess.run([sys.executable,"-I","tools/ci/gate.py","--self-test"],capture_output=True,text=True)
    fails=[l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    last=(r.stdout.strip().splitlines() or ["?"])[-1]
    print(f"RESULT {name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} | {last}")
    for f in fails[:3]: print("   ",f[:200])
p.write_text(orig)
