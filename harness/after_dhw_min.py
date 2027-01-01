"""Round 2: after_dhw.py in other shapes, and with the held value ignored when it is no heating value (ablation). usage: <tree>"""
import sys; import after_dhw as A; PA=A.PA
def run(tag):
    for name,k in {"supply already 34":dict(hot=34.),"supply 40":dict(hot=40.),"plan 1.5":dict(plan=1.5,circ=36.),"plan 3, load 10":dict(plan=3.,circ=40.,load=10.),"idle before":dict(first="idle")}.items():
        g=A.go(step=1.,**k); a=g.pop("after"); print(A.T.name,tag,name,g,"set-points from minute 14",[x[2] for x in a[1:6]])
run("as is")
if A.T.name=="head":
    O=PA._on_asked_side
    PA._on_asked_side=lambda h,r,i,n,l,hi,last: O(h,r,i,n,l,hi,last if last>=PA._heating_floor_c(i)[1] else hi)
    run("held only from a heating value"); print(A.go(step=1.))
