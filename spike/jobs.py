#!/usr/bin/env python3
"""One record for each job (spike for R13-ONE-RECORD; it never merges).

Two places on origin, one writer each:
    jobs       the queue: <id>.md for each open job (header lines, a blank line, the brief) and <id>.say, the
               lead's numbered messages. Only the lead writes it.
    job/<id>   the job's record. Only the seat that holds the job writes it: its first commit is the claim, each
               later one a sign of life, RESULT.md the result.
Closing a job is one push, all of it or nothing: its files leave the queue, its record moves from job/<id> to
refs/jobs/done/<id>, which no clone fetches unasked, and a design review's verdict lands on design-verdict/<group>.

lead:  add <id> <file> | tell <id> <text> | close <id> <tip|-> <how> [<pr>] | board | show <id>
brief: Kind, Model, Subject (group or pull request), Head (the commit a review judges), Rank (1 goes first), Silent (minutes), Not (seats that may not take it)
seat:  take <model> | say <id> <text> [<folder> [<commit>]] | done <id> <folder>
Exit codes: 0 done or nothing owed, 1 refused or something owed, 2 unread: an unread origin is never an empty board.
"""
import hashlib
import os
import random
import re
import subprocess
import sys
import time

Q, JOB, DONE = "refs/heads/jobs", "refs/heads/job/", "refs/jobs/done/"
ID = re.compile(r"[a-z0-9][a-z0-9.-]*")
RESULT = re.compile(r"(Fix review: merge|Design review: approve|Done:) ([0-9a-f]{40})|(Fix review: blocked) ([0-9a-f]{40}) [a-z-]+: .+|"
                    r"(Design review: revise) ([0-9a-f]{40}) [a-z-]+|Stopped: .+")       # the reviews letter for letter as bus.sh has them

KINDS = "fix tool design finder triage fix-review design-review".split()
MODELS = "opus fable sonnet haiku agy".split()


class Unread(Exception):
    """Origin did not answer: the answer is unknown."""


class Refused(Exception):
    """The caller asked for something the record does not allow."""


def git(*a, text=None, env=None, ok=False):
    r = subprocess.run(["git", *a], input=text, capture_output=True, text=True, env={**os.environ, **(env or {})})
    if ok:
        return r.returncode, (r.stderr if r.returncode else r.stdout).strip()
    if r.returncode:
        raise Unread(f"git {a[0]}: {r.stderr.strip()[-200:]}")
    return r.stdout.strip()


def refs(*patterns):
    return {r: s for s, r in (x.split("\t") for x in git("ls-remote", "origin", *patterns).splitlines())}


def have(*shas):
    """The commits' objects, asked of origin only when they are not here."""
    want = [s for s in shas if s and git("cat-file", "-e", s, ok=True)[0]]
    if want:
        git("fetch", "-q", "--no-write-fetch-head", "origin", *want)


def files(commit):
    have(commit)
    return dict(reversed(x.split(" ", 2)[2].split("\t")) for x in git("ls-tree", "-r", commit).splitlines()) if commit else {}


def tree(names):
    """A tree of {path: blob}, folders too, in an index of its own."""
    idx = os.path.join(git("rev-parse", "--absolute-git-dir"), f"jobs-index-{os.getpid()}")
    try:
        git("update-index", "--add", "--index-info", text="".join(f"100644 {b}\t{n}\n" for n, b in names.items()), env={"GIT_INDEX_FILE": idx})
        return git("write-tree", env={"GIT_INDEX_FILE": idx})
    finally:
        if os.path.exists(idx):
            os.unlink(idx)


def blob(text):
    return git("hash-object", "-w", "--stdin", text=text)


def read(b):
    return git("cat-file", "blob", b)


def commit(t, msg, *parents):
    return git("commit-tree", t, *[x for p in parents if p for x in ("-p", p)], "-m", msg)


def push(*moves):
    """All the (ref, old, new) moves or none. False when a ref is no longer at its old commit. A failed answer is read back: the
    moves may have been made, or origin takes no push at all, which is not the same as having lost."""
    a = [f"--force-with-lease={r}:{old or ''}" for r, old, _ in moves] + ["origin"]
    for n in range(4):
        code, why = git("push", "-q", "--atomic", *a, *[f"{new or ''}:{r}" for r, _, new in moves], ok=True)
        at = refs(*[r for r, _, _ in moves]) if code else {}
        if code==0 or all(at.get(r)==new for r, _, new in moves):
            return True
        if any(at.get(r)!=old for r, old, _ in moves):
            return False
        time.sleep(random.random() * (n + 1))
    raise Unread(f"origin takes no push: {why[-200:]}")


def lead(edit, *also):
    """One lead write: edit(the queue's files, the refs asked for) gives (files, message, more moves); tried again when the queue moved."""
    for n in range(40):
        time.sleep(random.random() * min(n, 10) / 5)       # two writers in step would keep meeting
        at = refs(Q, *also)
        names, msg, more = edit(files(at.get(Q)), at)
        if push((Q, at.get(Q), commit(tree(names), msg, at.get(Q))), *more):
            return n
    raise Unread("the queue moved 40 times")


def header(text, key, default=""):
    m = re.search(rf"^{key}: (.+)$", text.split("\n\n")[0], re.M)
    return m[1].strip() if m else default


def flaws(text):
    """The header lines of a brief that are wrong: one of them must not stop everybody who reads the queue."""
    review = header(text, "Kind").endswith("review")
    return " ".join([k for k in ("Rank", "Silent") if not re.fullmatch(r"\d*", header(text, k))] + ["Kind"] * (header(text, "Kind") not in KINDS)
                    + ["Model"] * (header(text, "Model") not in MODELS) + ["Head"] * (review and not re.fullmatch("[0-9a-f]{40}", header(text, "Head"))))


def add(jid, path):
    brief = open(path, encoding="utf-8").read()
    if flaws(brief):
        raise Refused(f"{jid}: wrong in its header: {flaws(brief)}")
    if not ID.fullmatch(jid):
        raise Refused(f"{jid}: small letters, digits, . and -")

    def edit(names, at):
        if jid + ".md" in names or JOB + jid in at or DONE + jid in at:
            raise Refused(f"{jid} has been used: one job, one record")
        if header(brief, "Kind")=="design-review" and at.get(design)!=header(brief, "Head"):
            raise Refused(f"{design} is not at the Head of {jid}")
        return {**names, jid + ".md": blob(brief)}, f"add {jid}", []
    design = "refs/heads/design/" + header(brief, "Subject")
    lead(edit, JOB + jid, DONE + jid, design)


def tell(jid, text):
    def edit(names, at):
        if jid + ".md" not in names:
            raise Refused(f"{jid} is not in the queue")
        said = read(names[jid + ".say"]).splitlines() if jid + ".say" in names else []
        return {**names, jid + ".say": blob("\n".join(said + [f"{len(said) + 1} {text}"]) + "\n")}, f"tell {jid} {len(said) + 1}", []
    lead(edit)


def first_line(names, name="RESULT.md"):
    return read(names[name]).split("\n")[0] if name in names else ""


def parse(first):
    """(kind, commit) of a result's first line, None outside the grammar."""
    m = RESULT.fullmatch(first)
    return m and (m[1] or m[3] or m[5] or "Stopped:", m[2] or m[4] or m[6] or "")


def marked(tip):
    """Whether `done` made this record's result. A later sign of life carries the mark on while RESULT.md stays as it was."""
    have(tip)
    return bool(re.search(r"^Read: \d+\nResult: done$", git("log", "-1", "--format=%B", tip), re.M))


def result(tip):
    """The first line of a finished record, "" while its seat holds it."""
    return first_line(files(tip)) if marked(tip) else ""


def verdict(first, brief, at):
    """What a result's first line must name: the head that was asked about, and for a design its tip now."""
    m = parse(first)
    if not m:
        raise Refused(f"the result's first line is outside the grammar: {first!r}")
    if "review" in m[0]:
        if m[1]!=header(brief, "Head"):
            raise Refused(f"the result names {m[1][:12]}, the job asked about {header(brief, 'Head')[:12]}")
        if m[0].startswith("Design") and at.get("refs/heads/design/" + header(brief, "Subject"))!=m[1]:
            raise Refused("the design moved under the review")


def close(jid, tip, how, pr=None):
    """The one way out of the queue. `tip` is the record as the lead read it, - when nobody took the job. A verdict is delivered
    by it or already is, or the lead calls it void and says why: none can leave the queue unseen. `pr` is the pull request of a
    review that was asked before there was one, when its Subject is a topic."""
    def edit(names, at):
        now = at.get(JOB + jid)
        if (now or "-")!=tip:
            raise Refused(f"{jid} moved to {now}: read it again")
        if jid + ".md" not in names:
            if not now:
                raise Refused(f"{jid} is not in the queue")
            return names, f"close {jid} {now} stray: {how}", [(JOB + jid, now, None), (f"{DONE}{jid}-stray-{now[:8]}", None, now)]
        rec, moves, first, brief = files(now), [], "", read(names[jid + ".md"])
        if now:
            first = result(now)
            moves = [(JOB + jid, now, None), (DONE + jid, None, now)]
            subject = pr or header(brief, "Subject")
            if how.startswith("void: "):
                pass
            elif first.startswith("Design review: "):
                verdict(first, brief, at)
                dv = "refs/heads/design-verdict/" + subject
                have(at.get(dv))
                moves.append((dv, at.get(dv), commit(tree({"verdict.md": rec["RESULT.md"]}), f"design verdict: {first}", at.get(dv))))
            elif first.startswith("Fix review: "):
                if files(at.get("refs/heads/verdict/" + subject)).get("VERDICT.md")!=rec["RESULT.md"]:
                    raise Refused(f"verdict/{subject} does not hold this verdict: confirm it first")
                if not re.fullmatch(r"posted: \d+", how):
                    raise Refused("signed is not posted: close it with the id of its comment on the pull request")
        left = {n: b for n, b in names.items() if n not in (jid + ".md", jid + ".say")}
        return left, f"close {jid} {now or '-'} [{header(brief, 'Kind')} {header(brief, 'Subject')}] {how}: {first or 'no result'}", moves
    lead(edit, JOB + jid, "refs/heads/design/*", "refs/heads/design-verdict/*", "refs/heads/verdict/*")


def board(now=None):
    """Every owed job, worked out from origin alone. A line's key is the job and its commit, never its text."""
    at = refs(Q, JOB + "*")
    names, now, out = files(at.get(Q)), now or time.time(), []
    recs = {r.rsplit("/", 1)[1]: s for r, s in at.items() if r!=Q}
    have(*recs.values())
    for n in sorted(names):
        if not n.endswith(".md"):
            continue
        jid = n[:-3]
        tip = recs.pop(jid, None)
        if flaws(read(names[n])):
            out.append(f"BROKEN {jid} {(tip or '-')[:12]} its header: {flaws(read(names[n]))}")
            if not tip:
                continue
        if not tip:
            out.append(f"OPEN {jid} -")
            continue
        first = result(tip)
        age = int(now - int(git("log", "-1", "--format=%ct", tip))) // 60
        if first:
            out.append(f"RETURNED {jid} {tip[:12]} {first}")
        elif age > int(re.sub(r"\D.*", "", header(read(names[n]), "Silent")) or 30):
            out.append(f"SILENT {jid} {tip[:12]} {age} min")
    return out + [f"STRAY {j} {s[:12]} its job is closed" for j, s in sorted(recs.items())]


def show(jid):
    """A finished job's record."""
    tip = refs(DONE + jid).get(DONE + jid)
    if not tip:
        raise Refused(f"{jid} is not in the archive")
    return tip


def seat():
    sid = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or os.environ.get("CLAUDE_CODE_SESSION_ID") or ""
    return hashlib.sha256(re.sub("^(cse|session)_", "", sid).encode()).hexdigest()[:12] if sid else "unknown"


def take(model):
    """The first open job of this model that nobody holds, by its rank: creating its branch is the claim."""
    at = refs(Q, JOB + "*")
    briefs = {n[:-3]: read(b) for n, b in files(at.get(Q)).items() if n.endswith(".md") and JOB + n[:-3] not in at}
    for jid in sorted((j for j, b in briefs.items() if not flaws(b) and header(b, "Model")==model and seat() not in header(b, "Not").split()), key=lambda j: (int(header(briefs[j], "Rank", "50")), j)):
        c = commit(tree({"BRIEF.md": blob(briefs[jid])}), f"take {jid}\n\nSeat: {seat()}\nFrom: {at[Q]} {os.getpid()} {time.time_ns()}")
        if push((JOB + jid, None, c)):
            return jid, briefs[jid]
    return None, "NO-JOB"


def holder(tip):
    """The seat named in the claim, the record's first commit."""
    have(tip)
    return (re.findall(r"^Seat: (\S+)$", git("log", "--first-parent", "--format=%B", tip), re.M) or ["unknown"])[-1]


def say(jid, text, folder=None, result=False, work=None, out=lambda m: None):
    """One sign of life: writes what the folder holds, and gives back the messages this seat has not read. `work` is a commit of the
    seat's unfinished work: as a second parent it lives as long as the record does. A message counts as read by the call after the one that
    handed it to `out`: a call cut off shows it twice, never not at all."""
    ref = JOB + jid
    at = refs(Q, ref, "refs/heads/design/*")
    names = files(at.get(Q))
    if ref not in at or jid + ".md" not in names:
        raise Refused(f"{jid} is closed: stop")
    if "unknown" not in (holder(at[ref]), seat()) and holder(at[ref])!=seat():
        raise Refused(f"{jid} is held by another seat")
    old = files(at[ref])
    new = {}
    for root, _, fs in os.walk(folder or ""):
        for f in fs:
            p = os.path.join(root, f)
            new[os.path.relpath(p, folder)] = blob(open(p, encoding="utf-8").read())
    read_to = int((re.findall(r"^Read: (\d+)$", git("log", "-1", "--first-parent", "--format=%B", at[ref]), re.M) or ["0"])[0])
    said = read(names[jid + ".say"]).splitlines() if jid + ".say" in names else []
    seen = os.path.join(git("rev-parse", "--absolute-git-dir"), f"jobs-seen-{jid}")
    read_to = max(read_to, int(open(seen).read())) if os.path.exists(seen) else read_to
    if result:
        if said[read_to:]:
            raise Refused("a message is unread: say first, then done")
        verdict(first_line(new), read(names[jid + ".md"]), at)
    stands = result or (marked(at[ref]) and new.get("RESULT.md", old.get("RESULT.md"))==old.get("RESULT.md"))
    c = commit(tree({**old, **new, **{n: b for n, b in old.items() if n=="BRIEF.md"}}), f"{' '.join(text.split())}\n\nRead: {read_to}" + "\nResult: done" * stands, at[ref], work)
    if not push((ref, at[ref], c)):
        raise Refused(f"{jid}'s record moved under this seat: another writer, or it was closed")
    for m in said[read_to:]:
        out(m)
    with open(seen, "w") as f:
        f.write(str(len(said)))
    return said[read_to:]


def main(a):
    try:
        if a[0]=="take":
            jid, brief = take(a[1])
            print(f"CLAIMED {jid}\n\n{brief}" if jid else brief)
        elif a[0] in ("say", "done"):
            say(a[1], a[2] if a[0]=="say" else "done", a[3] if a[0]=="say" and len(a) > 3 else a[2] if a[0]=="done" else None, a[0]=="done", a[4] if a[0]=="say" and len(a) > 4 else None, lambda m: print("MESSAGE", m, flush=True))
        elif a[0]=="board":
            lines = board()
            print("\n".join(lines) or "nothing owed")
            return 1 if lines else 0
        elif a[0]=="show":
            rec = files(show(a[1]))
            print("\n".join(read(rec[n]) for n in ("BRIEF.md", "RESULT.md") if n in rec))
        else:
            {"add": add, "tell": tell, "close": close}[a[0]](*a[1:])
        return 0
    except Refused as e:
        print(f"REFUSED {e}")
        return 1
    except Exception as e:      # whatever it is, it is not "nothing owed"
        print(f"UNREAD {type(e).__name__}: {e}")
        return 2


if __name__=="__main__":
    sys.exit(main(sys.argv[1:]))
