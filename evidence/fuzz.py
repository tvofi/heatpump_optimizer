import random, re, sys
sys.path[:0] = [sys.argv[1] + "/tests/hastub", sys.argv[1] + "/tests"]
import replay
BASE = re.compile(r"\n  replay:\n(?:    .*\n|[ \t]*\n)*?    timeout-minutes: (\d+)\n")
toks = ["\n","  replay:\n","    timeout-minutes: 5\n","    ","  ","\t"," ","x","\r","    timeout-minutes: 12\n","\v","\f"," ","\x85","    timeout-minutes: 7"]
random.seed(1); n=d=0; ex=[]
for _ in range(200000):
    s="".join(random.choice(toks) for _ in range(random.randint(1,9)))
    m=BASE.search(s); b=int(m.group(1)) if m else None
    h=replay.replay_timeout_minutes(s); n+=1
    if b!=h:
        d+=1
        if len(ex)<5: ex.append((repr(s),b,h))
print("fuzz",n,"disagree",d); [print(e) for e in ex]
