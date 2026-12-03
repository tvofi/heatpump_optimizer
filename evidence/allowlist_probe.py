import sys; sys.path.insert(0,"tools/pr"); import outside as o
u={"login":"Markus8510","id":200849483,"type":"User"}
for ref in sys.argv[1:]:
    a=o.read_allowlist(ref); print(ref[:12], "Markus8510 ->", bool(o.allowlisted(u,a)), "| Bankaifan ->", bool(o.allowlisted({"login":"Bankaifan","id":476059,"type":"User"},a)), "| login-right id-wrong ->", bool(o.allowlisted({"login":"Markus8510","id":1,"type":"User"},a)))
