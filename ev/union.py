"""Union proof: main + the members' own production diffs, in every order, against the joined head."""
import itertools, os, shutil, subprocess, sys, tempfile, collections
R=os.environ["JOIN_TREE"]
MAIN="33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65"; HEAD=sys.argv[1]
M={"tibber":"156367a436ca8655c59cc10465909b1976879319","store":"f18e685fe34e39622ea273a71079d103f9166a6f",
   "loop":"c626824436f5d5c9c7278bab654d79bab4a16707","block":"c4e55564b1c1e83287bf94a0c545944baed72bdc"}
def git(*a,ok=(0,),inp=None,cwd=R,raw=False):
    r=subprocess.run(["git",*a],cwd=cwd,capture_output=True,input=inp)
    if r.returncode not in ok: raise SystemExit(f"git {a}: {r.stderr.decode()}")
    return r.stdout if raw else r.stdout.decode()
mb={n:git("merge-base",MAIN,s).strip() for n,s in M.items()}
print("merge bases with main:",{n:b[:12] for n,b in mb.items()})
SCOPES={"production":["custom_components","VERSION","hacs.json"],"docs":["docs","README.md","RELEASE_NOTES.md"],"harness":["dev"],
        "tests":["tests"],"rest":["tools",".github",".claude",".cursor","blueprints","CLAUDE.md","AGENTS.md"]}
for n in M:
    d=git("diff","--stat",mb[n],MAIN,"--","custom_components","docs").strip()
    print(f"main moved under {n} since its base in custom_components/docs:", d.splitlines()[-1] if d else "nothing")
files={n:set(git("diff","--no-renames","--name-only",f"{mb[n]}",s).split()) for n,s in M.items()}
joined=set(git("diff","--no-renames","--name-only",MAIN,HEAD).split())
allm=set().union(*files.values())
print("files in the joined diff and in no member:",sorted(joined-allm))
print("files of a member not in the joined diff:",sorted((n,f) for n in files for f in files[n]-joined))
shared=[f for f in sorted(allm) if sum(f in files[n] for n in M)>1]
print("files more than one member touches:"); [print("  ",f,[n for n in M if f in files[n]]) for f in shared]
# every order, by git apply on an index of main
def tree_of(order,paths):
    idx=tempfile.mktemp(dir=os.environ["JOIN_OUT"]); env=dict(os.environ,GIT_INDEX_FILE=idx)
    def g(*a,inp=None):
        r=subprocess.run(["git",*a],cwd=R,env=env,input=inp,capture_output=True)
        if r.returncode: raise SystemExit(f"order {order}: git {a[:3]}: {r.stderr.decode()[:600]}")
        return r.stdout.decode()
    g("read-tree",MAIN)
    for n in order:
        p=git("diff","--binary","--full-index","--no-renames",mb[n],M[n],"--",*paths,raw=True)
        if p: g("apply","--cached","--3way" if False else "--whitespace=nowarn","-",inp=p)
    t=g("write-tree").strip(); os.unlink(idx); return t
want={}
for name in ("production","docs","harness"):
    paths=SCOPES[name]; seen=collections.Counter()
    for order in itertools.permutations(M):
        t=tree_of(order,paths)
        d=git("diff","--name-only",t,HEAD,"--",*paths).split()
        seen[tuple(d)]+=1
    print(f"{name}: 24 orders ->",{("equal to the joined head" if not k else "differs in "+" ".join(k)):v for k,v in seen.items()})
# line attribution
def lines(a,b,f):
    o=git("diff","--no-renames","-U0",a,b,"--",f); add,rem=collections.Counter(),collections.Counter()
    for l in o.splitlines():
        if l.startswith(("+++","---","@@","diff ","index ","new file","deleted file")): continue
        if l.startswith("+"): add[l[1:]]+=1
        elif l.startswith("-"): rem[l[1:]]+=1
    return add,rem
for f in sorted(x for x in joined if x.startswith(("custom_components","docs","dev"))):
    ja,jr=lines(MAIN,HEAD,f); ma,mr=collections.Counter(),collections.Counter()
    per={}
    for n in M:
        if f in files[n]:
            a,r=lines(mb[n],M[n],f); ma+=a; mr+=r; per[n]=(sum(a.values()),sum(r.values()))
    print(f"{f}: joined +{sum(ja.values())} -{sum(jr.values())}; members {per}; added in none {list((ja-ma).elements())}; removed in none {list((jr-mr).elements())}; lost {list((ma-ja).elements())} {list((mr-jr).elements())}")
