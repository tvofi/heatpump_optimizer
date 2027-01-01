"""left.py OUT: what of the order is left, in order, one line a site (run on the machine that has work/ and a tree).

Columns: place in order.json (from 0), what is owed, script(s), site.
  run     the site against its recorded script: no verdict yet
  follow  its recorded script lets it live: the rest of its closure, cheapest first, without a verdict yet
Prints the counts."""
import collections, sys
sys.path.insert(0, "@ROOT@/bin")
import pass2 as Q

st = Q.P.State(); st.refresh()
n = collections.Counter()
with open(sys.argv[1], "w") as f:
    for p, i in enumerate(st.order):
        kb = st.byid[i]["kb"]
        s = Q.status(st, i, kb)
        if s == "killed":
            n["killed by its recorded script"] += 1
        elif s == "survived":
            n["recorded script lets it live"] += 1
            if i in st.killed:
                n["  of them killed by another script"] += 1
                continue
            rest = st.chain(i)
            if rest:
                n["  of them follow-up open"] += 1
                f.write(f"{p}\tfollow\t{' '.join(rest)}\t{i}\n")
            else:
                n["  of them every script lets it live"] += 1
        else:
            n["left"] += 1
            f.write(f"{p}\trun\t{kb}\t{i}\n")
for k, v in n.items():
    print(k, v)
