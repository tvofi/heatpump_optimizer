import sys
sys.path[:0]=['tests','tests/hastub','custom_components',__file__.rpartition('/')[0] or '.']
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): from stuck import V,R,bv,NOW,good
for n in (1,2,3):
    o=bv.judge(bv.House(NOW,8.,1,n,good),[R(*(V(f"l{i}","switch") for i in range(3))),R(V("z","position"),over=-2.)])
    print("three loops, one position valve, one thermostat radiator counted",n,"time(s):",o[0])
