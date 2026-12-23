"""Executed checks for the comment and docstring units of tools/audit/carry_audit.py up to line 748."""
import contextlib
import io
import inspect
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import carry_audit as M
import roster_lib as R

F = "tools/audit/carry_audit.py"
ROOT = Path(M.__file__).resolve().parents[2]
SRC = (ROOT / F).read_text()
CHECKS = {}


def reg(h, flags=(), why="", truth=None):
    def deco(fn):
        CHECKS[F + "#" + h] = {"check": fn, "flags": set(flags), "why": why}
        if truth:
            CHECKS[F + "#" + h]["truth"] = truth
        return fn
    return deco


def noclaim(h, reason):
    CHECKS[F + "#" + h] = {"noclaim": reason, "flags": set(), "why": ""}


class Claims:
    def __init__(self):
        self.n, self.bad = 0, []

    def __call__(self, cond, msg):
        self.n += 1
        if not cond:
            self.bad.append(msg)

    def done(self):
        assert not self.bad, "; ".join(self.bad)
        return f"{self.n} claims hold"


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            r = fn(*a, **k)
        except SystemExit as e:
            r = f"SystemExit {e.code}"
    return r, out.getvalue()


def grp(name, stage="not-started", **kw):
    return dict({"group": name, "issues": [], "fixes": [], "resume": {"stage": stage}}, **kw)


def D(*groups, carry=(), **kw):
    return M.Dests({"groups": list(groups)}, set(carry), **kw)


def its(text, verdict=False):
    return M.items(text, verdict)


def flagged(text, verdict=False):
    return [i["text"] for i in its(text, verdict) if i["flagged"]]


def why(text, verdict=False):
    return [i["why"] for i in its(text, verdict) if i["flagged"]]


def blocked(body):
    return "Fix review: blocked abc1234\n\n" + body


def merged(body):
    return "Fix review: merge abc1234\n\n" + body


def git(repo, *a):
    env = dict(os.environ, GIT_AUTHOR_NAME="a", GIT_AUTHOR_EMAIL="a@b", GIT_COMMITTER_NAME="a",
               GIT_COMMITTER_EMAIL="a@b", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, env=env, check=True).stdout.strip()


ROSTER = "dev/programme/rosters/wave-r10-groups.json"
RREF = "origin/handoff/audit-r10-roster"


def commit(repo, groups, carries=(), msg="c"):
    p = Path(repo, ROSTER)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"groups": groups}))
    for n in carries:
        c = Path(repo, "dev/programme/carries", f"carry-{n}.json")
        c.parent.mkdir(parents=True, exist_ok=True)
        c.write_text(json.dumps({"issue": n}))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", msg)
    return git(repo, "rev-parse", "HEAD")


def make_repo(td, main=True, round_groups=None):
    """HEAD holds R10-TREE; origin/main (a child commit) holds R10-MAIN; the round ref R10-ROUND."""
    repo = Path(td)
    git(repo, "init", "-q")
    base = commit(repo, [grp("R10-TREE-A")])
    mainc = commit(repo, [grp("R10-MAIN-A")], msg="m")
    if main:
        git(repo, "update-ref", "refs/remotes/origin/main", mainc)
    if round_groups is not None:
        r = commit(repo, round_groups, msg="r")
        git(repo, "update-ref", "refs/remotes/" + RREF, r)
    git(repo, "checkout", "-q", "--detach", base)
    return repo


def parse_cli(argv):
    """Whether argparse in main() accepts argv (the command body is cut off at load_dests)."""
    class Stop(Exception):
        pass

    def boom(*a, **k):
        raise Stop
    saved = {n: getattr(M, n) for n in ("load_dests", "owner_corpus", "sweep_ref")}
    saved_rl = R.roster_path
    M.load_dests = M.owner_corpus = M.sweep_ref = boom
    R.roster_path = boom
    try:
        try:
            r, out = quiet(M.main, argv)
        except (Stop, OSError):
            return True
        return r != "SystemExit 2"
    finally:
        for n, v in saved.items():
            setattr(M, n, v)
        R.roster_path = saved_rl


@reg("46bb5aa976", truth="HTML comments are not dropped (only a line opening with <!--); a body item elsewhere is also a "
     "finding via owed_carry; the round-branch fallback applies with --roster-ref too; `dismissed:` words need 2+ "
     "characters; a supersede exempts a destination; drift misses a brief the later roster lacks; `roster` also "
     "reports refused/deferred groups; an unanswered fold exits 1 with every item routed")
def c_module():
    c = Claims()
    for argv in (["check", "--body", "/nonexistent"], ["pr", "1"], ["sweep", "--prs", "1,2", "--from-dir", "x", "--issues",
                 "--ledger", "f"], ["sweep", "--last", "3"], ["owners", "a", "b", "--ledger", "f"],
                 ["roster", "--open-issues", "f"], ["--repo", "o/r", "--briefs-dir", "d", "--roster-ref", "a",
                                                    "--roster-ref", "b", "pr", "1"]):
        c(parse_cli(argv), f"usage {argv} is rejected")
    c("Carry: <GROUP>|#<issue>|O<n>|dismissed: <reason>" in (ROOT / "dev/governance/rules/finding-propagation.md").read_text(),
      "the rule does not state the marker")
    # items
    got = flagged("## Forward-carry\n\n<!--\n- hidden finding\n-->\n")
    c(got == [], f"HTML comments dropped: the inner line of a multi-line comment is still read: {got}")
    c(flagged("## Forward-carry\n\n```\n- fenced\n```\n") == [], "fenced code not dropped")
    c([i["text"] for i in its("## Friction\n\nfixer.md: cost: a\nx.md: stale: b\n")] == ["fixer.md: cost: a", "x.md: stale: b"],
      "friction id lines do not start items")
    c(flagged("## Friction\n\nnone\n") == [] and flagged("## Forward-carry\n\nn/a: docs only\n") == [], "none is a finding")
    c(len(flagged("## Forward-carry\n\n- anything\n")) == 1, "Forward-carry item not a finding")
    got = flagged("## Summary\n\nCarry 1: not done in this pull request.\n")
    c(got == [], f"elsewhere only LEAD heading/first words make a finding, but an owed-carry item is one too: {got}")
    for w in ("out of scope", "residual", "distinct finding", "follow-up"):
        c(len(flagged(f"## Summary\n\n- {w}: x\n")) == 1, f"LEAD {w}")
    for h in ("Findings", "Friction", "Block", "Residuals", "Follow-ups"):
        c(len(flagged(merged(f"## {h}\n\n- this is minor\n"), True)) == 1, f"findings section {h}")
    c(flagged(blocked("## Summary\n\n- non-blocking: x\n"), True) != [] and
      flagged(blocked("## Evidence\n\n- this is minor\n"), True) == [], "blocked sections")
    c(flagged(merged("## Summary\n\n- this is minor\n"), True) == [], "structural section reads words")
    c(flagged(merged("## Summary\n\n- x leaks. Carry: R10-A-B\n"), True) != [], "Carry: marker in structural section")
    c(flagged("## Forward-carry\n\n- bus: x\n- RESULT y\n- \U0001f916 Generated\n") == [], "trailers are findings")
    got = its("## Summary\n\nFollow-ups:\n\n- a\n- b\n")
    c([i["flagged"] for i in got] == [False, True, True], "lead paragraph")
    # destinations
    d = D(grp("R10-LIVE-A"), grp("R10-PR-A"), grp("R10-NEXT-A", after=["R10-PR-A"]), grp("R10-DONE-A", "done"),
          grp("R10-SINK-A", files=[]), pr_group="R10-PR-A")
    c(d.check("R10-LIVE-A")[0] and not d.check("R10-SINK-A")[0] and not d.check("R10-DONE-A")[0], "group rule")
    c("R10-NEXT-A" in d.check("R10-DONE-A")[1], "refusal does not list after-edged groups")
    with tempfile.TemporaryDirectory() as td:
        repo = make_repo(td, round_groups=[grp("R10-ROUND-A")])
        ld, out = quiet(M.load_dests, repo)
        c("R10-MAIN-A" in ld.groups and "stale tree:" in out and "lacks origin/main" in out, "stale tree read")
        c(ld.check("R10-ROUND-A") == (True, f"R10-ROUND-A resolved on {RREF}"), "round branch resolution")
        ex, _ = quiet(M.load_dests, repo, "origin/main")
        got = ex.check("R10-ROUND-A")
        c(not got[0], f"round branch is read only with no --roster-ref, yet with --roster-ref origin/main: {got}")
    with tempfile.TemporaryDirectory() as td:
        ld, _ = quiet(M.load_dests, make_repo(td, main=False))
        c("R10-TREE-A" in ld.groups, "no origin/main keeps tree")
    st = D(grp("R10-LIVE-A", issues=[5]), carry=[6], issue_state=lambda n: "closed")
    c(not st.check("#5")[0] and not st.check("#6")[0] and not st.check("#7")[0], "closed issue accepted")
    with tempfile.TemporaryDirectory() as td:
        Path(td, "O3-x-123.md").write_text("b")
        ob = D(briefs_dir=td)
        c(ob.check("O3")[0] and ob.check("O3-x-123")[0] and not ob.check("O4")[0] and ob.check("#123")[0], "O-brief")
    c("UNVERIFIED" in D().check("O9")[1], "no briefs dir")
    probs, notes = M.fold_problems("Closes #7\n", lambda n: "Fold (a): x\n")
    c(len(probs) == 1 and "(a)" in probs[0], "fold letter")
    c(M.fold_problems("Closes #7\n", lambda n: None)[1] != [], "unfetchable note")
    got = d.check("dismissed:a bug")
    c(got[0], f"a two-word dismissal reason `a bug` is refused: {got[1]}")
    c(not d.check("dismissed:x")[0] and d.check("dismissed(R10-DONE-A):not a defect")[0], "dismissed rules")
    item = "## Forward-carry\n\n- leak\n"
    iid = its(item)[0]["id"]
    res = M.audit(item + f"\n## Other\n\nCarry: R10-LIVE-A (item {iid})\n", [], d)
    c(res["rows"][0]["status"] == "routed", "reference routing")
    res = M.audit(item + f"\n## Other\n\nUNROUTED body item {iid} Carry: R10-LIVE-A\n", [], d)
    c(res["rows"][0]["status"] == "unrouted", "quoted refusal routes")
    res = M.audit(item + f"\n## Other\n\nCarry: R10-NOPE-A (item {iid})\nCarry: R10-LIVE-A (item {iid}, supersedes R10-NOPE-A)\n",
                  [], d)
    got = res["rows"][0]["status"]
    c(got == "bad", f"every marker's destination must hold, but a superseded bad one need not: status {got}")
    c(M.carry_dests("say `Carry: R10-LIVE-A`") == [], "code span marker")
    # sweep and roster
    c("roster_lib.reader_ref" in inspect.getsource(M.sweep_ref), "sweep ref")
    for n in ("roster_sync.py", "roster_edit.py"):
        c("orphaned(" in (ROOT / "tools/audit/seat" / n).read_text(), f"orphaned not asked in {n}")
    c(M.ledger_unrouted("FINDING: a\nLESSON: b Carry: #1\nOWED: c\n") == ["LEDGER-UNROUTED l1: 'FINDING: a'"], "ledger")
    got = drift({"R10-A-B": {"brief": "long brief"}}, {})
    c(any("brief" in x for x in got), f"a brief the first roster holds and the second lacks is not reported: {got}")
    out = M.roster_report({"groups": [grp("R10-REF-A", "refused", carry=["x"])]}, {}, None)
    c(out == [], f"pending carries are reported on done or absorbed groups only, yet a refused group gives {out}")
    r, o = run_check("Closes #7\n\n## Forward-carry\n\n- leak. Carry: dismissed: not a defect\n", {"7": "Fold (a): x\n"})
    c(r == 0, f"EXIT 0 when every finding item is routed, yet rc {r} with 1 routed and an unanswered fold")
    c("CARRY-AUDIT:" in o and "1 routed" in o, "summary line")
    r, o = quiet(M.main, ["--self-test"])
    c(r == 0 and re.search(r"carry_audit self-test: \d+ checks, 0 failed", o), "self-test line")
    return c.done()


def drift(first, later):
    saved = R.show_roster
    data = {"a": first, "b": later}
    R.show_roster = lambda repo, ref, path=None: {"groups": [dict(g, group=n) for n, g in data[ref].items()]}
    try:
        return M.roster_drift(ROOT, ["a", "b"])
    finally:
        R.show_roster = saved


def run_check(body, folds):
    saved = M.load_dests
    M.load_dests = lambda *a, **k: D()
    try:
        with tempfile.TemporaryDirectory() as td:
            Path(td, "b.md").write_text(body)
            Path(td, "f.json").write_text(json.dumps(folds))
            return quiet(M.main, ["check", "--body", str(Path(td, "b.md")), "--issue-folds-file", str(Path(td, "f.json"))])
    finally:
        M.load_dests = saved


@reg("51ac6798e1")
def c_noqa_import():
    c = Claims()
    c(hasattr(R, "round_ref") and hasattr(R, "roster_path") and hasattr(R, "DONE_STAGES"), "roster_lib names")
    body = SRC.split("# --------------------------------------------------------------- self-test")[0]
    c("wave-r" not in body.split('"""', 2)[2], "carry_audit names a roster file itself")
    c(not re.search(r'==\s*"done"|in \("done"', body), "carry_audit decides done itself")
    return c.done()


@reg("1d052ca7fa", truth="frictionEntries also opens on `*<id>:` (e.g. `*.py: unclear: x`); FRICTION_OPENS does not, so "
     "such a line folds into the item above")
def c_friction_opens():
    c = Claims()
    mjs = (ROOT / "tools/policy/policy_lint.mjs").read_text()
    fid = re.search(r"const FRICTION_ID = '(.*)'", mjs).group(1)
    near = re.search(r"const FRICTION_NEAR_MISS_RE = new RegExp\(`(.*)`\)", mjs).group(1)
    near = near.replace("\\\\", "\\").replace("\\`", "`").replace("${FRICTION_ID}", fid)
    for ln in ("- a", "a.md: x", "`a.md`: cost: y"):
        c(len(its(f"## Friction\n\nfirst.md: cost: z\n  {ln}\n")) == 2, f"indented {ln!r} folded")
    c(len(its("## Friction\n\nx.md: cost: z\n  Carry: #1\n")) == 1, "Carry: line opened an entry")
    ln = "*.py: unclear: leaks"
    c(bool(re.match(near, ln)), "mjs does not open on the probe")
    n = len(its(f"## Friction\n\nfirst.md: cost: z Carry: #1\n  {ln}\n"))
    c(n == 2, f"a line frictionEntries opens an entry on ({ln!r}) opens {n - 1} extra item here, not 1")
    return c.done()


@reg("e61a35b896")
def c_none():
    c = Claims()
    for t in ("none", "`none`", "n/a: docs", "N/A"):
        c(bool(M.NONE_ITEM.match(t)), f"{t} not none")
    for t in ("none -- recorded rather than propagated", "none, but x leaks"):
        c(not M.NONE_ITEM.match(t), f"{t} read as none")
    tpl = (ROOT / ".github/PULL_REQUEST_TEMPLATE.md").read_text()
    c("`none`" in tpl and "n/a: <reason>" in tpl, "template lacks none / n/a")
    return c.done()


@reg("ee9aa8dbe2")
def c_trailer():
    c = Claims()
    for t in ("\U0001f916 Generated with x", "Co-Authored-By: x", "bus: x", "bus-nonce: 1", "Round: 2", "RESULT: ok",
              "RESULT x=1"):
        for doc, v in ((f"## Forward-carry\n\n- {t}\n", False), (f"## Forward-carry\n\n{t}\n", False),
                       (blocked(f"## Findings\n\n{t} non-blocking\n" if t != "Round: 2" else f"## Findings\n\n{t}\n"), True)):
            c(flagged(doc, v) == [], f"{t!r} flagged")
    return c.done()


@reg("3c177e7437")
def c_structural():
    c = Claims()
    for doc in (blocked("## Evidence\n\n- CI is not blocking, deferred\n"), merged("## Evidence\n\n- x is minor\n"),
                merged("## Verified\n\n- the check is not blocking; deferred\n")):
        c(flagged(doc, True) == [], f"words read in {doc!r}")
    c(why(merged("## Verified\n\n- follow-up: x\n"), True) == ["lead"], "LEAD")
    c(why(merged("## Verified\n\nFollow-ups:\n\n- x\n"), True) == ["under lead"], "under lead")
    c(why(merged("## Verified\n\n- x Carry: #1\n"), True) == ["carry"], "carry")
    c(why(merged("## Findings\n\n- minor x\n"), True) == ["non-blocking"], "findings section is read by words")
    return c.done()


@reg("3125649b6f")
def c_findings_heading():
    c = Claims()
    h = "Body (steps 7, 10, non-blocking note 1)"
    c(not M.FINDINGS_HEADING.match(h) and M.NONBLOCK.search(h), "Body heading is a findings heading")
    c(flagged(merged(f"## {h}\n\n- this is minor\n"), True) == [], "Body section read by words")
    c(flagged(merged("## The block\n\n- this is minor\n"), True) != [], "block heading not a findings section")
    c(flagged(merged("## Not a block\n\n- this is minor\n"), True) == [] or M.FINDINGS_HEADING.match("Not a block"),
      "NONBLOCK block heading counted as block")
    c(M.FINDINGS_HEADING.match("Findings") and not M.FINDINGS_HEADING.match("My findings"), "not opening-anchored")
    return c.done()


@reg("82ee20d0d3")
def c_approval():
    c = Claims()
    for a in ("An approving review is owed at merge.", "An approving review is needed before the merge."):
        c(not M.NONBLOCK.search(M.freed(a + " This review does not block on it.")), f"merge condition read: {a}")
    two = "An approving review is needed at merge. This is not a block. Not a block."
    c(M.freed(two).count("block") == 1, "more than one bare sentence freed")
    c("does not block" in M.freed("x is wrong. This does not block."), "bare sentence alone freed")
    return c.done()


@reg("09dec84b23")
def c_nothing():
    c = Claims()
    c(not M.NONBLOCK.search(M.freed("nothing is deferred or owed")), "negated deferral read")
    c(flagged(blocked("## Findings\n\n- nothing is deferred or owed.\n"), True) == [], "flagged")
    return c.done()


@reg("b688360ed6", truth="NONBLOCK is not read in `## Evidence` or in a merge verdict's non-findings sections, and not "
     "inside an approval condition or a negated deferral")
def c_words():
    c = Claims()
    c(why("## Summary\n\n- follow-up: x\n") == ["lead"] and why("## Follow-up work\n\n- x\n") == ["section"], "LEAD")
    c(flagged(blocked("## Block\n\n- x breaks, but this one is non-blocking\n"), True) != [], "let through")
    c(flagged(blocked("## Block\n\n- x breaks\n"), True) == [], "block item read as note")
    got = flagged(merged("## Summary\n\n- this one is non-blocking\n"), True)
    c(got != [], "NONBLOCK flags a verdict item wherever it says so, yet a merge verdict's ## Summary item is not flagged")
    return c.done()


@reg("563c4d46d2", truth="NOTE_HEADING is not consulted in a blocked verdict, nor in a merge verdict section that does "
     "not also open with a findings word")
def c_note_heading():
    c = Claims()
    for doc in (merged("## Open residuals\n\n- the widget leaks\n"), blocked("## Residuals\n\n- the widget leaks\n")):
        h = re.search(r"## (.*)", doc).group(1)
        c(bool(M.NOTE_HEADING.search(h)), "heading not NOTE_HEADING")
        c(flagged(doc, True) != [], f"item under note heading {h!r} of {doc[12:19].strip()} verdict is no note")
    return c.done()


@reg("3e5750f96f")
def c_owed():
    c = Claims()
    t = "Carry 1: **not done in this pull request.**"
    c(why(f"## Summary\n\n{t}\n") == ["owed carry"], "not read outside carry sections")
    c(why(f"## Forward-carry\n\n{t}\n") == ["section"], "carry section")
    c(flagged(f'## Summary\n\nA body saying "{t}" is read.\n') == [], "quoted phrase read")
    c(flagged(f"## Summary\n\nA body saying `{t}` is read.\n") == [], "code span read")
    return c.done()


@reg("afac7340d4")
def c_quoted():
    c = Claims()
    c(M.carry_dests('a 5" Carry: #1 and 6" pipe') == ["#1"], '5" opened a phrase')
    c(M.carry_dests('the "x Carry: #1 "y') == ["#1"], "quote closing before a word closed a phrase")
    c(M.carry_dests('the "Carry: #1" example') == [], "quoted phrase read")
    return c.done()


@reg("6fa49c5d91")
def c_link():
    got = M.carry_dests("Carry: [#100](https://x)")
    assert got == ["#100"], got
    return str(got)


@reg("774cc3a4ec")
def c_supersedes():
    d = D(grp("R10-LIVE-A"))
    base = "## Forward-carry\n\n- one. Carry: R10-OLD-A\n- two. Carry: R10-OLD-A\n"
    one = its(base)[0]["id"]
    rows = M.audit(base + f"\n## Other\n\nCarry: R10-LIVE-A (item {one}, supersedes R10-OLD-A)\n", [], d)["rows"]
    got = [r["status"] for r in rows]
    assert got == ["routed", "bad"], got
    return str(got)


@reg("1eae7a60da")
def c_code_span():
    c = Claims()
    c(M.carry_dests("``a ` Carry: #1 ``") == [], "shorter run closed the span")
    c(M.carry_dests("`a `` Carry: #1 `") == [], "longer run closed the span")
    c(M.carry_dests("`a\nCarry: #1`") == [], "span across lines")
    c(M.carry_dests("`a``\nCarry: #1") == ["#1"], "unmatched run opened a span")
    return c.done()


@reg("af50807543")
def c_group_tok():
    c = Claims()
    c(bool(re.fullmatch(R.GROUP_NAME, "O7-same-sha")), "O-brief lacks group shape")
    c(M.BRIEF_TOK.match("O7-same-sha") and not M.GROUP_TOK.match("O7-same-sha"), "read as group")
    c(M.GROUP_TOK.match("R10-LIVE-a") and R.GROUP_NAME in M.GROUP_TOK.pattern, "group shape not roster_lib's")
    return c.done()


for h in ("aff50f5c7d", "6809dbe709", "8cfe6cfd19", "3e39b41942"):
    noclaim(h, "section banner")
for h in ("15a3a78101", "c1d4c39146", "e37005b400", "a5e12c5a4b"):
    noclaim(h, "mutation-site tag")


@reg("b8b7c43fc1")
def c_freed():
    c = Claims()
    t = "An approving review is needed at merge; not a block; keep minor."
    c(M.freed(t) == " keep minor.", f"freed -> {M.freed(t)!r}")
    c(M.freed("An approving review is needed at merge. keep.") == " keep.", "approval alone")
    c(M.freed("a. nothing remains deferred; b.") == "a.  ; b.", f"nothing -> {M.freed('a. nothing remains deferred; b.')!r}")
    return c.done()


@reg("98cc986b49")
def c_one_after():
    got = M.freed("An approving review is needed at merge. x. Not a block.")
    assert "Not a block" in got, got
    got2 = M.freed("An approving review is needed at merge. Not a block. Not a block.")
    assert got2.count("Not a block") == 1, got2
    return repr(got)


@reg("67f3858677")
def c_deferred():
    c = Claims()
    for h, want in (("Verified", False), ("Summary", False), ("Findings", True), ("The block", True)):
        got = flagged(blocked(f"## {h}\n\n- the run is deferred\n"), True) != []
        c(got == want, f"{h}: {got}")
    c(M.nonblock_words("minor", False) and not M.nonblock_words("deferred", False)
      and M.nonblock_words("deferred", True), "nonblock_words")
    return c.done()


@reg("5ff08b0312")
def c_items():
    got = its("## Forward-carry\n\n- a\n\n## Notes\n\nplain\n\n- b\n")
    assert [i["text"] for i in got] == ["- a", "plain", "- b"], got
    assert [i["flagged"] for i in got] == [True, False, False], got
    assert all({"id", "section", "text", "flagged"} <= set(i) for i in got)
    return f"{len(got)} items, 1 flagged"


@reg("9aba63ea19", truth="tests/doc_claims.py reads ``` fences only (no ~~~); items() also toggles on ~~~ and on "
     "either marker at any indent")
def c_fence():
    dc = (ROOT / "tests/doc_claims.py").read_text()
    handled = [ln.strip() for ln in dc.splitlines() if ("startswith(" in ln or "_FENCE = re.compile" in ln) and "```" in ln]
    assert handled, "no fence reader in doc_claims"
    assert flagged("## Forward-carry\n\n~~~\n- x\n~~~\n") == []
    assert any("~~~" in ln for ln in handled), f"doc_claims fence readers have no ~~~: {handled[:3]}"
    return "same fences"


@reg("5f7ab6a75e")
def c_indented_marker():
    got = its("## S\n\npara\n\n  Carry: #1\n")
    assert [i["text"] for i in got] == ["para\n  Carry: #1"], got
    assert len(its("## S\n\npara\n\n  more\n")) == 2
    assert len(its("## S\n\npara\n\nCarry: #1\n")) == 2
    return "indented marker joins the paragraph"


@reg("adccc581bf")
def c_bullet_blank():
    got = [i["text"] for i in its("## S\n\n- a\n\nplain\n")]
    assert got == ["- a", "plain"], got
    assert len(its("## S\n\n- a\n\n  more\n")) == 1
    return str(got)


@reg("c8a248c6a3")
def c_blocked_read():
    body = "x y blocked\n\n## S\n\n- this is minor\n"
    assert flagged(body) == []
    assert flagged("x y blocked\n\n## Findings\n\n- follow-up x\n") == flagged("## Findings\n\n- follow-up x\n")
    return "no effect on a body"


@reg("40196d7119")
def c_lead_end():
    got = [i["flagged"] for i in its("## S\n\nFollow-ups:\n\n- a\n\nplain\n\n- b\n")]
    assert got == [False, True, False, False], got
    got2 = [i["flagged"] for i in its("## S\n\nFollow-ups:\n\n## T\n\n- a\n")]
    assert got2[-1] is False, got2
    return str(got)


@reg("26933ea579")
def c_reset():
    got = why("## S\n\nFollow-ups:\n\n- a\n\n| t |\n")
    assert got == ["under lead"], got
    return str(got)


@reg("64db8d7844", truth="only BLOCK_HEADING sections suppress every other route; in another section of a blocked verdict "
     "an item led by a LEAD word such as `observation` is still flagged a note")
def c_block_sec():
    c = Claims()
    c(flagged(blocked("## The block\n\n- observation: the widget leaks\n"), True) == [], "block heading")
    c(flagged(blocked("## Owed\n\n- the widget leaks\n"), True) == [], "heading note in blocked")
    c(flagged(blocked("## The block\n\n- not a block: x\n"), True) != [], "not the block")
    got = why(blocked("## Findings\n\n- observation: the widget leaks\n"), True)
    c(got == [], f"a blocked verdict's section makes a note of an item not saying it is not the block: why={got}")
    return c.done()


@reg("84272d0949")
def c_lead():
    got = its("## S\n\nFollow-ups:\n\n- a\n")
    assert got[0]["lead"] and not got[0]["flagged"] and got[1]["flagged"], got
    return "lead is not an item; its bullet is"


@reg("238c61098a")
def c_owed_fn():
    t = "Carry 2 still open"
    got = [M.owed_carry(x) for x in (t, f"`{t}`", f'"{t}"', f"\u201c{t}\u201d")]
    assert got == [True, False, False, False], got
    return str(got)


@reg("fcd6fd2897")
def c_shaped():
    got = [M.marker_shaped(f"Carry: {x}") for x in ("R10-A-B", "#5", "O7", "dismissed: a b", "[#5](u)", "the marker", "")]
    assert got == [True] * 5 + [False, False], got
    return str(got)


@reg("86331db735")
def c_segments():
    got = M.carry_segments("x Carry: #1 y Carry: #2\nz")
    assert got == ["Carry: #1 y ", "Carry: #2"], got
    assert M.carry_segments('`Carry: #1` "Carry: #2"') == []
    assert M.carry_segments("Carry: word Carry: #2", shaped=True) == ["Carry: #2"]
    return str(got)


@reg("6b47be2b55")
def c_quote_in_span():
    got = M.carry_dests('`"` Carry: #1 "')
    assert got == ["#1"], got
    return str(got)


@reg("42349a2b8d")
def c_next_marker():
    got = [M.carry_dests(t) for t in ("`Carry: #1` Carry: #2", '"Carry: #1" Carry: #2')]
    assert got == [["#2"], ["#2"]], got
    return str(got)


@reg("29dc80ec3c")
def c_refs():
    a, b = "0123abcd", "89abcdef"
    got = M.carry_refs(f"see (item {b}) Carry: #1 (item {a})\nCarry: #2 (item {a}, supersedes #3)")
    assert got == (["#1", "#2"], {a: ["#1", "#2"]}, {a: [("#3", ["#2"])]}), got
    return str(got)


@reg("ec1d670334")
def c_dests():
    got = M.carry_dests("Carry: #1\nCarry: R10-A-B, O7")
    assert got == ["#1", "R10-A-B", "O7"] and M.carry_dests("nothing") == [], got
    return str(got)


@reg("42b8a82ca7", [], "the name seg_dests(seg) and the `Carry:` comment on it say it")
def c_seg():
    got = M.seg_dests("Carry: #1 and O7")
    assert got == ["#1", "O7"], got
    return str(got)


@reg("57a5cc5aa3")
def c_pointer():
    got = M.seg_dests("Carry: R10-A-B | dismissed: not a defect")
    assert got == ["dismissed(R10-A-B):not a defect"], got
    return str(got)


@reg("eebb1607e2")
def c_prose():
    got = M.seg_dests("Carry: #1 then #2")
    assert got == ["#1"], got
    return str(got)


@reg("8b59518d74")
def c_dests_cls():
    c = Claims()
    d = D(grp("R10-LIVE-A", issues=[1]), carry=[2], round_roster=("ref", {"groups": [grp("R10-NEW-A")]}),
          issue_state=lambda n: "closed")
    c(d.check("R10-LIVE-A")[0] and d.owns(1) and d.owns(2), "groups and issues")
    c(d.check("R10-NEW-A") == (True, "R10-NEW-A resolved on ref"), "round group")
    c(d.check("#2") == (False, "#2 is closed"), "issue state")
    c("handoff/audit-r<N>-roster" in (ROOT / "dev/governance/rules/finding-propagation.md").read_text(), "rule")
    return c.done()


@reg("2c2cb5ceff")
def c_pr_group():
    d = D(grp("R10-PR-A"), grp("R10-NEXT-A", after=["R10-PR-A"]), grp("R10-END-A", "done", after=["R10-PR-A"]),
          grp("R10-X-A"), pr_group="R10-PR-A")
    got = d.consumers()
    assert got == "R10-NEXT-A (live, after R10-PR-A)", got
    return got


@reg("d580c5b440")
def c_receiving():
    d = D(grp("R10-CO-A", "carries-open", issues=[1, 2]), grp("R10-LIVE-A", issues=[3]), carry=[2])
    got = [d.check(f"#{n}")[0] for n in (1, 2, 3)]
    assert got == [False, True, True], got
    with tempfile.TemporaryDirectory() as td:
        Path(td, "O1-x-123.md").write_text("b")
        assert D(grp("R10-CO-A", "carries-open", issues=[123]), briefs_dir=td).check("#123")[0]
    return str(got)


@reg("569e84a224")
def c_obrief_owns():
    with tempfile.TemporaryDirectory() as td:
        Path(td, "O1-a-2331-2353.md").write_text("b")
        d = D(briefs_dir=td)
        got = [d.owns(n) for n in (2331, 2353, 2354)]
    assert got == [True, True, False], got
    return str(got)


@reg("0bac81f180")
def c_state():
    seen = []
    d = D(carry=[1], issue_state=lambda n: seen.append(n))
    assert d.check("#1") == (True, "") and seen == [1], seen
    return "called with n; None accepted"


@reg("da65253473")
def c_owns():
    d = D(grp("R10-LIVE-A", issues=[1]), grp("R10-D-A", "done", issues=[2]), carry=[3])
    got = [d.owns(n) for n in (1, 2, 3)]
    assert got == [True, False, True], got
    saved = M.gh_json
    M.gh_json = lambda *a, **k: [{"number": 1}, {"number": 2}]
    try:
        assert M.unowned_issues("o/r", d) == [(2, "")]
    finally:
        M.gh_json = saved
    assert "dests.owns" in inspect.getsource(M.orphaned)
    return str(got)


@reg("2941ab24db", [], "signature check(tok) -> tuple[bool, str] says it")
def c_check():
    got = D().check("#1")
    assert got[0] is False and isinstance(got[1], str), got
    return str(got)[:80]


@reg("1e513d54e8")
def c_owner_is_group():
    d = D(grp("R10-CO-A", "carries-open", issues=[1, 2]), carry=[2])
    assert d.owned[1] == "R10-CO-A" and d.check("#2")[0]
    got = d.check("#1")[1]
    assert "roster owner R10-CO-A (resume.stage carries-open)" in got, got
    return got[:80]


@reg("4ec741a777", ["C3"], "the body is `return roster_lib.carry_receivable(group)` under the name live")
def c_live():
    for g in (grp("a"), grp("b", "done"), grp("c", files=[]), grp("d", "carries-open")):
        assert M.Dests.live(g) == R.carry_receivable(g)
    return "same as carry_receivable"


@reg("b22c050739")
def c_consumers():
    d = D(grp("R10-PR-A"), grp("R10-N-A", after=["R10-PR-A"]), grp("R10-D-A", "done", after=["R10-PR-A"]),
          pr_group="R10-PR-A")
    assert d.consumers().startswith("R10-N-A (") and "R10-D-A" not in d.consumers()
    assert d.consumers() in d.check("R10-D-A")[1]
    return d.consumers()


@reg("9547ba1b42")
def c_pr_group_of():
    d = D(grp("R10-X-A"), grp("R10-Y-pr"))
    got = [M.pr_group_of(d, b) for b in ("fix/r10-x-a", "fix/r10-x-a-pr", "fix/r10-y-pr", "fix/none")]
    assert got == ["R10-X-A", "R10-X-A", "R10-Y-pr", None], got
    return str(got)


@reg("90049ea8d4", ["C3"], "the comprehension over `issues` and `fixes` filtered by isinstance int says it")
def c_issue_numbers():
    got = M.issue_numbers({"issues": [1, "x"], "fixes": [2]})
    assert got == [1, 2], got
    return str(got)


@reg("188aa01e24")
def c_orphaned():
    g = grp("R10-G-A", issues=[1, 2, 3, 4])
    done = grp("R10-G-A", "done", issues=[1, 2, 3, 4])
    d = D(done, grp("R10-L-A", issues=[1]), issue_state={2: "open", 3: "closed"}.get)
    got = M.orphaned(d, g)
    assert got == [2, 4], got
    assert M.orphaned(D(done), g) == [1, 2, 3, 4]
    return str(got)


@reg("b657c82db0")
def c_carry_issues():
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        git(repo, "init", "-q")
        commit(repo, [], carries=[5])
        Path(repo, "dev/programme/carries/carry-9.json").write_text('{"issue": 7}')
        got = (M.carry_issues(repo), M.carry_issues(repo, "HEAD"))
    assert got == ({5, 7}, {5}), got
    lint = (ROOT / "tools/policy/brief_lint.mjs").read_text()
    assert "CARRY_FILE_RE" in lint and "but the filename says" in lint
    return str(got)


@reg("66b15dd331")
def c_stale():
    c = Claims()
    with tempfile.TemporaryDirectory() as td:
        repo = make_repo(td)
        ld, _ = quiet(M.load_dests, repo)
        c("R10-MAIN-A" in ld.groups, "behind checkout")
        git(repo, "checkout", "-q", "-B", "w", "origin/main")
        commit(repo, [grp("R10-NEW-A")])
        ld, _ = quiet(M.load_dests, repo)
        c("R10-NEW-A" in ld.groups, "containing checkout lost its tree")
    with tempfile.TemporaryDirectory() as td:
        repo = make_repo(td, main=False)
        rc = R.git_in(str(repo))(["merge-base", "--is-ancestor", "origin/main", "HEAD"])[0]
        c(rc == 128, f"rc {rc}")
        c("R10-TREE-A" in quiet(M.load_dests, repo)[0].groups, "no origin/main")
    with tempfile.TemporaryDirectory() as td:
        src = make_repo(Path(td))
        git(src, "branch", "old", "HEAD")
        git(src, "branch", "new", "origin/main")
        dst = Path(td, "shallow")
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--no-single-branch", "--branch", "old",
                        "file://" + str(src), str(dst)], check=True, capture_output=True)
        git(dst, "update-ref", "refs/remotes/origin/main", "refs/remotes/origin/new")
        c("R10-TREE-A" in quiet(M.load_dests, dst)[0].groups, "shallow clone lost its tree")
    return c.done()


@reg("33736d5cce")
def c_round():
    c = Claims()
    with tempfile.TemporaryDirectory() as td:
        repo = make_repo(td, round_groups=[grp("R10-ROUND-A")])
        for ref in (None, "origin/main"):
            c(quiet(M.load_dests, repo, ref)[0].check("R10-ROUND-A")[0], f"round not read with ref {ref}")
        ld = quiet(M.load_dests, repo, RREF)[0]
        c(ld.round_ref is None and "R10-ROUND-A" in ld.groups, "round ref read twice")
    with tempfile.TemporaryDirectory() as td:
        c(quiet(M.load_dests, make_repo(td))[0].round_ref is None, "missing branch not skipped")
    return c.done()


@reg("22f3dece77")
def c_extra():
    with tempfile.TemporaryDirectory() as td:
        repo = make_repo(td)
        git(repo, "checkout", "-q", "-B", "pr")
        commit(repo, [grp("R10-TREE-A")], carries=[42])
        git(repo, "checkout", "-q", "--detach", "origin/main")
        a = quiet(M.load_dests, repo, extra_ref="pr")[0].owns(42)
        b = quiet(M.load_dests, repo)[0].owns(42)
        n = quiet(M.load_dests, repo, extra_ref="nosuch")[0].owned
    assert (a, b, n) == (True, False, {}), (a, b, n)
    return "extra ref adds #42; bad ref adds nothing"


@reg("00b5e12a22")
def c_rows():
    body = "## Forward-carry\n\n- x Carry: #1\n\n## O\n\nCarry: #2 (item 0123abcd)\n"
    comments = [{"id": 9, "body": blocked("## Findings\n\n- minor y\n")}, {"id": 10, "body": "## Forward-carry\n\n- no\n"}]
    rows, refs, _ = M.finding_rows(body, comments)
    assert [(r["where"], r["dests"]) for r in rows] == [("body", ["#1"]), ("review 9", [])], rows
    assert refs == {"0123abcd": ["#2"]}, refs
    return "2 rows, 1 reference"


@reg("5a4bb22ad1")
def c_audit():
    d = D(grp("R10-LIVE-A"))
    got = [r["status"] for r in M.audit("## Forward-carry\n\n- a Carry: R10-LIVE-A\n- b\n- c Carry: R10-NO-A\n", [], d)["rows"]]
    assert got == ["routed", "unrouted", "bad"], got
    return str(got)


@reg("0bc97f833e")
def c_super_rule():
    c = Claims()
    d = D(grp("R10-LIVE-A"), grp("R10-L2-A"))
    base = "## Forward-carry\n\n- a Carry: R10-NO-A\n- b Carry: R10-NO-A\n- c Carry: R10-L2-A\n"
    ids = [i["id"] for i in its(base)]
    res = M.audit(base + f"\n## O\n\nCarry: R10-LIVE-A (item {ids[0]}, supersedes R10-NO-A)\n"
                  f"Carry: R10-LIVE-A (item {ids[2]}, supersedes R10-L2-A)\n", [], d)
    r = res["rows"]
    c([x["status"] for x in r] == ["routed", "bad", "bad"], f"{[x['status'] for x in r]}")
    c("R10-L2-A" in r[2]["dests"], "live routing undone")
    c("NOTE" in quiet(M.report, res)[1] and "superseded" in quiet(M.report, res)[1], "not printed")
    return c.done()


@reg("f76b21eab8")
def c_group_text():
    d = D(grp("R10-A-B", brief="B1", carry=["C1"]), round_roster=("r", {"groups": [grp("R10-A-B", brief="B2", carry=["C2"])]}))
    got = (M.group_text(d, "R10-A-B"), M.group_text(d, "R10-A-B", False))
    assert got == ("B1\nC1\nB2\nC2", "C1\nC2"), got
    return repr(got)


@reg("75e259cb68")
def c_own_group():
    d = D(grp("R10-X-A"), grp("R10-Y-A"))
    a = M.own_group(d, ["#5", "r10-x-a"])
    d.pr_group = "R10-Y-A"
    b = M.own_group(d, ["r10-x-a"])
    assert (a, b) == ("R10-X-A", "R10-Y-A") and M.own_group(D(), ["#5"]) is None, (a, b)
    return f"{a}, {b}"


@reg("eb3186a473")
def c_own_status():
    d = D(grp("R10-A-B", carry=["x"]), round_roster=("r", {"groups": [grp("R10-A-B", carry=["x", "y"])]}))
    got = [M.own_carry_status(d, "R10-A-B", f"Carry {i}: built") for i in (0, 1, 2)]
    assert got == [True, True, False], got
    return str(got)


@reg("aae5804ea6")
def c_norm_pr():
    assert [M.norm_pr(x) for x in ("34", "#34", "")] == ["#34", "#34", ""]
    for bad in ("PR 34", "##3", "x"):
        try:
            M.norm_pr(bad)
        except ValueError as e:
            assert "#<N>" in str(e), e
        else:
            raise AssertionError(f"{bad} accepted")
    return "3 spellings; 3 refused"


@reg("6ecc3982f9")
def c_landed():
    c = Claims()
    d = D(grp("R10-A-B", carry=["held"]), grp("R10-D-A", "done"), grp("R10-O-A", carry=["own0"]), carry=[1],
          pr_group="R10-O-A")
    body = "## Forward-carry\n\n- leak Carry: R10-A-B\n"
    got = M.landed(body, d)
    c(len(got) == 1 and set(got[0]) == {"group", "id", "text", "why"}, f"{got}")
    iid = got[0]["id"]
    for field, val, want in (("carry", [iid], 0), ("brief", iid, 0), ("carry", ["From #5"], 0), ("carry", ["topic-z"], 0),
                             ("brief", "From #5", 1), ("carry", ["From #55"], 1)):
        g = D(grp("R10-A-B", **{field: val}))
        n = len(M.landed(body, g, "#5 topic-z"))
        c(n == want, f"{field}={val}: {n}")
    c(M.landed("## Forward-carry\n\n- a Carry: R10-D-A\n", d)[0]["why"].startswith("bad destination"), "bad dest")
    c(M.landed("## Forward-carry\n\n- a Carry: #1\n- b Carry: O7\n- c Carry: dismissed: not real\n", d) == [], "no landing")
    st = []
    c(M.landed("## Forward-carry\n\n- Carry 0: built. Carry: R10-O-A\n", d, "", st) == [] and len(st) == 1, "status")
    for t in ("Carry 1: built.", "built."):
        c(len(M.landed(f"## Forward-carry\n\n- {t} Carry: R10-O-A\n", d)) == 1, f"own {t} did not land")
    return c.done()


@reg("04e02120e0")
def c_whole():
    body = "## Forward-carry\n\n- leak Carry: R10-A-B\n"
    got = [len(M.landed(body, D(grp("R10-A-B", **kw)), "#2558")) for kw in
           ({"carry": ["#25581"]}, {"brief": "cut from #2558"}, {"carry": ["from #2558."]})]
    assert got == [1, 1, 0], got
    return str(got)


@reg("4f38e93d96")
def c_land_ops():
    m = {"group": "R10-A-B", "id": "0123abcd", "text": "- it's", "why": "not in its brief or carries"}
    bad = dict(m, group="R10-C-D", why="bad destination: x")
    got = M.land_ops([m, dict(m), bad], "5", "t")
    assert got == ["append-carry R10-A-B 'From #5 (t), body item 0123abcd: it'\\''s (items 0123abcd)'"], got
    assert "append-carry" in (ROOT / "tools/audit/seat/roster_edit.py").read_text()
    return got[0]


@reg("4913dfb7d3")
def c_fold_line():
    for s in ("**Fold (e), added 2026-10-04 (owner)**: ask", "Fold (E): ask", "**Fold (e)**: ask", "**Fold (e):** ask",
              "Fold (e), note: ask"):
        m = M.FOLD_LINE.search(s)
        assert m and m.group(1).lower() == "e" and m.group(2) == "ask", (s, m and m.groups())
    return "5 spellings read"


@reg("98eaf4901d")
def c_closes():
    words = "close closes closed fix fixes fixed resolve resolves resolved".split()
    refs = ["https://github.com/o/r/issues/7", "o/r#7", "GH-7", "#7"]
    for w in words:
        for r in refs:
            assert M.CLOSES.findall(f"{w} {r}") == ["7"], (w, r)
    pre = (ROOT / "tools/pr/prepr.sh").read_text()
    jq = re.search(r'match\("(\\\\b\(\?:close.*?)"; "gi"\)', pre).group(1).replace("\\\\", "\\")
    assert jq.replace("([0-9]+)", r"(\d+)") == M.CLOSES.pattern, (jq, M.CLOSES.pattern)
    pf = (ROOT / "tools/pr/preflight.sh").read_text()
    assert "CLOSING_REF='(https?://[^ ]*/issues/|[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#|[Gg][Hh]-|#)[0-9]+'" in pf
    assert r"(close[sd]?|fix(e[sd])?|resolve[sd]?)" in pf
    return "36 forms; same pattern as INTENDED_JQ"


@reg("d83077aeb6")
def c_fold_answered():
    got = [M.fold_answered(x) for x in ("built", "Carry: #1", "dismissed: host load", "Carry:", "dismissed:", "done", "")]
    assert got == [True, True, True, False, False, False, False], got
    return str(got)
