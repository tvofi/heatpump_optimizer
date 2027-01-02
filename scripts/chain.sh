export PYTHONPATH=tests/hastub:tests:rv; L=$HOME/log; i=$2; c="$1"
s() { (cd $HOME/w/$1; timeout 60 python3 rv/q9.py $2 $3 "$c" $4 2>$3.err >/dev/null); }
s v12 - $L/c$i-0.json first
for t in base proto; do p=$L/c$i-0.json; for k in 1:$t 2:v12 3:$t; do n=$L/c$i-$t-${k%%:*}.json; s ${k#*:} $p $n next; p=$n; done; done
python3 - "$c" $i <<'P'
import json,sys,os
L=os.environ["HOME"]+"/log/"; c,i=sys.argv[1:]
def g(t,k):
    try: return json.load(open(f"{L}c{i}-{t}-{k}.json"))["res"]
    except Exception as e: return repr(e)[:80]
for k,n in ((1,"updated"),(2,"back on v12.0.0"),(3,"forward again")):
    a,b=g("base",k),g("proto",k); print("RESULT",c,"|",n,"|","same" if a==b else f"base {a} || proto {b}")
P
