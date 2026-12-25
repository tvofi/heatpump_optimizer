#!/usr/bin/env python3
"""The topic grammar: one owner for how a topic joins dispatch, return, PR and roster records.

    python3 tools/audit/seat/topic_grammar.py pr-topic <head>
    python3 tools/audit/seat/topic_grammar.py handoff-topics <head>...
    python3 tools/audit/seat/topic_grammar.py family-refs <topic> <kind>[,<kind>...] < ls-remote-text
    python3 tools/audit/seat/topic_grammar.py ref-topic <group-id>
    python3 tools/audit/seat/topic_grammar.py case-twins <ref> < ls-remote-text
    python3 tools/audit/seat/topic_grammar.py census < ls-remote-text
    python3 tools/audit/seat/topic_grammar.py topics < topic-list
    python3 tools/audit/seat/topic_grammar.py --self-test

The topic is the join key between the dispatch ref (`dispatch/fixer-<topic>`), the return refs
(`handoff/`, `handoff-wip/`, `handoff-body/<topic>`), the PR head (`fix/<topic>[-pr]`) and the roster
group. A split adds `-p<N>` partway through the work, so a join keyed on the exact string misses
(dev/audit/rca/topic-family.md). The rules:

  pr_topic    a PR head less `fix/` and one trailing `-pr`.
  handoff_topics  the `handoff/<t>` topics a PR head can carry, the first with a ref deciding:
              `fix/<t>-pr` is <t>-pr then <t> (a group whose own topic ends `-pr` returns under the
              first), `fix/<t>` is <t>, any other shape none. review_packet.py's handoff-not-applied
              and cloud_relay.sh's handoff arm both read it: the arm reading <t> alone left #3358
              behind handoff/r10-combi-tank-pr while the dispatch read refused it (R11-PRE-RELAY-REBUILD).
  family      the topic less one trailing `-p<N>` is the base; the family is the base plus every
              `<base>-p<N>`. A bare `-<N>` is never a member: R10-ROSTER-OPS-2, R10-STALE-PATHS-2
              and R10-TICK-DRIVERS-2 are distinct groups.
  family_refs the listed `refs/heads/<kind>/<member>` refs whose member FULL-matches the family,
              never by prefix (`r10-deeplink-census` is not `r10-deeplink`'s).
  group_of    the roster group of a topic: exact, then one `-p<N>`, then one `-<N>` off, behind a
              body check (moved unchanged from open_driver.resolve).
  owner_topic the group(s) a head answers for: the longest matching topic's alone (moved
              unchanged from roster_sync.matches).
  ref_topic   the one spelling of a ref name composed from a roster group id: lower case. Ids are
              mixed case; a ref written in the id's case beside one lower-cased differs only in case,
              which a case-insensitive file system (every local seat's) cannot hold as two refs: a
              fetch of all branches fails or flips one (R11-INSTR-ref-names). An id already lower
              case composes what it composed before.
  branch_topic / part_topic  a branch less one `handoff/` or `fix/` (a topic holds no slash), and
              a topic's part `<base>-p<N>`, never a second suffix on a topic that carries one.
  MERGE_SUBJECT  GitHub's merge-commit subject `Merge pull request #<n> from <owner>/<head>`: group 1
              the PR number, group 2 the head branch (slashes kept, `fix/<t>` reads through pr_topic).
              merge_train.py's blast-replay and round_metrics.py's merge rows both read it here, one
              definition, so the two readers cannot diverge (agreement.mjs reads a copy as unregistered).
  owes_pr     false only for a topic that fully matches a return family: an audit seat's
              (`audit-r<N>-find|reverify|verify|judge|gaps|catchup|plan`, with any tail), the exact
              `audit-r<N>-roster`, and a `prepr-r<N>-<x>` probe. `bus.sh orphans`, ledger.py's
              handoff_level and dev/audit/harnesses/r12_d14_gh_inputs.py read it here. A topic beside
              a family (`audit-r10-roster-land-2`, `audit-r11-register`) did head pull requests and owes one.
  attempt_base  a further attempt `<t>-r<N>` less its suffix. The base's pull request merging after the
              attempt's tip is no proof the attempt was delivered: `r11-carry-toolchain-r2` (#4083)
              landed by its own pull request 5 h after its base's merged.
  case_twins  the held refs a name collides with ignoring case, ancestors counted (`fix/a` against
              `Fix/b`); `resolve` reads a name in either case until the old spelling is archived,
              and refuses when origin holds it in two. `census` lists every colliding set on origin;
              it is a dry run, archiving is the orchestrator's.

`case-twins` prints each twin and exits 1 when there is one, 0 when the name is free to push.

`family-refs` prints `<sha> <ref>` per match, for the bash callers. `topics` prints `<topic>
<owes|returns> <attempt base or ->` per topic it reads, a whole list in one process.
"""
from __future__ import annotations

import re
import sys

PART = re.compile(r"(.+)-p\d+")
ATTEMPT = re.compile(r"(.+)-r\d+")
RETURNS = re.compile(r"(?:audit-r\d+-(?:(?:find|reverify|verify|judge|gaps|catchup|plan)(?:-.*)?|roster)|prepr-r\d+-.+)")
TOPIC = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")  # bus.sh topic_ok, cloud_dispatch.dispatch_ref
MERGE_SUBJECT = re.compile(r"^Merge pull request #(\d+) from [^/\s]+/(\S+)")


def ref_topic(group_id: str) -> str:
    """The topic a ref composed from `group_id` carries: the id in lower case, one spelling."""
    return str(group_id or "").lower()


def branch_topic(branch: str) -> str:
    """The topic a group's branch returns under: one leading `handoff/` or `fix/` off."""
    for pre in ("handoff/", "fix/"):
        if branch.startswith(pre):
            return branch[len(pre):]
    return branch


def part_topic(topic: str, part: int) -> str:
    """Part `part` of `topic`: `<base>-p<part>`, whatever part suffix the topic already carries."""
    return f"{base(topic)}-p{part}"


def held_refs(ls_remote_text: str) -> "list[str]":
    """The ref names of `git ls-remote` output, peeled `^{}` lines dropped."""
    return [f[1] for f in (ln.split() for ln in ls_remote_text.splitlines())
            if len(f) == 2 and not f[1].endswith("^{}")]


def case_twins(ref: str, held) -> "list[str]":
    """The held refs `ref` collides with on a case-insensitive file system: some path prefix the
    two share ignoring case is spelled differently (the name itself, or an ancestor directory)."""
    mine, out = ref.split("/"), []
    for h in held:
        for a, b in zip(mine, h.split("/")):
            if a.lower() != b.lower():
                break
            if a != b:  # mut:tgcase
                out.append(h)
                break
    return out


def resolve(ref: str, held) -> "tuple[str, str]":
    """(name, "") the name to read `ref` under: as held, in either case; ("", why) when origin
    holds it in two spellings, which only archiving one resolves."""
    same = sorted({h for h in held if h.lower() == ref.lower()})
    if len(same) > 1:  # mut:tgtwo
        return "", (f"{ref} is held on origin in {len(same)} spellings ({', '.join(same)}): archive all "
                    "but the lower-case one first (topic_grammar.py census)")
    return (same or [ref])[0], ""


def census(held) -> "list[list[str]]":
    """Every set of held names that collide ignoring case, at the shortest colliding prefix: one
    list per prefix, its distinct spellings each followed by the held refs under it."""
    spell: "dict[str, dict[str, list[str]]]" = {}
    for h in held:
        parts = h.split("/")
        for k in range(1, len(parts) + 1):
            spell.setdefault("/".join(parts[:k]).lower(), {}).setdefault("/".join(parts[:k]), []).append(h)
    hit = sorted(k for k, v in spell.items() if len(v) > 1)
    top = [k for k in hit if not any(k.startswith(p + "/") for p in hit)]
    return [[f"{sp}: {' '.join(refs)}" for sp, refs in sorted(spell[k].items())] for k in top]


def owes_pr(topic: str) -> bool:
    """False for a topic whose return is a state or seat ref, never a pull request."""
    return RETURNS.fullmatch(topic) is None


def attempt_base(topic: str) -> "str | None":
    """The topic `topic` is a further attempt at (one `-r<N>` off), None when it is no attempt."""
    m = ATTEMPT.fullmatch(topic)
    return m.group(1) if m else None


def pr_topic(head: str) -> str:
    t = head[len("fix/"):] if head.startswith("fix/") else head
    return t[:-len("-pr")] if t.endswith("-pr") else t


def handoff_topics(head: str) -> "list[str]":
    t = head[len("fix/"):] if head.startswith("fix/") else ""
    return [x for x in ([t, t[:-len("-pr")]] if t.endswith("-pr") else [t]) if x]


def base(topic: str) -> str:
    m = PART.fullmatch(topic)
    return m.group(1) if m else topic


def family(topic: str) -> "re.Pattern[str]":
    """The pattern a family member's name fully matches: the base, or `<base>-p<N>`."""
    return re.compile(re.escape(base(topic)) + r"(?:-p\d+)?")


def family_refs(topic: str, ls_remote_text: str, kinds) -> "list[tuple[str, str]]":
    """[(sha, ref)] of the `refs/heads/<kind>/<member>` lines whose member is in the family."""
    fam, out = family(topic), []
    for line in ls_remote_text.splitlines():
        f = line.split()
        if len(f) != 2:
            continue
        for k in kinds:
            pre = f"refs/heads/{k}/"
            if f[1].startswith(pre) and fam.fullmatch(f[1][len(pre):]):  # mut:tgprefix
                out.append((f[0], f[1]))
    return out


def names_group(body_head: str, group: str) -> bool:
    """`group` appears as a whole name in the text: not inside a longer one."""
    return re.search(r"(?<![A-Za-z0-9_-])%s(?![A-Za-z0-9_-])" % re.escape(group), body_head, re.I) is not None


def group_of(topic: str, groups, body_head: str, titles: "dict | None" = None) -> tuple:
    """(group, title) or (None, why). `groups` are the roster's group ids."""
    words = topic.replace("-", " ")
    t = (titles or {}).get(topic)
    if isinstance(t, dict) and t.get("group") and t.get("title"):
        return t["group"], t["title"]
    m = re.fullmatch(r"triage-s(\d+)-batch(\d+)", topic)
    if m:
        for g in (f"R10-TRIAGE-S{m.group(1)}", f"R10-TRIAGE-B{m.group(2)}"):
            if g in groups:
                return g, f"{g}: {words}"
        return None, "NEEDS-TITLE"
    up = topic.upper()
    if up in groups:  # exact match always wins
        return up, f"{up}: {words}"
    for rx in (r"-p(\d+)", r"-(\d+)"):  # (ii) one trailing -p<N>, then (iii) one trailing -<N>
        m = re.fullmatch(r"(.+)" + rx, topic)
        if m and m.group(1).upper() in groups and names_group(body_head, m.group(1).upper()):
            g = m.group(1).upper()
            return g, f"{g} (part {m.group(2)}): {words}"
    return None, "NEEDS-TITLE"


def owner_topic(name: str, topics: dict) -> list:
    """The group ids (`topics`: id -> topic) a normalized head answers for: the longest
    matching topic's alone, so `r10-stale-paths-2` is never also R10-STALE-PATHS's."""
    hits = [(len(t), gid) for gid, t in topics.items() if t and (name == t or name.startswith(t + "-"))]
    if not hits:
        return []
    longest = max(n for n, _ in hits)
    return [gid for n, gid in hits if n == longest]


def cli_in(argv, stdin_text):
    import contextlib
    import io
    out, old = io.StringIO(), sys.stdin
    sys.stdin = io.StringIO(stdin_text)
    try:
        with contextlib.redirect_stdout(out):
            rc = main(list(argv))
    finally:
        sys.stdin = old
    return out.getvalue(), rc


def case_insensitive(d: str) -> bool:
    """Whether directory `d` folds case: a file written as `a` is found as `A`."""
    import os
    probe = os.path.join(d, "case-probe")
    with open(probe, "w"):
        pass
    try:
        return os.path.exists(os.path.join(d, "CASE-PROBE"))
    finally:
        os.remove(probe)


def _arm_dirs():
    """The directories the git arm runs in: a fresh temporary one (case-sensitive on Linux, folded
    on a macOS seat), and $HPO_CASEFOLD_DIR when set, which names a folded one on a host that has none."""
    import os
    import tempfile
    for root in [None] + ([os.environ["HPO_CASEFOLD_DIR"]] if os.environ.get("HPO_CASEFOLD_DIR") else []):
        d = tempfile.mkdtemp(dir=root)
        yield ("case-insensitive" if case_insensitive(d) else "case-sensitive"), d


def _git_arm(d: str, kind: str) -> bool:
    """An origin holding design/R10-X in `d`: the grammar refuses design/r10-x and reads the held
    spelling; git itself keeps two refs in a case-sensitive directory and one in a folded one,
    which is the collision a local seat meets. Refs are written in place, nothing is pushed."""
    import os
    import shutil
    import subprocess
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tests"))
    from throwaway_git import throwaway_git_init
    o = os.path.join(d, "o.git")
    try:
        env = throwaway_git_init(o, "-q", "--bare")
        g = lambda *a: subprocess.run(["git", *a], cwd=o, env=env, input="", capture_output=True, text=True).stdout
        tree = g("mktree").strip()  # the empty tree, from empty stdin
        c = g("commit-tree", tree, "-m", "x").strip()
        g("update-ref", "refs/heads/design/R10-X", c)
        held = held_refs(g("ls-remote", "."))
        refused = case_twins("refs/heads/design/r10-x", held) == ["refs/heads/design/R10-X"]
        g("update-ref", "refs/heads/design/r10-x", c)
        n = len(held_refs(g("ls-remote", ".", "refs/heads/design/*")))
        return refused and resolve("refs/heads/design/r10-x", held)[0] == "refs/heads/design/R10-X" \
            and n == (1 if kind == "case-insensitive" else 2)
    finally:
        shutil.rmtree(d, ignore_errors=True)


def self_test() -> int:
    bad = 0

    def ck(name, cond):
        nonlocal bad
        print(("  ok   " if cond else "  FAIL ") + name)
        bad += not cond

    fams = ("find", "reverify", "verify", "judge", "gaps", "catchup", "plan")
    ck("owes_pr: every return family, bare and with a tail, the exact roster and a probe owe no pull request",
       [t for t in (*(f"audit-r12-{f}{x}" for f in fams for x in ("", "-x")), "audit-r12-find-d13-s1", "audit-r12-plan-late",
                    "audit-r10-roster", "prepr-r12-x") if owes_pr(t)] == [])
    ck("owes_pr null control: what did or could head a pull request stays owed",
       [t for t in ("audit-r11-land-x", "r10-prepr-cap", "audit-r10-roster-land-2", "audit-r11-register", "audit-r12-finder",
                    "prepr-r12", "x-audit-r12-find-y", "audit-find-x", "r12-gov-metrics", "a") if not owes_pr(t)] == [])
    ck("attempt_base: one trailing -r<N> off; no attempt is None",
       [attempt_base(t) for t in ("r11-carry-toolchain-r2", "a-r2-r3", "r12-x", "a-r2-pr", "a-2", "a-p2", "r2")]
       == ["r11-carry-toolchain", "a-r2", None, None, None, None, None])
    ck("pr_topic strips fix/ and one -pr", [pr_topic(h) for h in ("fix/a-p1-pr", "fix/a", "a-pr-pr", "handoff/x")]
       == ["a-p1", "a", "a-pr", "handoff/x"])
    ck("handoff_topics: fix/<t>-pr reads <t>-pr then <t>, fix/<t> reads <t>, any other shape none",
       [handoff_topics(h) for h in ("fix/a-pr", "fix/a", "a-pr", "fix/", "fix/-pr", "handoff/x")]
       == [["a-pr", "a"], ["a"], [], [], ["-pr"], []])  # mut:tghandoff
    import contextlib
    import io

    def cli(*argv):  # main's stdout and rc: the bash readers (cloud_relay.sh's handoff arm) read the CLI
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = main(list(argv))
        return out.getvalue(), rc
    ck("handoff-topics CLI: one topic per line over every head, in order, rc 0; no head prints nothing, rc 0",
       cli("handoff-topics", "fix/a-pr", "fix/b", "record/x") == ("a-pr\na\nb\n", 0)
       and cli("handoff-topics") == ("", 0))
    ck("the base drops one trailing -p<N> only", [base(t) for t in ("a-p2", "a", "a-p1-p2", "r10-roster-ops-2")]
       == ["a", "a", "a-p1", "r10-roster-ops-2"])
    ls = "\n".join(f"{c * 40}\trefs/heads/{r}" for c, r in (
        ("1", "handoff/r10-agreement-bootstrap-p1"), ("2", "handoff-wip/r10-roster-ops-2"),
        ("3", "handoff/r10-deeplink-census"), ("4", "handoff-body/r10-agreement-bootstrap"),
        ("5", "handoff/r10-agreement-bootstrap-p2x"), ("6", "fix/r10-agreement-bootstrap-p3")))
    refs = lambda t, k=("handoff", "handoff-wip", "handoff-body"): [r.removeprefix("refs/heads/") for _, r in family_refs(t, ls, k)]
    ck("a part ref belongs to its base's family", refs("r10-agreement-bootstrap")
       == ["handoff/r10-agreement-bootstrap-p1", "handoff-body/r10-agreement-bootstrap"])
    ck("a part topic reaches the base and its siblings", refs("r10-agreement-bootstrap-p2")
       == ["handoff/r10-agreement-bootstrap-p1", "handoff-body/r10-agreement-bootstrap"])
    ck("a bare -<N> is not a family member", refs("r10-roster-ops") == [])  # mut:tgbare
    ck("a sibling topic is not matched by prefix", refs("r10-deeplink") == [])
    ck("only the asked kinds are listed", refs("r10-agreement-bootstrap", ("handoff-body",))
       == ["handoff-body/r10-agreement-bootstrap"])
    ck("a malformed line is skipped", family_refs("a", "junk\n", ("handoff",)) == [])
    groups = {"R10-A", "R10-A-2", "R10-TRIAGE-S6"}
    ck("group_of: exact, part, bare number behind a body check, triage, none",
       group_of("r10-a", groups, "")[0] == "R10-A" and group_of("r10-a-p3", groups, "R10-A x")[0] == "R10-A"
       and group_of("r10-a-p3", groups, "")[0] is None and group_of("triage-s6-batch1", groups, "")[0] == "R10-TRIAGE-S6"
       and group_of("r10-a-2", groups, "R10-A-2")[0] == "R10-A-2" and group_of("zzz", groups, "")[0] is None)
    ck("owner_topic: the longest topic wins, shared topics share, none is empty",
       owner_topic("r10-stale-paths-2", {"A": "r10-stale-paths", "B": "r10-stale-paths-2"}) == ["B"]
       and owner_topic("x", {"A": "x", "B": "x"}) == ["A", "B"] and owner_topic("y", {"A": "x"}) == [])
    ck("ref_topic: a mixed-case id composes one lower-case spelling; a lower-case id composes itself (null control)",
       ref_topic("R11-INSTR-ref-names") == "r11-instr-ref-names" == ref_topic("r11-instr-ref-names")
       and ref_topic(None) == "")
    ck("branch_topic: one handoff/ or fix/ off, so a fix/ resume branch yields no slash",
       [branch_topic(b) for b in ("handoff/a", "fix/a", "a", "fix/handoff/a")] == ["a", "a", "a", "handoff/a"])
    ck("part_topic: a part suffix is set, never appended twice",
       [part_topic(t, 2) for t in ("a", "a-p2", "a-p1", "a-2")] == ["a-p2", "a-p2", "a-p2", "a-2-p2"])
    held = ["refs/heads/design/R10-X", "refs/heads/Fix/b", "refs/heads/design/r10-y"]
    ck("case_twins: the name in another case, and an ancestor in another case, collide; the same or "
       "a distinct name does not", case_twins("refs/heads/design/r10-x", held) == ["refs/heads/design/R10-X"]
       and case_twins("refs/heads/fix/a", held) == ["refs/heads/Fix/b"]
       and case_twins("refs/heads/design/R10-X", held) == [] and case_twins("refs/heads/design/r10-z", held) == [])
    ck("resolve: a held spelling is read in either case, an unheld name is itself, two spellings refuse",
       resolve("refs/heads/design/r10-x", held) == ("refs/heads/design/R10-X", "")
       and resolve("refs/heads/design/r10-z", held) == ("refs/heads/design/r10-z", "")
       and resolve("refs/heads/design/r10-y", held + ["refs/heads/design/R10-Y"])[0] == "")
    ck("census: each colliding set once, at its shortest prefix; a held set with none lists nothing",
       census(held + ["refs/heads/design/R10-Y", "refs/heads/fix/c", "refs/heads/fix/C"])
       == [["refs/heads/design/R10-Y: refs/heads/design/R10-Y", "refs/heads/design/r10-y: refs/heads/design/r10-y"],
           ["refs/heads/Fix: refs/heads/Fix/b", "refs/heads/fix: refs/heads/fix/c refs/heads/fix/C"]]
       and census(held[:1] + held[2:]) == [])
    ck("case-twins CLI: rc 1 and each twin on a collision, rc 0 and nothing when the name is free",
       cli_in(["case-twins", "refs/heads/design/r10-x"], "1\trefs/heads/design/R10-X\n")
       == ("refs/heads/design/R10-X\n", 1)
       and cli_in(["case-twins", "refs/heads/design/r10-x"], "1\trefs/heads/design/r10-x\n") == ("", 0))
    ck("TOPIC: letters, digits, . _ - and no slash or leading dash",
       [bool(TOPIC.fullmatch(t)) for t in ("r11-a.b_c", "fix/a", "-a", "")] == [True, False, False, False])
    ck("MERGE_SUBJECT: number and head (slashes kept) of a GitHub merge subject; a squash subject, an owner-less "
       "head and a space in the owner do not match", [(m[1], m[2]) if (m := MERGE_SUBJECT.match(s)) else None for s in (
           "Merge pull request #12 from o/fix/a-pr", "Merge pull request #3 from o/b extra", "Fix x (#12)",
           "Merge pull request #12 from fix", "Merge pull request #12 from o p/b", " Merge pull request #1 from o/b")]
       == [("12", "fix/a-pr"), ("3", "b"), None, None, None, None])
    ck("topics CLI: per topic read, whether it owes a pull request and the base it is an attempt at; an empty list prints nothing",
       cli_in(["topics"], "audit-r12-find-x\nr11-a-r2\nr11-a\n") == ("audit-r12-find-x returns -\nr11-a-r2 owes r11-a\nr11-a owes -\n", 0)
       and cli_in(["topics"], "") == ("", 0))
    ck("ref-topic CLI prints the lower-case topic, rc 0", cli_in(["ref-topic", "R11-A"], "") == ("r11-a\n", 0))
    ck("census CLI: one line per colliding set and the count, rc 0; a free set counts 0",
       cli_in(["census"], "1\trefs/heads/a/X\n2\trefs/heads/a/x\n")
       == ("collide: refs/heads/a/X: refs/heads/a/X  |  refs/heads/a/x: refs/heads/a/x\n"
           "census: 1 colliding set(s); a dry run, nothing archived\n", 0)
       and cli_in(["census"], "1\trefs/heads/a/x\n")[0].endswith("census: 0 colliding set(s); a dry run, nothing archived\n"))
    for kind, d in _arm_dirs():  # the refusal is the grammar's, so it reads the same in either directory
        ck(f"a held upper-case ref refuses its lower-case twin, read from a real origin in a {kind} directory",
           _git_arm(d, kind))
    print(f"topic_grammar self-test: {bad and 'FAILED' or 'ok'}")
    return 1 if bad else 0


def main(argv) -> int:
    if argv == ["--self-test"]:
        return self_test()
    if len(argv) == 2 and argv[0] == "pr-topic":
        print(pr_topic(argv[1]))
        return 0
    if argv[:1] == ["handoff-topics"]:
        for t in (t for head in argv[1:] for t in handoff_topics(head)):
            print(t)
        return 0
    if len(argv) == 3 and argv[0] == "family-refs":
        for sha, ref in family_refs(argv[1], sys.stdin.read(), argv[2].split(",")):
            print(sha, ref)
        return 0
    if len(argv) == 2 and argv[0] == "ref-topic":
        print(ref_topic(argv[1]))
        return 0
    if len(argv) == 2 and argv[0] == "case-twins":
        twins = case_twins(argv[1], held_refs(sys.stdin.read()))
        for t in twins:
            print(t)
        return 1 if twins else 0
    if argv == ["census"]:
        sets = census(held_refs(sys.stdin.read()))
        for spellings in sets:
            print("collide: " + "  |  ".join(spellings))
        print(f"census: {len(sets)} colliding set(s); a dry run, nothing archived")
        return 0
    if argv == ["topics"]:
        for t in sys.stdin.read().split():
            print(t, "owes" if owes_pr(t) else "returns", attempt_base(t) or "-")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
