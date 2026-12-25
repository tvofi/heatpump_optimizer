exec(open("A4/exp/e1/mktable.py").read())
open("A4/exp/e1/results.tsv","w").write("".join("\t".join(r)+"\n" for r in rows))
