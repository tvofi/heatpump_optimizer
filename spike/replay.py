"""The real jobs of the round on a scratch origin: each job's four kinds of branch become one record, every record is closed, and
nothing may be lost. replay.py <clone of the repository> [how many]: the clone's objects are borrowed, never written."""
import collections, os, re, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobs, trial
SRC = sys.argv[1]
LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 300


def src(*a):
    return subprocess.run(["git", "-C", SRC, *a], capture_output=True, text=True).stdout


refs = {r[len("refs/remotes/origin/"):]: s for s, r in (x.split() for x in src("for-each-ref", "--format=%(objectname) %(refname)", "refs/remotes/origin").splitlines())}
key = lambda x: re.sub(r"^(t-|r\d+-)+", "", x)
fam = collections.defaultdict(dict)
for r, s in refs.items():
    for kind, rx in (("claim", r"claim/q12/(?:\d+-)?(.+)$"), ("life", r"handoff-wip/(.+)-comms$"), ("inbox", r"inbox/(.+)$"), ("result", r"probe/pre-(.+)$")):
        m = re.match(rx, r)
        if m:
            fam[key(m[1])][kind] = (r, s)
picked = [(k, v) for k, v in sorted(fam.items()) if "claim" in v and len(v) >= 3][:LIMIT]
d = trial.world(1)
common = src("rev-parse", "--git-common-dir").strip()
common = common if common.startswith("/") else f"{SRC}/{common}"
for g in ("origin.git", "c0/.git"):
    with open(f"{d}/{g}/objects/info/alternates", "w") as f:
        f.write(f"{common}/objects\n")
n_old = sum(len(v) for _, v in picked)
before = d + "/before.git"
trial.sh("git", "init", "-q", "--bare", before)
with open(before + "/objects/info/alternates", "w") as f:
    f.write(f"{common}/objects\n")
subprocess.run(["git", "-C", before, "update-ref", "--stdin"], input="".join(f"create refs/heads/{r} {s}\n" for _, v in picked for r, s in v.values()), text=True, check=True)
t0 = time.time(); took = []; origs = {}; refusals = []; kinds = collections.Counter()
for k, v in picked:
    jid = re.sub(r"[^a-z0-9.-]", "-", k.lower())
    c = v["claim"][1]
    brief = next((x.split(" ", 2)[2].split("\t") for x in jobs.git("ls-tree", c).splitlines() if re.sub(r"^\d+-", "", x.split("\t")[1])==k + ".md"), None)
    res = v.get("result")
    first = jobs.first_line(jobs.files(res[1])) if res else ""
    m = jobs.RESULT.fullmatch(first)
    head = m[2] if m and m[1] and "review" in m[1] else ""
    kinds[m[1] or "Stopped" if m else "no result line"] += 1
    p = f"{d}/b"
    with open(p, "w") as f:
        f.write(f"Kind: fix\nModel: opus\nSubject: {jid}\n" + (f"Head: {head}\n" if head else "") + "\n" + (jobs.read(brief[0]) if brief else k))
    jobs.add(jid, p)
    if head and m[1].startswith("Design"):        # the design as it stood when its review came back
        stand = head if jobs.git("cat-file", "-e", head, ok=True)[0]==0 else None
        if not stand or not jobs.push((f"refs/heads/design/{jid}", None, stand)):
            print("no design commit for", jid); continue
    elif head:                                    # and the fix verdict as confirm had signed it
        jobs.push((f"refs/heads/verdict/{jid}", None, jobs.commit(jobs.tree({"VERDICT.md": jobs.files(res[1])["RESULT.md"]}), "signed")))
    tr = jobs.git("rev-parse", res[1] + "^{tree}") if res else jobs.tree({})
    rec = jobs.commit(tr, f"record {jid}", *[s for _, s in v.values()])
    jobs.push((f"refs/heads/job/{jid}", None, rec))
    t = time.time()
    try:
        jobs.close(jid, rec, "trial")
    except jobs.Refused as e:                     # a real result the seat's own check would have refused
        refusals.append(f"{jid}: {first[:60]!r}: {str(e)[:80]}"); print("refused:", refusals[-1], file=sys.stderr)
        jobs.close(jid, rec, "void: " + str(e)[:60])
    took.append(time.time() - t)
    if len(took) % 25==0:
        print(f"... {len(took)} closed, {time.time() - t0:.0f} s", file=sys.stderr)
    origs[jid] = [s for _, s in v.values()], res
took.sort(); print(f"results a close refused, then called void: {len(refusals)}", *refusals, sep="\n   ")
done = jobs.refs(jobs.DONE + "*")
inside = set(jobs.git("rev-list", "--stdin", text="\n".join(done.values())).split())
lost = [s for ss, _ in origs.values() for s in ss if s not in inside]
bad = 0
for jid, (_, res) in origs.items():
    tip = jobs.show(jid)
    if res:
        a, b = jobs.files(tip), jobs.files(res[1])
        bad += a!=b
left = [r for r in jobs.refs("refs/heads/*") if not re.match(r"refs/heads/(verdict|design|design-verdict)/", r)]
print(f"{len(picked)} real jobs, {n_old} branches -> {len(left)} branch and {len(done)} archived records; their results: {dict(kinds)}; design verdicts written by the close: {len(jobs.refs("refs/heads/design-verdict/*"))}")
print(f"commits lost {len(lost)}, results that differ {bad}, a close takes {took[len(took) // 2]:.2f} s in the middle, {took[-1]:.2f} s at most (add, record and close: {time.time() - t0:.0f} s)")


def fresh(url, *spec):
    w = tempfile.mkdtemp(dir=d)
    trial.sh("git", "init", "-q", w); t = time.time()
    trial.sh("git", "-C", w, "fetch", "-q", "file://" + url, *spec); t = time.time() - t
    o = trial.sh("git", "-C", w, "count-objects", "-v")
    kb = sum(int(x.split(": ")[1]) for x in o.splitlines() if x.split(": ")[0] in ("size", "size-pack"))
    return f"{kb / 1024:.1f} MB in {t:.1f} s"


print("a new clone's default fetch of the branches, before:", fresh(before, "+refs/heads/*:refs/remotes/origin/*"))
print("the same, after:", fresh(d + "/origin.git", "+refs/heads/*:refs/remotes/origin/*"), "| the archive, only when asked for:", fresh(d + "/origin.git", "refs/jobs/done/*:refs/x/*"))
