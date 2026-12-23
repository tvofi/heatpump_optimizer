"""D5-s5 part g: comment units 173-257 of tools/audit/seat/bus.sh.

Every check runs bus.sh (or a function lifted from it) against throwaway repositories with gh and the other
remote-facing commands stubbed. The fixtures and stubs are the script's own self-test prelude, lifted by marker
lines; a check reads the arm's outcome plus any probe added here for the comment's exact claim.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: F401,F403,E402

BUS = SEAT / "bus.sh"
SRC = BUS.read_text(encoding="utf-8")
LINES = SRC.split("\n")
P = "tools/audit/seat/bus.sh#"
CODE = [ln for ln in LINES if not ln.lstrip().startswith("#")]


def at(marker, start=0):
    for i in range(start, len(LINES)):
        if marker in LINES[i]:
            return i
    raise LookupError(marker)


ST = at("self_test() {")


def seg(a, b=None):
    i = at(a, ST)
    return "\n".join(LINES[i:at(b, i + 1)]) if b else LINES[i]


def func(name):
    i = next(k for k, ln in enumerate(LINES) if ln.startswith(name + "() {"))
    if LINES[i].rstrip().endswith("}"):
        return LINES[i]
    return "\n".join(LINES[i:next(k for k in range(i + 1, len(LINES)) if LINES[k] == "}") + 1])


PRELUDE = "\n".join(LINES[ST + 1:at("# -x: the whole default line", ST)])
DHID = seg("dhid() { local t", "# Card C5: the per-PR delivery row")
ADDSTUB = seg("> \"$W/addstub\"")
GHSTUB = seg("> \"$W/ghstub\"") + "\nprintf '## Summary\\nx\\n' > \"$W/body31\""


def sh(body, timeout=150):
    d = tempfile.mkdtemp()
    try:
        os.makedirs(d + "/bin")
        os.makedirs(d + "/home")
        Path(d + "/bin/gh").write_text("#!/bin/sh\nexit 1\n")
        os.chmod(d + "/bin/gh", 0o755)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("HPO_", "BUS_", "GIT_"))}
        env.update(HOME=d + "/home", TMPDIR=d, PATH=d + "/bin:" + env["PATH"])
        script = ("set -uo pipefail\nROOT=%r\nROW_DIR=dev/programme/delivery\n%s\nmain() {\n%s\n%s\n}\nmain\n"
                  % (str(ROOT), re.search(r"^MECHANICAL_CLASSES=.*$", SRC, re.M).group(0), PRELUDE, body))
        Path(d + "/s.sh").write_text(script)
        r = subprocess.run(["bash", d + "/s.sh"], capture_output=True, text=True, env=env, timeout=timeout,
                           errors="replace")
        return r.stdout + r.stderr
    finally:
        shutil.rmtree(d, ignore_errors=True)


def confirm_flow():
    return "\n".join([
        seg("lg() { python3", "# Card C4: once verdict"), DHID,
        'git -C "$W/seat" fetch -q origin main; cbase=$(git -C "$W/seat" rev-parse origin/main)',
        seg("> \"$W/merge.md\"", "# ---- THE TIP IS WHAT"),
    ])


def fetch_flow():
    shim_log = r'''
mkdir -p "$W/log"; printf '#!/bin/bash\ncase "${1:-}" in ls-remote|fetch) echo "$*" >> "%s/order";; esac\nexec "%s" "$@"\n' "$W" "$(command -v git)" > "$W/log/git"; chmod +x "$W/log/git"
NO=$(run dispatch 30 "$h1" cmsg_O | sed -n 's/^bus-nonce: //p'); NO2=$(run dispatch 30 "$h2" cmsg_O | sed -n 's/^bus-nonce: //p')
printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h1" "$NO" > "$W/o1.md"; printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$h2" "$NO2" > "$W/o2.md"
seat push-verdict 30 "$W/o1.md" "$W/ev1" >/dev/null; : > "$W/order"
PATH="$W/log:$PATH" seat push-verdict 30 "$W/o2.md" "$W/ev2" >/dev/null
echo "ORDER $(grep 'review/30' "$W/order" | awk '{print $1}' | tr '\n' ' ')"
out=$(seat push-verdict 31 "$W/o1.md" "$W/ev1"); echo "FOREIGN rc=$? $out"
'''
    return seg('mkdir -p "$W/shim"', "# --- orphans") + shim_log


def orphan_flow():
    body = seg("mkc() { # <parent> <file>", "# The row dispatch requires")
    probe = ('echo "HEADMAIN $mb $(git -C "$W/seat" ls-remote origin refs/heads/main | cut -f1)"\n'
             '  # o1: a stranded opener')
    body = body.replace("mb=$(git -C \"$W/seat\" rev-parse HEAD)", "mb=$(git -C \"$W/seat\" rev-parse HEAD)\n  " + probe)
    green = 'expect "green: with the pull requests pushed nothing is stranded and the run is 0" $?'
    body = body.replace(green, green + '\n  echo "GREEN $(echo "$out" | tail -n 1)"')
    helpers = r'''
par=$(mkf "$mb" keep.txt 'k\n')
echo "MKC $(git -C "$W/seat" diff --name-status "$par" "$(mkc "$par" new)" | tr '\n\t' '; ')"
echo "MKD $(git -C "$W/seat" diff --name-status "$par" "$(mkd "$par" d new)" | tr '\n\t' '; ')"
echo "MKF $(git -C "$W/seat" diff --name-status "$par" "$(mkf "$par" new 'n\n')" | tr '\n\t' '; ')"
echo "MKFP $(git -C "$W/seat" rev-list --parents -n 1 "$(mkf "$par" n2 x "$mb")" | wc -w)"
'''
    # the '+' claim: the same run, on a copy of the script with the forcing '+' removed
    noplus = r'''
mkdir -p "$W/np/tools/audit/seat"; sed 's|"+refs/heads/handoff/\*:|"refs/heads/handoff/*:|' "$ROOT/tools/audit/seat/bus.sh" > "$W/np/tools/audit/seat/bus.sh"
cp "$ROOT/tools/audit/seat/ledger.py" "$W/np/tools/audit/seat/"; for f in "$ROOT"/tools/audit/seat/*.py; do cp "$f" "$W/np/tools/audit/seat/"; done
npr() { (cd "$W/seat" && HPO_BUS_STATE=$W/state HPO_BUS_POSTER=$W/poster HPO_BUS_REPO=o/r HPO_BUS_GH=false HOME=$W bash "$W/np/tools/audit/seat/bus.sh" "$@") 2>&1; }
g1=$(mkc "$mb" np-1); g2=$(mkc "$mb" np-2)
git -C "$W/seat" push -q origin "$g1:refs/heads/handoff/np" ; npr orphans --min-age-h 0 >/dev/null
git -C "$W/seat" push -q -f origin "$g2:refs/heads/handoff/np"
for i in 1 2; do out=$(npr orphans --min-age-h 0); echo "NOPLUS$i rc=$? $(echo "$out" | grep -c 'could not fetch')"; done
'''
    # the self-test reaches this arm after checking out the local main it made from origin's
    pre = 'git -C "$W/seat" fetch -q origin main; git -C "$W/seat" checkout -q main\n'
    return pre + body + helpers + noplus


def guard_flow():
    setup = "\n".join([
        ADDSTUB, DHID,
        'N=$(run dispatch 7 "$h1" cmsg_R | sed -n "s/^bus-nonce: //p")',
        'printf "Fix review: merge %s\\n\\nbus-nonce: %s\\n" "$h1" "$N" > "$W/m7.md"',
        'seat push-verdict 7 "$W/m7.md" "$W/ev1" >/dev/null; r1=$(tip review/7); run confirm 7 "$r1" >/dev/null',
        'git -C "$W/seat" checkout -q --detach "$h2"; printf "code\\n" > "$W/seat/carry-code.txt"',
        'git -C "$W/seat" add carry-code.txt; git -C "$W/seat" commit -q -m code; h2c=$(git -C "$W/seat" rev-parse HEAD)',
        'git -C "$W/seat" push -q origin "$h2c:refs/heads/h2c"',
    ])
    probe = r'''
echo "CHKARGS $(chk a in_progress; grep -c 'a in_progress' "$W/checks")"
BUS_TEST_CHECKS_FAIL=1 HPO_BUS_READ_SLEEP=0 HPO_BUS_CHECKS="bash $W/checks" run dispatch 36 "$h1" cmsg_404 >"$W/404" 2>&1
printf '#!/bin/bash\necho x >> "%s/reads"; echo "gh: Not Found (HTTP 404)" >&2; exit 1\n' "$W" > "$W/c404"
HPO_BUS_READ_SLEEP=0 HPO_BUS_CHECKS="bash $W/c404" run dispatch 37 "$h1" cmsg_404 >/dev/null 2>&1; echo "READS $(grep -c x "$W/reads")"
'''
    return setup + "\n" + seg("# CARD 3: a head holding", "# P76, P40/P207") + probe


def lock_leak_flow():
    # the arms under "#2310" sit after the P354 lock arms; this runs only them and what follows
    setup = "\n".join([
        DHID,
        'N=$(run dispatch 7 "$h1" cmsg_R | sed -n "s/^bus-nonce: //p")',
        'printf "Fix review: blocked %s harness: x\\n\\nbus-nonce: %s\\n" "$h1" "$N" > "$W/m7.md"',
        'seat push-verdict 7 "$W/m7.md" "$W/ev1" >/dev/null',
    ])
    return setup + "\n" + seg("r7=$(tip review/7)", "# THE REVIEW PACKET: dispatch names")


def landing_flow():
    return "\n".join([GHSTUB, DHID, 'm0=$(git -C "$W/seat" ls-remote origin refs/heads/main | cut -f1)',
                      seg("lroster() { # <carry json list>", "# P102: a second watcher")])


def adopt_flow():
    head = seg("sleep 30 & wl=$!", "# ADOPTION (decision 0017)")
    setup = seg("local A=$W/ad AM", "# Each refusal: review/7 does not move.")
    refuse = seg("arefuse() { # name pattern", "for f in tools/pr/x.py")
    probe = r'''
ag checkout -q "$AM"; before=$(git -C "$A/origin.git" rev-parse refs/pull/7/head); x=$(fx probe custom_components/x/a.py)
echo "FXPUSH $x $before $(git -C "$A/origin.git" rev-parse refs/pull/7/head)"
ag checkout -q main
ah2=$(fx r tools/pr/x.py); aset "$ah2" "Fix review: merge $ah2"; arefuse "class-R" "class R: tools/pr/x.py"
aset "$AH" "Fix review: blocked $AH claims: moved"; arefuse "blocked" "only a merge verdict is adopted"
'''
    tail = seg("# main's copy decides: a main whose", "out=$(adopt_run adopt-from-main 7 31")
    return "\n".join([head, setup, refuse, probe, tail])


def misc_flow():
    return "\n".join([
        DHID,
        'out=$(dhid 7 "$h1" cmsg_P --harness dev/audit/harnesses/x.py); echo "PK rc=$? $(tail -n 1 "$W/packs") $(echo "$out" | grep -c "^review-packet: ")"',
        'n=$(grep -c . "$W/state/dispatched"); BUS_PACK_REFUSE=1 dhid 7 "$h1" cmsg_P >/dev/null; echo "PKREF rc=$? $(( $(grep -c . "$W/state/dispatched") - n ))"',
        'out=$(BUS_PACK_UNAVAILABLE=1 dhid 7 "$h1" cmsg_P); echo "PKUN rc=$? $(echo "$out" | grep "^review-packet" )"',
        'for c in 1 3 0 2; do n=$(grep -c . "$W/state/dispatched"); out=$(BUS_CLASSIFY_RC=$c dhid 7 "$h1" cmsg_K); echo "RV$c rc=$? $(( $(grep -c . "$W/state/dispatched") - n )) $(echo "$out" | grep -c REPAIR-OWED)"; done',
        'out=$(BUS_CLASSIFY_RC=1 BUS_CLASSIFY_CAUSE=moved dhid 7 "$h1" cmsg_K); echo "RVMOVED rc=$? $(echo "$out" | grep -c REPAIR-OWED)"',
        'out=$(BUS_CLASSIFY_RC=3 BUS_INHERITED_RC=1 BUS_INHERITED_TIP=red dhid 7 "$h1" cmsg_K); echo "INH3 rc=$? $(echo "$out" | grep -c "inherited from main")"',
        'out=$(BUS_CLASSIFY_RC=1 BUS_INHERITED_RC=1 BUS_INHERITED_TIP=green dhid 7 "$h1" cmsg_K); echo "INH1 rc=$? $(echo "$out" | grep -c "inherited from main")"',
        'printf "# note\\n" > "$W/dn.md"; (cd "$W/seat" && run push-design G1 "$W/dn.md" >/dev/null); d1=$(git -C "$W/origin.git" rev-parse refs/heads/design/G1)',
        '(cd "$W/seat" && run push-design G1 "$W/dn.md" >/dev/null); echo "DAPPEND $([ "$(git -C "$W/origin.git" rev-parse refs/heads/design/G1)" = "$d1" ] && echo same)"',
        'echo "DESIGN $(git -C "$W/origin.git" show "$d1:design.md")"',
        'printf "Design review: approve %s\\n" "$d1" > "$W/dv.md"; (cd "$W/seat" && run push-design-verdict G1 "$W/dv.md" >/dev/null); echo "DV rc=$? $(git -C "$W/origin.git" show refs/heads/design-verdict/G1:verdict.md | grep -c "$d1")"',
        'printf "Design review: approve %040d\\n" 7 > "$W/dv2.md"; out=$(cd "$W/seat" && run push-design-verdict G1 "$W/dv2.md"); echo "DVBAD rc=$?"',
        func("design_tip"), func("one_file_tree"),
        'echo "TIP $(cd "$W/seat" && REMOTE=origin design_tip G1) $d1 none=$(cd "$W/seat" && REMOTE=origin design_tip nope)"',
        't=$(cd "$W/seat" && one_file_tree "$W/dn.md" design.md); echo "OFT $(git -C "$W/seat" cat-file -t "$t") $(git -C "$W/seat" ls-tree --name-only "$t")"',
    ])


FLOWS = {"confirm": confirm_flow, "fetch": fetch_flow, "orphan": orphan_flow, "guard": guard_flow,
         "leak": lock_leak_flow, "landing": landing_flow, "adopt": adopt_flow, "misc": misc_flow}


@lru_cache(None)
def outputs():
    with ThreadPoolExecutor(len(FLOWS)) as ex:
        futs = {k: ex.submit(sh, f()) for k, f in FLOWS.items()}
        return {k: f.result() for k, f in futs.items()}


def out(flow):
    return outputs()[flow]


def line(flow, key):
    return next((ln[len(key):].strip() for ln in out(flow).split("\n") if ln.startswith(key)), "")


def arms(flow, *names):
    """(all passed, text): each name is a fragment of one self-test arm's title; every match must read ok."""
    got = [ln for ln in out(flow).split("\n") if ln.startswith(("  ok ", "  FAIL "))]
    bad, n = [], 0
    for name in names:
        hit = [ln for ln in got if name in ln]
        n += len(hit)
        if not hit:
            bad.append("no arm: " + name)
        bad += [ln.strip()[:120] for ln in hit if ln.startswith("  FAIL")]
    return (not bad, "%d arm(s) ok" % n if not bad else "; ".join(bad))


def a(uid, flow, *names, what=None):
    row(P + uid, lambda: arms(flow, *names), what or "run the arm(s) over stubbed repositories: " + names[0][:70])


def probe(uid, fn, what, truth=""):
    row(P + uid, fn, what, truth)


# confirm / replay / read side
a("c03b1141da", "confirm", "a second confirm of a posted tree is refused and verdict/<pr> stays")
a("6e049a941a", "confirm", "a confirm under a live holder's lock waits", "a dead holder's lock is taken over and released")
a("ed041b953b", "confirm", "moved to another pull request does not post", "a signature over another tree does not post")
a("667b350d78", "confirm", "round 1's nonce does not count at another head")
a("8c498e86bc", "confirm", "a confirmed verdict replayed after a later round does not post again")
a("b73991ee5c", "confirm", "a replay with its signature line re-encoded does not post again",
  "a signature line that is not canonical base64 does not verify")


def raw_first():
    ok, t = arms("confirm", "watch refuses a raw ref outside the grammar")
    u, p = func("unpack"), func("post_verdict")
    order = p.index("unpack verdict") < p.index("signed_by_approver")
    return ok and order, t + "; post_verdict calls unpack before the signature check: %s" % order


probe("d6018482d7", raw_first, "post an unsigned malformed raw ref; order of checks in post_verdict")
a("0064c536d6", "confirm", "unpack refuses a proposal whose evidence names differ only by case",
  "unpack lets distinct evidence names past the case check")


def rawev_helper():
    body = seg("rawev() { # names...", 't=$(printf \'Fix review: merge %s\\n\' "$h1" | rawev HEAD.txt head.txt)')
    o = sh(body + '\nt=$(printf "V\\n" | rawev a.log b.log); echo "RAWEV $(git -C "$W/seat" show "$t:VERDICT.md")|'
                  '$(git -C "$W/seat" ls-tree -r --name-only "$t" | tr "\\n" " ")|$(git -C "$W/seat" show "$t:evidence/b.log")|$h1"')
    got = next(ln for ln in o.split("\n") if ln.startswith("RAWEV"))[6:].split("|")
    return got[0] == "V" and "evidence/a.log evidence/b.log" in got[1] and got[3] in got[2], "|".join(got[:2])


probe("af7dcb4bf0", rawev_helper, "call the rawev helper with two names and read the commit back")
a("be460c010a", "confirm", "unpack names both colliding names when the folded file would not name the head")
a("eea6b3b129", "confirm", "the read-back does not find prints signed-not-posted")
a("d332606061", "confirm", "null control (automatic carry): a commit editing", "null control (automatic carry): a main merge",
  "automatic carry: a carried head still red", "automatic carry: a mutation-pin commit carries the verdict",
  what="run the automatic-carry arms: real review_carry.py over pin, own-file and conflict ranges")


def no_timeout():
    used = [ln.strip() for ln in CODE if re.search(r"(^|[;&|(]\s*)timeout\s+\S", ln)]
    ok, t = arms("confirm", "watch without --once keeps waiting")
    return ok and not used, t + "; code lines invoking timeout: %d" % len(used)


probe("1cf0a5c24e", no_timeout, "grep code lines for a timeout invocation and run the waiting-watch arm")


def fetch_order():
    seq = line("fetch", "ORDER").split()
    ok = "fetch" in seq and "ls-remote" in seq and seq.index("fetch") < seq.index("ls-remote")
    return ok, "git calls on the ref during an append, in order: " + " ".join(seq)


probe("26f36ef148", fetch_order, "trace ls-remote/fetch during an appending push-verdict",
      truth="append_commit reads the tip with ls-remote BEFORE its fetch; there is no window between 'fetch of the bus ref' and 'its read of the tip'")


def nonce_head():
    ok, t = arms("fetch", "an intervening fetch of an unrelated ref does not reparent")
    ok2, t2 = arms("confirm", "round 1's nonce does not count at another head")
    return ok and ok2, t + "; " + t2


probe("08af5be6de", nonce_head, "append with a fresh dispatch at h2 under a planted fetch; refuse an old-head nonce")
a("759018d832", "fetch", "an ordinary append with no intervening fetch is the same commit object")


def foreign_nonce():
    o = line("fetch", "FOREIGN")
    return "belongs to pull request #30" in o and not o.startswith("rc=0"), o[:90]


probe("3bcf96a104", foreign_nonce, "push a verdict for another pull request with pull request 30's nonce")
a("6246f74d6e", "fetch", "a repeated push-verdict of one verdict appends nothing", "a verdict with a new nonce, so a new tree")


def every_call():
    st = LINES[ST:at("topic_ok() {")]
    calls = []
    for i, ln in enumerate(st):
        if re.search(r'bash "\$(ROOT/tools/audit/seat|W/o/b/c)/bus\.sh"', ln):
            j = i
            while j and st[j - 1].endswith("\\"):
                j -= 1
            stmt = "\n".join(st[j:i + 1])
            if "o/b/c" not in stmt and "HPO_BUS_POSTER=" not in stmt:
                calls.append(ST + i + 1)
    ok, t = arms("fetch", "a copy outside a checkout refuses before it pushes")
    return ok and not calls, t + "; other self-test calls of bus.sh without HPO_BUS_POSTER at line(s) %s" % calls


probe("2b49bc90d3", every_call, "run the copied-script arm; scan the self-test's other bus.sh calls for HPO_BUS_POSTER",
      truth="the guard behaves as said, but 'every other call in this self-test sets it' is false: the waiting-watch call sets only HPO_BUS_STATE")


def orphan_header():
    ok, t = arms("orphan", "repair=opener, exit 1", "behind its ref is repair=update", "repair=review, a human decision",
                 "inside the two-hour window", "no body ref is never owed", "nothing is stranded and the run is 0")
    hm = line("orphan", "HEADMAIN").split()
    return ok and len(hm) == 2 and hm[0] == hm[1], t + "; HEAD equals origin main: %s" % (len(hm) == 2 and hm[0] == hm[1])


probe("60c7a145c0", orphan_header, "run the orphans arms; compare HEAD with origin's main")


def helper(key, want):
    def f():
        got = line("orphan", key + " ")
        return got.strip("; ") == want, "diff of the new commit against its parent: " + got

    return f


probe("b547f9f62c", helper("MKC", "A new"), "run mkc on a parent holding one file and diff",
      truth="mkc commits a tree holding ONLY <file> (mktree of one entry): every other file of the parent is deleted")
probe("f6cba51da1", helper("MKD", "A d/new"), "run mkd on a parent holding one file and diff",
      truth="mkd commits a tree holding ONLY <dir>/<file>: every other file of the parent is deleted")


def mkf_h():
    d, n = line("orphan", "MKF "), line("orphan", "MKFP ")
    return d.strip("; ") == "A new" and n == "3", "diff: %s; words with second parent: %s" % (d, n)


probe("9994f05b7d", mkf_h, "run mkf with and without a second parent")
a("0cbbebe376", "orphan", "repair=opener, exit 1")
a("0d0081f1ab", "orphan", "merged at or after its tip is merged-pr", "merged before the tip leaves it ORPHAN")
a("1530eb26a1", "orphan", "inside the two-hour window is in flight")
a("2a0ecc6bff", "orphan", "a handoff ref with no body ref is never owed")
a("89e3429fe7", "orphan", "behind its ref is repair=update")
a("bd411f9d84", "orphan", "behind its newer handoff is repair=update", "at the handoff tip is discharged by name")
a("83eac0adb7", "orphan", "repair=review, a human decision")
a("1df87dbbd7", "orphan", "under a moved path is SUPERSEDED", "--no-content reads the same ref as stranded")
a("812b909a89", "orphan", "#2397's shape")


@lru_cache(None)
def classified():
    import ledger
    d = tempfile.mkdtemp()
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(HOME=d, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t", GIT_COMMITTER_NAME="t",
               GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_EMAIL="t@t")

    def git(args, extra=None):
        r = subprocess.run(["git", "-C", d] + args, capture_output=True, text=True, env={**env, **(extra or {})})
        return r.returncode, r.stdout

    def commit(text_, parent=None):
        Path(d, "rev.txt").write_text(text_)
        git(["add", "rev.txt"])
        t = git(["write-tree"])[1].strip()
        return git(["commit-tree", t, "-m", "x"] + (["-p", parent] if parent else []))[1].strip()

    try:
        git(["init", "-q"])
        r0 = commit("x\nfi\ny\nfi\np\nq\nr\ns\nt\n")
        r1 = commit("x\nfi\ny\np\nq\nr\ns\nt\n", r0)
        m3 = commit("x\nfi\ny\np\nq\nr\ns\nT\n", r0)
        m3 = git(["commit-tree", m3 + "^{tree}", "-p", r0, "-m", "main"])[1].strip()
        return (ledger.landed(git, m3, r1), ledger.reverse_applies(git, m3, r1), ledger.covered(git, m3, r1))
    finally:
        shutil.rmtree(d, ignore_errors=True)


def reverse_only():
    why, rev, cov = classified()
    ok, t = arms("orphan", "applies to main reversed and not forward")
    return ok and why == "reverse-apply" and rev and not cov, "landed=%s reverse=%s covered=%s; %s" % (why, rev, cov, t)


probe("919ca98efc", reverse_only, "call ledger.landed/reverse_applies/covered on the planted patch")
a("2e987af826", "orphan", "a patch main does not hold stays stranded")
a("d49230db26", "orphan", "only by a clean merge is discharged")
a("36f3481cb3", "orphan", "a merge with its own resolution")


def green():
    ok, t = arms("orphan", "nothing is stranded and the run is 0")
    g = line("orphan", "GREEN")
    return ok and "0 stranded" in g, g[:80]


probe("9518ab44e3", green, "run the green orphans arm and read the summary line")


def forced():
    ok, t = arms("orphan", "rewritten non-fast-forward after a run is still read")
    n1, n2 = line("orphan", "NOPLUS1"), line("orphan", "NOPLUS2")
    return ok and n1.endswith(" 1") and n2.endswith(" 1") and "rc=1" in n1, t + "; without '+': %s / %s" % (n1, n2)


probe("676e26189d", forced, "run orphans after a force-push, with and without the '+' refspec")
a("f44337a766", "orphan", "a classifier that fails refuses orphans")
a("bbd341f006", "orphan", "an unreachable remote still refuses")


def row_required():
    d = func("dispatch")
    code = "\n".join(ln for ln in d.split("\n") if not ln.lstrip().startswith("#"))
    reads = "ROW_DIR" in code
    ok, t = arms("guard", "a dispatch is held (rc 3")
    o = sh('git -C "$W/seat" checkout -q --detach "$norow"; ls "$W/seat/$ROW_DIR" >/dev/null 2>&1; echo "HAS $?"\n'
           'out=$(run dispatch 7 "$norow" x); echo "MINT rc=$? $(echo "$out" | grep -c "^bus-nonce")"')
    mint = next((ln for ln in o.split("\n") if ln.startswith("MINT")), "")
    return reads, "dispatch reads ROW_DIR: %s; head with no row: %s" % (reads, mint)


probe("e51626a21c", row_required, "dispatch at a head with no delivery row; search dispatch() for ROW_DIR",
      truth="dispatch requires no delivery row and reads no ROW_DIR (retired, card C5): it mints at a head with none")


def one_writer():
    hits = [f.name for f in SEAT.glob("*.sh")
            if re.search(r"^\s*write_row\(\)|record: the delivery row f[o]r", f.read_text(), re.M)]
    return hits == ["delivery_row.sh"], "scripts defining write_row or a row commit: %s" % hits


probe("bb28f15d08", one_writer, "scan tools/audit/seat/*.sh for write_row definitions and row commit messages")
a("63d5a4a37b", "leak", "refuses a first line naming a host path", "proposes the same verdict with a clean first line")
a("827f262cfe", "guard", "a head holding a merge verdict is refused, recording nothing",
  "card 3 past card C4's derive")
a("ba20c0f295", "guard", "while mutation-autofix is in progress", "a queued closures-autofix holds")


def chk_args():
    n = line("guard", "CHKARGS")
    return n not in ("", "0"), "stub lines holding the passed name-status pair: %r" % n


probe("bc574fe009", chk_args, "call chk with a name-status pair and inspect the stub it writes",
      truth="chk takes no arguments: it writes the stub that reads the name/status lines from $W/checks-in")


def failed_read():
    ok, t = arms("guard", "a failed check-runs read is reported")
    n = line("guard", "READS")
    return ok and n == "1", t + "; reads made on a 404: " + n


probe("a40844973c", failed_read, "dispatch with a 404 check-runs reader; count the reads")
a("7a7f802b83", "guard", "leaves verdict/<pr> at the first signed commit and posts there")
a("d697c16f6c", "guard", "two concurrent confirms produce one verdict commit and one post")
a("9ef994701a", "guard", "two concurrent confirms produce one verdict commit and one post")
a("01d7953fa1", "guard", "a lock whose pid is not yet written", "an empty pid left past the settle")


def below():
    here = next(i for i, ln in enumerate(LINES) if "is exercised on pull request 30 below" in ln)
    uses = [i for i, ln in enumerate(LINES) if i > ST and re.search(r"run dispatch 30 ", ln)]
    after = [i for i in uses if i > here]
    return bool(after), "comment at line %d; dispatches of pull request 30 at lines %s" % (here + 1, [i + 1 for i in uses])


probe("2c7275df6d", below, "locate the pull request 30 refusal arms relative to the comment",
      truth="the pull request 30 arms are ABOVE this comment, not below")
a("4f6c1eddd7", "leak", "refuses an unrouted finding item", "once its finding names a live group",
  "refuses a home path at line 7", "with the path written ~/")


def home():
    r = seg("run() { (cd", "seat() { BUS_ID")
    ok, t = arms("leak", "refuses a home path at line 7")
    return ok and "HOME=$W " in r, t + "; run() sets HOME=$W: %s" % ("HOME=$W " in r)


probe("6539718388", home, "read run()'s environment and run the home-path arm")
a("1005d771fd", "leak", "naming one of two survivors", "another blocked class over the same evidence proposes",
  "once it lists both survivors")


def rounds_are_commits():
    ok, t = arms("leak", "five re-posts at one head count as one round")
    return not ok, "five blocked commits at one head dispatch as one round: %s" % ok


probe("51d4da3a72", rounds_are_commits, "dispatch over five blocked commits at one head",
      truth="rounds are the DISTINCT blocked heads (blocked_rounds: sort -u), not the blocked commits")


def body_reads():
    d = func("carry_landed")
    ok, t = arms("leak", "two blocked rounds dispatch, the re-cut rule reading no pull-request body")
    return ok and '.body // ""' in d and "--jq .body)" in func("three_rounds"), t


probe("688b542013", body_reads, "run the two-round arm; read both jq filters")
a("7fc4f4c6a0", "leak", "five re-posts at one head count as one round")


def mech_latest():
    got = [ln for ln in out("leak").split("\n") if "block dispatches with no note" in ln and "class-ratchet" not in ln]
    good = got and all(ln.startswith("  ok") for ln in got)
    return bool(good), "%d mechanical classes dispatch a fourth round; all ok: %s" % (len(got), bool(good))


probe("8c0ade77b0", mech_latest, "a fourth round whose latest block is each mechanical class")


def exempt():
    fx = (ROOT / "dev/governance/roles/fixer.md").read_text()
    para = fx[fx.index("**Never for a mechanical-only gap**"):].split("\n\n")[0]
    doc = set(re.findall(r"`([a-z][a-z-]*)`", para))
    code = set(re.search(r'^MECHANICAL_CLASSES=" (.*) "$', SRC, re.M).group(1).split())
    return doc == code, "in fixer.md only: %s; in MECHANICAL_CLASSES only: %s" % (sorted(doc - code), sorted(code - doc))


probe("11322356f7", exempt, "compare the paragraph's backticked words with MECHANICAL_CLASSES",
      truth="the two sets differ at this tree: fixer.md also exempts class-ratchet-red, which bus.sh lacks, so that block is refused")
a("5c969361e7", "leak", "every MECHANICAL_CLASSES word is a web-fix-wave.js VERDICT_CLASSES word")
a("ed554e5b41", "leak", "a second class-open block on one axis refuses at round two", "--past-three dispatches past a repeated axis")


def packet():
    pk, ref, un = line("misc", "PK "), line("misc", "PKREF"), line("misc", "PKUN")
    ok = ("--harness|dev/audit/harnesses/x.py" in pk and pk.endswith(" 1") and ref == "rc=1 0"
          and un.startswith("rc=0 review-packet: unavailable"))
    return ok, "refused: %s; unrenderable: %s" % (ref, un[:70])


probe("cd2112284c", packet, "dispatch with a rendering, refusing and unavailable packer stub")


def reviewable():
    v = {k: line("misc", "RV%s " % k) for k in "1302"}
    ok = v["1"] == "rc=5 0 1" and v["3"] == "rc=3 0 0" and v["0"] == "rc=0 1 0" and v["2"] == "rc=1 0 0"
    return ok, "rc/records/repair-lines: %s; moved: %s" % (v, line("misc", "RVMOVED"))


probe("7606deeaeb", reviewable, "dispatch with the classifier stub not-ready, pending, ready and unreadable")


def inherited():
    a3, a1 = line("misc", "INH3"), line("misc", "INH1")
    return a3 == "rc=3 1" and a1 == "rc=5 1", "pending: %s; not ready: %s" % (a3, a1)


probe("e79ccd2c17", inherited, "review_gate with the inherited-red stub on a pending and a not-ready head")


def design():
    d, v, bad, app = line("misc", "DESIGN"), line("misc", "DV "), line("misc", "DVBAD"), line("misc", "DAPPEND")
    return d == "# note" and v == "rc=0 1" and bad == "rc=1" and app == "same", "verdict: %s; other sha: %s" % (v, bad)


probe("ed50c8fe6f", design, "push-design and push-design-verdict, with a wrong sha as null")
a("b478b70642", "landing", "dispatch refuses a body carry its group does not hold", "once the group's carries name the pull request")


def lroster():
    ok, t = arms("landing", "once the group's carries name the pull request")
    f = seg("lroster() { # <carry json list>", "lroster '[]'")
    o = sh('m0=$(git -C "$W/seat" ls-remote origin refs/heads/main | cut -f1)\n' + f + "\nlroster '[\"c1\"]'\n"
           'echo "R $(git -C "$W/seat" show origin/main:dev/programme/rosters/wave-r10-groups.json)"')
    r = next((ln for ln in o.split("\n") if ln.startswith("R ")), "")
    return ok and '"R10-LIVE"' in r and '"carry": ["c1"]' in r, r[:100]


probe("8682de7152", lroster, "call lroster with one carry and read origin/main's roster")


def own_topic():
    ok, t = arms("landing", "a body's own-group status line passes", "under another group's head ref is still refused")
    d = tempfile.mkdtemp()
    try:
        Path(d, "b").write_text("## Forward-carry\n\n- Carry 0: not built here. Carry: R10-LIVE\n")
        o = sh(GHSTUB + '\nm0=$(git -C "$W/seat" ls-remote origin refs/heads/main | cut -f1)\n'
               + seg("lroster() { # <carry json list>", "lroster '[]'") + "\nlroster '[\"From #99: the store seam.\"]'\n"
               + "cp %s/b \"$W/body31\"\n" % d + seg("> \"$W/ghstub2\"") + "\n"
               + 'for ref in fix/r10-live fix/unrelated-x; do out=$(HEADREF=$ref BUS_GH="bash $W/ghstub2" run dispatch 7 "$h1" x); '
                 'echo "OWN $ref rc=$? $(echo "$out" | grep -c "^CARRY-MISSING")"; done')
    finally:
        shutil.rmtree(d, ignore_errors=True)
    r = [ln for ln in o.split("\n") if ln.startswith("OWN")]
    return ok and r == ["OWN fix/r10-live rc=0 0", "OWN fix/unrelated-x rc=1 1"], "; ".join(r)


probe("7d226f15af", own_topic, "dispatch with the status line under own and another head ref")


def sentinel():
    ok, t = arms("landing", "the sentinel fixture's token", "read whole, not cut by the sentinel strip")
    mut = func("carry_landed").replace("2>/dev/null && echo x)", "2>/dev/null)")
    o = sh('m0=$(git -C "$W/seat" ls-remote origin refs/heads/main | cut -f1)\n'
           + seg("lroster() { # <carry json list>", "lroster '[]'") + "\nlroster '[]'\n"
           "printf '## Forward-carry\\n\\n- The census misses the store seam. Carry: R10-LIVE_x\\n' > \"$W/body31\"\n"
           + mut + "\nprintf '#!/bin/bash\\nprintf \"HEADREF:fix/unrelated-x\\\\n\"; cat \"%s/body31\"\\n' \"$W\" > \"$W/g2\"\n"
           '(cd "$W/seat" && REPO=o/r HPO_BUS_GH="bash $W/g2" && export HPO_BUS_GH && carry_landed 7) > "$W/m" 2>&1; '
           'echo "MUT rc=$? $(grep -c CARRY-MISSING "$W/m")"')
    m = next((ln for ln in o.split("\n") if ln.startswith("MUT")), "")
    return ok and m.startswith("MUT rc=1") and not m.endswith(" 0"), t + "; without the sentinel: " + m


probe("1aefcc3ad3", sentinel, "run the arms, then carry_landed with the '&& echo x' sentinel removed")
a("6a44dcef18", "adopt", "watch --once under a live watcher's lock", "a dead watcher's lock is taken over")


def adopt_setup():
    ok, t = arms("adopt", "adopt: an allowlisted contributor's merge verdict")
    s = seg("local A=$W/ad AM", "fx() { # name path")
    return ok and all(k in s for k in ('cp -R "$ROOT/tools"', "$A/gh/bankaifan/hpo.git", "--bare")), t


probe("f82219117d", adopt_setup, "build the adoption origin and fork and adopt once")


def stale():
    s = out("adopt")
    ok, t = arms("adopt", "after main's policy_lint --pr-body and carry_audit.py ran")
    later = seg("git -C \"$A/seat\" fetch -q origin main", "fx() { # name path").split("\n")[1:]
    moved = [ln for ln in later if "$A/seat" in ln and re.search(r"fetch|pull", ln)]
    return ok and not moved, t + "; later seat fetches in the fixture: %d" % len(moved)


probe("d3f7b9722d", stale, "adopt with the seat's origin/main left behind")


def fx_push():
    v = line("adopt", "FXPUSH").split()
    ok = len(v) == 3 and v[2] == v[0]
    return ok, "pull ref after fx equals the new head: %s" % ok


probe("b7c0ed9ba8", fx_push, "call fx and read refs/pull/7/head before and after",
      truth="fx only commits and prints the head; the pull ref is pushed by aset")


def two_dot():
    ok, t = arms("adopt", "adopt: an allowlisted contributor's merge verdict")
    ln = seg("# main moves on after the fork point", "aset() {")
    return ok and "tools/pr/README.md" in ln and 'merge-base "$m" "$head"' in func("adopt_from_main"), t


probe("6edf9247bc", two_dot, "adopt a head whose main has since moved in tools/ (three-dot range in adopt_from_main)")


def aset_shape():
    ok, t = arms("adopt", "its first line the contributor's")
    f = seg("aset() { # head verdict-first-line", "cat > \"$A/bin/gh\"")
    return ok and all(k in f for k in ("refs/pull/7/head", "probe/rev-7", "pull.json", "comment.json", "${4:-}", "${3:-$2}")), t


probe("a19f34e42b", aset_shape, "run aset and adopt from what it wrote")


def provenance():
    ok, t = arms("adopt", "its first line the contributor's", "after main's policy_lint")
    return ok and "refs/hpo-bus/adopt-main" in func("adopt"), t


probe("32f323bd50", provenance, "adopt from a seat at the old main; the provenance line must name the new one")
a("df681441ec", "adopt", "adopt refuses class-R", "adopt refuses blocked")


def arefuse_args():
    f = seg("arefuse() { # name pattern", "for f in tools/pr/x.py")
    return 'grep' not in f.split("\n")[0] and '"$2"' in f and "adopt refuses $1" in f, "$1 is the arm name, $2 the expected pattern"


probe("608152272a", arefuse_args, "read arefuse's two positional parameters")
a("8e0bdef63f", "adopt", "adopt refuses by MAIN's copy of outside.py")


def no_probe():
    hits = [i + 1 for i, ln in enumerate(LINES)
            if not ln.lstrip().startswith("#") and "grep -nE" not in ln
            and re.search(r'(echo|printf)\b[^|#]*"\$\{?\w+\}?"\s*\|\s*grep\s+-[A-Za-z]*q', ln)]
    o = subprocess.run(["bash", "-c", 'set -o pipefail; big=$(printf "m\\n"; yes | head -n 200000); echo "$big" | grep -q m; echo $?'],
                       capture_output=True, text=True).stdout.strip()
    return not hits and o != "0", "offending lines: %s; matched probe through a pipe under pipefail: rc %s" % (hits, o)


probe("d6d3b785f6", no_probe, "scan the file for captured output piped to grep -q; reproduce the pipefail failure")


def tip_fn():
    v = line("misc", "TIP ").split()
    return len(v) == 3 and v[0] == v[1] and len(v[0]) == 40 and v[2] == "none=", "design_tip: %s..., missing: empty" % v[0][:8]


probe("9a2f6a25ce", tip_fn, "call design_tip on a pushed and an absent topic")


def oft():
    v = line("misc", "OFT")
    return v == "tree design.md", "one_file_tree printed a %s" % v


probe("144b07bb3e", oft, "call one_file_tree and inspect the object")


def note():
    return line("misc", "DESIGN") == "# note", "design/<topic>:design.md = " + line("misc", "DESIGN")


probe("6e5445f9f9", note, "push-design and read design.md back")
probe("e4f9b24af7", lambda: (line("misc", "DV ") == "rc=0 1", line("misc", "DV ")),
      "push-design-verdict and read verdict.md back")
