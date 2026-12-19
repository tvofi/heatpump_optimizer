import sys, re
s = open(sys.argv[1]).read(); h = open("dev/programme/HANDOVER.md").read()
refs = re.findall(r"HANDOVER\s+trap\s+(\d+)", s)
print(sum(1 for n in refs if not re.search(rf"(?m)^\s*{n}[.)]\s|trap {n}\b|Trap {n}\b", h)))
