#!/usr/bin/env python3
"""review_carry.py -- does a new head carry branch-authored change since the
head a review measured?

THE RULING (tvofi, 2026-10-27, verbatim): "if there are no code changes, the
previous review can be carried". This makes it mechanical, because a seat that
has to decide by eye whether a move carried code will eventually decide wrong
in the direction that merges unreviewed code (R10-REVIEW-CARRY).

THE TEST IS A COMMIT RANGE, NOT AN OPINION:

    git rev-list --count <reviewed-head>..<new-head> --not origin/main

The range carries only where `tools/pr/app_approve.sh --carry` carries it,
and this prints CARRY. That needs each merge git's own automatic merge of its parents
outside main's driver files, each claim file the pure union of both sides or
main's claim-driver output on them. It also needs each bot or delivery-row commit confined
to its subject's paths as its writer. And it needs each commit of the branch's own leaving
the head's tree git's automatic merge of the reviewed head onto main. It also needs each of
main's driver files at the head that merge, main's driver output, the claim
union or what the newest carried bot commit left (#3077). Last, the branch's
own diff is equal at both heads (Lever L6, tvofi 2026-10-30: the PR's
patch at the new head equals the reviewed one's). A merge of the branch's own
previous head, the shape update_pr.sh re-cuts one into, and a revert with
its re-apply both pass. A hand-resolved conflict, a line a merge or a commit
adds of its own, or a main change that rewrote the branch's hunk context in
code is FRESH-REVIEW with app_approve.sh's reason. Non-merge commits are
counted and listed, never decided here. One predicate, asked rather than
copied: two copies once answered the
same range oppositely, and `bus.sh dispatch` then refused the re-review that
app_approve.sh refused to carry. A body rewrite never by itself voids a
verdict, because it is not a commit in the range. (This answers the
reviewer's verdict carrying. `merge_train.py`'s owner-approval carry answers
a different question -- the owner's approval, not the reviewer's verdict --
and is not this instrument.)

THE MEASURED INSTANCES, the null control: one command, opposite answers.

    #2876  253dc4867 -> e0237e6d0  branch-only 1, the merge itself -> CARRY
    #2876  253dc4867 -> d08647f05  branch-only 3, all merges       -> CARRY
    #2854  fccb88371 -> 9f424cf74  branch-only 41 (incl. ce277f1d6) -> FRESH-REVIEW
    #2933  32221ca27 -> 98c6676a8  branch-only 1, a hand-resolved merge -> FRESH-REVIEW

DEGENERATE CASES, each explicit rather than a guess:
  - an unknown sha cannot be decided: CANNOT DECIDE, exit 2, no verdict line;
  - the reviewed head is the new head (head did not move): CARRY;
  - the reviewed head is an ancestor of the new head: the range is read;
  - the new head is not a descendant of the reviewed head (force-push): the
    branch-only range is still counted and printed, and the answer is
    FRESH-REVIEW, because a rewritten head is not the head the review measured.

Usage:
    review_carry.py <reviewed-head> <new-head> [--main <ref>] [--verdict-only]
                    [--mode <verdict|ciproxy|ciproxy-fail>]
                    [--receipt-main <40-hex>] [--repo <dir>]
    review_carry.py --self-test

Exit: 0 CARRY, 1 FRESH-REVIEW, 2 cannot decide.

The verdict is also the last line, `review_carry: CARRY|FRESH-REVIEW`, so a
seat can paste the whole output into a brief or a verdict.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

CARRY = "CARRY"
FRESH = "FRESH-REVIEW"
MODES = ("verdict", "ciproxy", "ciproxy-fail")
CLAIM_FILES = ("tests/golden/claimed_drift.txt", "tests/golden/card_claimed_drift.txt")
DELIVERY_ROW_RE = re.compile(r"^record: the delivery row for #[1-9][0-9]*$")
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")


class Undecidable(Exception):
    pass


def git(repo, *args):
    proc = subprocess.run(
        ["git", "-C", repo, *args], capture_output=True, text=True
    )
    return proc.returncode, proc.stdout, proc.stderr


def must(repo, *args):
    code, out, err = git(repo, *args)
    if code != 0:
        raise Undecidable("git %s failed: %s" % (" ".join(args), err.strip()[:200]))
    return out


def resolve_commit(repo, rev):
    code, out, _ = git(repo, "rev-parse", "--verify", "--quiet", rev + "^{commit}")
    sha = out.strip()
    if code != 0 or len(sha) != 40:
        raise Undecidable("unknown sha %r: no commit of that name in %s" % (rev, repo))
    return sha


def is_ancestor(repo, a, b):
    code, _, _ = git(repo, "merge-base", "--is-ancestor", a, b)
    return code == 0


def parents_of(repo, commit):
    fields = must(repo, "rev-list", "--parents", "-n", "1", commit).split()
    return fields[1:]


# The one carry predicate (R10-REVIEW-CARRY review round 1): this instrument
# and `app_approve.sh --carry` once answered the same range oppositely, for a
# hand-resolved merge and for a merge whose main side rewrote the branch's hunk
# context. So `bus.sh dispatch` refused the re-review that app_approve.sh
# refused to carry. A second copy of the merge rules is what drifted; this
# asks the first one.
APP_APPROVE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "..", "pr", "app_approve.sh")


def app_approve_carry(repo, reviewed, new, main):
    """-> None when app_approve.sh --carry carries reviewed -> new, else its
    reason. It carries when all of these hold: each merge is git's automatic one
    outside main's driver files; each claim file is the pure union of both sides
    or main's claim-driver output on them; each driver file at the head is an
    automatic writer's; and the branch's own diff is equal."""
    proc = subprocess.run(["bash", APP_APPROVE, "--carry", reviewed, new, main],
                          cwd=repo, capture_output=True, text=True)
    out = proc.stdout.strip()
    if proc.returncode == 0 and out.startswith("CARRY: yes "):
        return None
    if proc.returncode == 1 and out.startswith("CARRY: no "):
        return out.split(": ", 2)[2] if out.count(": ") >= 2 else out
    raise Undecidable("app_approve.sh --carry answered neither (rc %d): %s"
                      % (proc.returncode, (out or proc.stderr.strip())[:200]))


def branch_only(repo, reviewed, new, main):
    """The range the rule names: reviewed..new, excluding main's history."""
    count = int(must(repo, "rev-list", "--count", "%s..%s" % (reviewed, new),
                     "--not", main).strip() or "0")
    commits = []
    if count:
        for line in must(repo, "log", "--reverse", "--format=%H%x09%s",
                         "%s..%s" % (reviewed, new), "--not", main).splitlines():
            if line.strip():
                sha, _, subject = line.partition("\t")
                commits.append((sha, subject))
    return count, commits


def _closure_plan_at(repo, rev, files):
    """Run `tests/closure.py select --files ... --json` against <rev>'s closure table
    and test file roster in a tiny temporary root (no full checkout)."""
    if not files:
        return None
    with tempfile.TemporaryDirectory(prefix="review_carry_closure.") as td:
        tdir = os.path.join(td, "tests")
        os.makedirs(tdir, exist_ok=True)
        for rel in ("tests/closure.py", "tests/closures.json"):
            code, out, _ = git(repo, "show", "%s:%s" % (rev, rel))
            if code != 0:
                return None
            with open(os.path.join(td, rel), "w", encoding="utf-8") as fh:
                fh.write(out)
        code, names, _ = git(repo, "ls-tree", "--name-only", rev, "tests/")
        if code != 0:
            return None
        for entry in names.splitlines():
            base = os.path.basename(entry.strip())
            if base.endswith((".py", ".mjs")) and base not in ("closure.py",):
                open(os.path.join(tdir, base), "a", encoding="utf-8").close()
        proc = subprocess.run(
            [sys.executable, "-I", os.path.join(tdir, "closure.py"), "select", "--json", "--files", *files],
            cwd=td, capture_output=True, text=True,
        )
        if proc.returncode != 0:
            return None
        try:
            plan = json.loads(proc.stdout)
        except ValueError:
            return None
        return plan if isinstance(plan, dict) and isinstance(plan.get("run"), list) else None


def _three_dot_files(repo, main, head):
    code, mb, _ = git(repo, "merge-base", main, head)
    if code != 0 or len(mb.strip()) != 40:
        return None
    code, out, _ = git(repo, "diff", "--no-renames", "--name-only", mb.strip(), head)
    if code != 0:
        return None
    return sorted({ln.strip() for ln in out.splitlines() if ln.strip()})


def _read_version(repo, rev):
    code, out, _ = git(repo, "show", "%s:VERSION" % rev)
    val = out.strip()
    return val if code == 0 and val else None


def _ciproxy_extra(repo, reviewed, new, main, commits, receipt_main):
    """-> None if ciproxy PASS survives extra preconditions, else FRESH reason."""
    files_new = _three_dot_files(repo, main, new)
    files_anc = _three_dot_files(repo, main, reviewed)
    if files_new is None or files_anc is None:
        return "ciproxy: could not read three-dot files for extra checks"
    if any(subj == "ci: re-record closures" for _, subj in commits):
        files_eval = (
            [f for f in files_new if f != "tests/closures.json"]
            if "tests/closures.json" not in files_anc
            else files_new
        )
        p_anc = _closure_plan_at(repo, reviewed, files_eval)
        p_head = _closure_plan_at(repo, new, files_eval)
        if p_anc is None or p_head is None:
            return "ciproxy: could not evaluate closure selection across ci: re-record closures"
        if p_head.get("mode") == "full" and p_anc.get("mode") != "full":
            return "ciproxy: MODE: FULL appeared anew after ci: re-record closures"
        added = sorted(set(p_head["run"]) - set(p_anc["run"]))
        if added:
            return "ciproxy: closure scope expanded after ci: re-record closures (%s)" % ", ".join(added[:5])
    if set(CLAIM_FILES) & (set(files_new) | set(files_anc)):
        v_src = receipt_main or reviewed
        v_rec = _read_version(repo, v_src)
        v_head = _read_version(repo, new)
        if not v_rec or not v_head or v_rec != v_head:
            return "ciproxy: PR carries claims and VERSION moved or unreadable (%r vs %r)" % (v_rec, v_head)
    return None


def classify(repo, reviewed, new, main, mode="verdict", receipt_main=None):
    """-> (verdict, reason, count, commits). Raises Undecidable when it cannot
    judge. `main` is a resolved commit id."""
    if mode not in MODES:
        raise Undecidable("unknown mode %r (expected one of %s)" % (mode, ", ".join(MODES)))
    if receipt_main is not None and not HEX40_RE.match(receipt_main):
        raise Undecidable("--receipt-main must be a 40-hex commit id, got %r" % (receipt_main,))
    if reviewed == new:
        return CARRY, "head did not move", 0, []
    descendant = is_ancestor(repo, reviewed, new)
    count, commits = branch_only(repo, reviewed, new, main)
    carrying = []
    for sha, subject in commits:
        # A merge joins history; what it joins is either main's (excluded by
        # --not) or branch commits, which the range returns as non-merge
        # commits of their own. What a merge can still author -- its
        # resolution -- app_approve.sh --carry reads, below.
        if len(parents_of(repo, sha)) < 2:
            carrying.append((sha, subject))
    if not descendant:
        reason = ("force-push: %s is not a descendant of %s"
                  % (new[:9], reviewed[:9]))
        if carrying:
            reason += "; %d of %d branch-only commit(s) carry code" % (
                len(carrying), count)
        return FRESH, reason, count, commits
    why = app_approve_carry(repo, reviewed, new, main)
    if why:
        return FRESH, why, count, commits
    if mode == "ciproxy-fail":
        # Carry dr-14: empty range with anc != head returns FRESH-REVIEW.
        if count == 0:
            return FRESH, "ciproxy-fail: empty branch-only range for distinct heads", 0, commits
        for sha, subject in commits:
            if len(parents_of(repo, sha)) >= 2:
                return FRESH, "ciproxy-fail: merge commit %s invalidates ancestor FAIL" % sha[:9], count, commits
            if subject.startswith(("ci:", "claims:")):
                return FRESH, "ciproxy-fail: %s invalidates ancestor FAIL" % subject, count, commits
            if not DELIVERY_ROW_RE.match(subject):
                return FRESH, "ciproxy-fail: non-delivery-row commit %s invalidates ancestor FAIL" % subject, count, commits
        return CARRY, "ciproxy-fail: delivery-row-only range passed app_approve.sh --carry", count, commits
    if mode == "ciproxy":
        extra_why = _ciproxy_extra(repo, reviewed, new, main, commits, receipt_main)
        if extra_why:
            return FRESH, extra_why, count, commits
    if count == 0:
        return CARRY, "no branch-only commit", 0, []
    return (CARRY,
            "%d of %d branch-only commit(s) are non-merge, and "
            "app_approve.sh --carry carries the range" % (len(carrying), count),
            count, commits)


def render(reviewed, new, main_name, verdict, reason, count, commits):
    lines = ["review_carry: %s -> %s  main=%s" % (reviewed[:9], new[:9], main_name),
             "  branch-only commits: %d" % count,
             "  why: %s" % reason]
    for sha, subject in commits:
        lines.append("  %s  %s" % (sha[:9], subject))
    lines.append("review_carry: %s" % verdict)
    return "\n".join(lines)


def run(argv):
    args = list(argv)
    main_name = "origin/main"
    verdict_only = False
    mode = "verdict"
    receipt_main = None
    repo = None
    positional = []
    while args:
        a = args.pop(0)
        if a in ("-h", "--help"):
            sys.stdout.write(__doc__)
            return 0
        if a == "--verdict-only":
            verdict_only = True
        elif a == "--main":
            if not args:
                raise Undecidable("--main needs a ref")
            main_name = args.pop(0)
        elif a == "--mode":
            if not args:
                raise Undecidable("--mode needs a value")
            mode = args.pop(0)
        elif a == "--receipt-main":
            if not args:
                raise Undecidable("--receipt-main needs a 40-hex commit id")
            receipt_main = args.pop(0).lower()
        elif a == "--repo":
            if not args:
                raise Undecidable("--repo needs a directory")
            repo = args.pop(0)
        elif a.startswith("--"):
            raise Undecidable("unknown argument %r" % a)
        else:
            positional.append(a)
    if len(positional) != 2:
        raise Undecidable("usage: review_carry.py <reviewed-head> <new-head> "
                          "[--main <ref>] [--verdict-only] [--mode <verdict|ciproxy|ciproxy-fail>] "
                          "[--receipt-main <40-hex>] [--repo <dir>]")
    repo = repo or os.getcwd()
    if not os.path.isdir(repo):
        raise Undecidable("not a directory: %s" % repo)
    reviewed = resolve_commit(repo, positional[0])
    new = resolve_commit(repo, positional[1])
    main = resolve_commit(repo, main_name)
    verdict, reason, count, commits = classify(repo, reviewed, new, main, mode=mode, receipt_main=receipt_main)
    if verdict_only:
        print(verdict)
    else:
        print(render(reviewed, new, main_name, verdict, reason, count, commits))
    return 0 if verdict == CARRY else 1


# ---- self-test -------------------------------------------------------------
def _t(repo, *args):
    proc = subprocess.run(["git", "-C", repo, *args], capture_output=True,
                          text=True, env=_GIT_ENV)
    if proc.returncode != 0:
        raise SystemExit("self-test: git %s failed: %s"
                         % (" ".join(args), proc.stderr.strip()))
    return proc.stdout


def _commit(repo, message):
    _t(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q",
       "--allow-empty", "-m", message)
    return _t(repo, "rev-parse", "HEAD").strip()


_GIT_ENV = {}


def self_test():
    global _GIT_ENV
    failures = 0
    checks = 0

    def check(name, got, want):
        nonlocal failures, checks
        checks += 1
        if got != want:
            failures += 1
            print("  FAIL %s: got %r, want %r" % (name, got, want))
        else:
            print("  ok   %s" % name)

    # Every scratch repository comes from the shared helper (tests/throwaway_git.py,
    # #2051), whose env also carries the identity the commits below need.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", "..", "tests"))
    from throwaway_git import throwaway_git_init
    root = tempfile.mkdtemp(prefix="review_carry_selftest.")
    origin = os.path.join(root, "origin.git")
    seat = os.path.join(root, "seat")
    throwaway_git_init(origin, "-q", "--bare")
    _GIT_ENV = throwaway_git_init(seat, "-q")
    _t(seat, "remote", "add", "origin", origin)
    _t(seat, "checkout", "-q", "-b", "main")
    _t(seat, "commit", "-q", "--allow-empty", "-m", "base")
    base = _t(seat, "rev-parse", "HEAD").strip()
    _t(seat, "push", "-q", "origin", "HEAD:refs/heads/main")
    # main advances on its own line, so a branch can merge it in.
    _t(seat, "checkout", "-q", "-b", "main2", "main")
    _t(seat, "commit", "-q", "--allow-empty", "-m", "main moves on")
    main1 = _t(seat, "rev-parse", "HEAD").strip()
    _t(seat, "push", "-q", "origin", "HEAD:refs/heads/main")
    _t(seat, "checkout", "-q", "main")
    _t(seat, "reset", "-q", "--hard", main1)
    # the reviewed head: reviewed work on a branch
    _t(seat, "checkout", "-q", "-b", "fix/x", base)
    with open(os.path.join(seat, "code.txt"), "w") as fh:
        fh.write("reviewed\n")
    _t(seat, "add", "code.txt")
    reviewed = _commit(seat, "reviewed: the code")
    # a merge-only move: merge main1 in
    _t(seat, "merge", "-q", "--no-ff", "-m",
       "Merge remote-tracking branch 'origin/main' into fix/x", main1)
    merged = _t(seat, "rev-parse", "HEAD").strip()
    # update_pr.sh's re-cut: a merge whose second parent is the branch's own
    # previous head, so neither parent is main and the range is merges only.
    recut = _t(seat, "commit-tree",
               _t(seat, "rev-parse", merged + "^{tree}").strip(),
               "-p", reviewed, "-p", merged, "-m",
               "Merge commit 'x' into fix/x").strip()
    # a code move: a non-merge commit on top
    with open(os.path.join(seat, "code.txt"), "w") as fh:
        fh.write("changed\n")
    _t(seat, "add", "code.txt")
    coded = _commit(seat, "fix: change the code")
    # a bot-subject commit is still a non-merge commit: no exemption
    bot = _commit(seat, "ci: pin killed mutants")
    # a merge of a NON-main branch is a branch-authored change
    _t(seat, "checkout", "-q", "-b", "feat/y", merged)
    _commit(seat, "feat: unreviewed work")
    _t(seat, "checkout", "-q", "fix/x")
    _t(seat, "merge", "-q", "--no-ff", "-m", "Merge branch 'feat/y' into fix/x",
       "feat/y")
    feat_merge = _t(seat, "rev-parse", "HEAD").strip()

    def answer(rev, new, main="origin/main", ours=True, mode="verdict", receipt_main=None):
        # app_approve.sh --carry asks origin whether the head is a branch tip
        # of ours (decision 0017): a pull request of ours has its head on one,
        # a fork's (ours=False) only on its pull ref.
        head = resolve_commit(seat, new)
        _t(seat, "push", "-q", "-f", "origin",
           (head if ours else "") + ":refs/heads/carried-head")
        return classify(seat, resolve_commit(seat, rev), head,
                        resolve_commit(seat, main), mode=mode, receipt_main=receipt_main)

    v, why, n, cs = answer(reviewed, merged)
    check("a merge-only move answers CARRY", v, CARRY)
    check("the merge-only move's branch-only count is 1", n, 1)
    check("the merge it counted is the merge itself", cs[0][0], merged)

    v, _, n, _ = answer(reviewed, coded)
    check("a code move answers FRESH-REVIEW", v, FRESH)
    check("the code move's branch-only count is 2", n, 2)

    v, why, n, _ = answer(reviewed, recut)
    check("a re-cut merge of the branch's own previous head answers CARRY",
          v, CARRY)
    check("its branch-only count is 2, both merges", n, 2)

    v, _, _, _ = answer(reviewed, reviewed)
    check("head did not move answers CARRY", v, CARRY)

    v, _, _, _ = answer(reviewed, bot)
    check("a bot-subject commit after a code move answers FRESH-REVIEW", v, FRESH)

    # mutation-autofix's pin commit alone (tests.yml, github-actions[bot],
    # `ci: pin killed mutants`) leaves the reviewed diff where it was, so the
    # review it follows carries and no reviewer is re-dispatched. The arm is
    # app_approve.sh's bot_paths/bot_author, the same one the merge verdict
    # carries through; a row the reviewed head already holds stays reviewed
    # content, so a pin rewriting it, or one by another author, is a re-review.
    def pin(parent, path, text, email="41898282+github-actions[bot]@users.noreply.github.com"):
        _t(seat, "checkout", "-q", "--detach", parent)
        os.makedirs(os.path.dirname(os.path.join(seat, path)), exist_ok=True)
        with open(os.path.join(seat, path), "w") as fh:
            fh.write(text)
        _t(seat, "add", path)
        who = {"GIT_%s_%s" % (r, k): x for r in ("AUTHOR", "COMMITTER")
               for k, x in (("NAME", "github-actions[bot]"), ("EMAIL", email))}
        subprocess.run(["git", "-C", seat, "commit", "-q", "-m", "ci: pin killed mutants"],
                       check=True, env={**_GIT_ENV, **who})
        return _t(seat, "rev-parse", "HEAD").strip()

    _t(seat, "checkout", "-q", "-b", "fix/pin", reviewed)
    os.makedirs(os.path.join(seat, "tests", "mutation_ledger"))
    with open(os.path.join(seat, "tests", "mutation_ledger", "a.json"), "w") as fh:
        fh.write("{\"row\": \"reviewed\"}\n")
    _t(seat, "add", "tests")
    pin_base = _commit(seat, "reviewed: the code and its ledger row")
    # Each arm reads its own answer, never a name an earlier arm bound.
    check("a mutation-autofix pin commit adding a ledger row answers CARRY",
          answer(pin_base, pin(pin_base, "tests/mutation_ledger/b.json", "{\"row\": \"pinned\"}\n"))[0], CARRY)
    check("a pin commit rewriting a ledger row the reviewed head holds answers FRESH-REVIEW",
          answer(pin_base, pin(pin_base, "tests/mutation_ledger/a.json", "{\"row\": \"rewritten\"}\n"))[0], FRESH)
    check("the same pin commit under the bot's name and another email answers FRESH-REVIEW",
          answer(pin_base, pin(pin_base, "tests/mutation_ledger/b.json", "{\"row\": \"pinned\"}\n",
                               email="someone@example.invalid"))[0], FRESH)
    _t(seat, "checkout", "-q", "fix/x")

    # L6: a commit of the branch's own that leaves the reviewed patch as it
    # was -- a revert and its re-apply -- carries; a re-apply one byte away
    # does not. Both are non-merge commits, so only app_approve.sh decides.
    _t(seat, "checkout", "-q", "-b", "fix/reapply", merged)
    _t(seat, "rm", "-q", "code.txt")
    _commit(seat, "Revert: the code")
    with open(os.path.join(seat, "code.txt"), "w") as fh:
        fh.write("reviewed\n")
    _t(seat, "add", "code.txt")
    reapplied = _commit(seat, "Re-apply: the code")
    v, why, n, _ = answer(reviewed, reapplied)
    check("a revert and its re-apply answers CARRY (L6)", v, CARRY)
    check("and counts its two non-merge commits", "2 of 3" in why, True)
    v, why, _, _ = answer(reviewed, reapplied, ours=False)
    check("the same range on a head that is no branch tip of origin (a fork's) "
          "answers FRESH-REVIEW", v, FRESH)
    check("it names the head as not ours", "no branch tip of origin" in why, True)
    v, _, _, _ = answer(reviewed, merged, ours=False)
    check("a fork's head carries the automatic merge of main (null control)",
          v, CARRY)
    _t(seat, "checkout", "-q", "-b", "fix/reapply-x", merged)
    with open(os.path.join(seat, "code.txt"), "w") as fh:
        fh.write("reviewed!\n")
    _t(seat, "add", "code.txt")
    v, _, _, _ = answer(reviewed, _commit(seat, "Re-apply: one byte away"))
    check("a re-apply one byte away answers FRESH-REVIEW", v, FRESH)

    v, _, _, _ = answer(reviewed, feat_merge)
    check("a merge of a non-main branch answers FRESH-REVIEW", v, FRESH)

    v, why, _, _ = answer(reviewed, merged, main="main")
    check("a newer main ref does not change the answer", v, CARRY)

    # force-push: a head that does not descend from the reviewed head
    _t(seat, "checkout", "-q", "-b", "fix/force", reviewed)
    _t(seat, "reset", "-q", "--hard", base)
    with open(os.path.join(seat, "code.txt"), "w") as fh:
        fh.write("rewritten\n")
    _t(seat, "add", "code.txt")
    forced = _commit(seat, "fix: rewritten history")
    v, why, _, _ = answer(reviewed, forced)
    check("a force-push answers FRESH-REVIEW", v, FRESH)
    check("the force-push names itself", why.startswith("force-push:"), True)

    # A merge's own tree, against git's automatic merge of its parents. The
    # reviewed head carries a branch change to shared.txt; main changes the
    # same line, so merging main in conflicts and a human writes the result.
    _t(seat, "checkout", "-q", "-b", "fix/hand", reviewed)
    with open(os.path.join(seat, "shared.txt"), "w") as fh:
        fh.write("branch\n")
    _t(seat, "add", "shared.txt")
    reviewed2 = _commit(seat, "reviewed: the shared line")
    _t(seat, "checkout", "-q", "-b", "main-conflict", main1)
    with open(os.path.join(seat, "shared.txt"), "w") as fh:
        fh.write("main\n")
    with open(os.path.join(seat, ".gitattributes"), "w") as fh:
        fh.write("# claim notes\nclaims.txt merge=claimnotes\n")
    with open(os.path.join(seat, "claims.txt"), "w") as fh:
        fh.write("base-claim\n")
    _t(seat, "add", "shared.txt", ".gitattributes", "claims.txt")
    main_c = _commit(seat, "main: the same line, and a claim file")
    # the hand resolution: the conflict is resolved to text neither side had
    _t(seat, "checkout", "-q", "fix/hand")
    subprocess.run(["git", "-C", seat, "merge", "-q", "--no-ff", main_c],
                   capture_output=True, env=_GIT_ENV)
    with open(os.path.join(seat, "shared.txt"), "w") as fh:
        fh.write("written by hand\n")
    _t(seat, "add", "shared.txt")
    hand = _commit(seat, "Merge remote-tracking branch 'origin/main' into fix/hand")
    check("the hand-resolved fixture really conflicts",
          git(seat, "merge-tree", "--write-tree", reviewed2, main_c)[0], 1)
    check("the hand-resolved merge is a merge", len(parents_of(seat, hand)), 2)
    v, why, _, _ = answer(reviewed2, hand, main=main_c)
    check("a hand-resolved conflict merge answers FRESH-REVIEW", v, FRESH)
    check("it names the merge as not automatic",
          "not the automatic merge" in why, True)
    # an evil merge: no conflict, but the merge commit adds a line of its own
    _t(seat, "checkout", "-q", "-b", "main-quiet", main1)
    with open(os.path.join(seat, "other.txt"), "w") as fh:
        fh.write("main\n")
    _t(seat, "add", "other.txt")
    main_q = _commit(seat, "main: another file")
    _t(seat, "checkout", "-q", "-b", "fix/evil", reviewed2)
    _t(seat, "merge", "-q", "--no-ff", "--no-commit", main_q)
    with open(os.path.join(seat, "code.txt"), "a") as fh:
        fh.write("smuggled\n")
    _t(seat, "add", "code.txt")
    evil = _commit(seat, "Merge remote-tracking branch 'origin/main' into fix/evil")
    v, _, _, _ = answer(reviewed2, evil, main=main_q)
    check("a clean merge carrying a line of its own answers FRESH-REVIEW",
          v, FRESH)
    # the null control: the same merge, git's own result, carries
    _t(seat, "checkout", "-q", "-b", "fix/auto", reviewed2)
    _t(seat, "merge", "-q", "--no-ff", "-m", "Merge main into fix/auto", main_q)
    auto = _t(seat, "rev-parse", "HEAD").strip()
    v, _, _, _ = answer(reviewed2, auto, main=main_q)
    check("the same merge, git's automatic result, answers CARRY", v, CARRY)
    # A claim file (main's `merge=claimnotes`) is left out of the tree
    # comparison and must resolve to the pure union of both sides (or main's
    # driver output on them), as app_approve.sh --carry requires.
    _t(seat, "checkout", "-q", "-b", "main-claim", main_c)
    with open(os.path.join(seat, "claims.txt"), "w") as fh:
        fh.write("base-claim\nmain-claim\n")
    _t(seat, "add", "claims.txt")
    main_cl = _commit(seat, "main: a claim")
    _t(seat, "checkout", "-q", "-b", "fix/claim", main_c)
    _t(seat, "merge", "-q", "--no-ff", "-m", "Merge fix/hand", hand)
    with open(os.path.join(seat, "claims.txt"), "w") as fh:
        fh.write("base-claim\nbranch-claim\n")
    _t(seat, "add", "claims.txt")
    claimed = _commit(seat, "reviewed: a branch claim")

    def resolve_claims(name, text):
        _t(seat, "checkout", "-q", "-b", name, claimed)
        subprocess.run(["git", "-C", seat, "merge", "-q", "--no-ff", main_cl],
                       capture_output=True, env=_GIT_ENV)
        with open(os.path.join(seat, "claims.txt"), "w") as fh:
            fh.write(text)
        _t(seat, "add", "claims.txt")
        return _commit(seat, "Merge remote-tracking branch 'origin/main' into " + name)

    union = resolve_claims("fix/union", "base-claim\nbranch-claim\nmain-claim\n")
    dropped = resolve_claims("fix/dropped", "base-claim\nmain-claim\n")
    check("the claim fixture really conflicts",
          git(seat, "merge-tree", "--write-tree", claimed, main_cl)[0], 1)
    v, _, _, _ = answer(claimed, union, main=main_cl)
    check("a claim file resolved to the union of both sides answers CARRY",
          v, CARRY)
    v, why, _, _ = answer(claimed, dropped, main=main_cl)
    check("a claim file resolved dropping a line answers FRESH-REVIEW", v, FRESH)
    check("it names the claim file", "claims.txt" in why, True)

    # An automatic merge whose main side rewrote a context line of the
    # branch's own hunk: no resolution, but the change no longer sits where it
    # was reviewed, and app_approve.sh --carry refuses it (6dc025ec6's shape).
    _t(seat, "checkout", "-q", "-b", "main-ctx", main1)
    with open(os.path.join(seat, "ctx.txt"), "w") as fh:
        fh.write("a\nb\nc\nd\ne\nf\ng\nh\n")
    _t(seat, "add", "ctx.txt")
    ctx_base = _commit(seat, "main: a file of context")
    _t(seat, "checkout", "-q", "-b", "fix/ctx", ctx_base)
    with open(os.path.join(seat, "ctx.txt"), "w") as fh:
        fh.write("a\nb\nc\nd\nBRANCH\nf\ng\nh\n")
    _t(seat, "add", "ctx.txt")
    ctx_rev = _commit(seat, "reviewed: one line")
    _t(seat, "checkout", "-q", "main-ctx")
    with open(os.path.join(seat, "ctx.txt"), "w") as fh:
        fh.write("a\nb\nMAIN\nd\ne\nf\ng\nh\n")
    _t(seat, "add", "ctx.txt")
    ctx_main = _commit(seat, "main: a line beside the branch's")
    _t(seat, "checkout", "-q", "fix/ctx")
    _t(seat, "merge", "-q", "--no-ff", "-m", "Merge main into fix/ctx", ctx_main)
    ctx_merge = _t(seat, "rev-parse", "HEAD").strip()
    v, why, _, _ = answer(ctx_rev, ctx_merge, main=ctx_main)
    check("an automatic merge that rewrote the branch's hunk context answers "
          "FRESH-REVIEW", v, FRESH)
    check("it names the branch's own diff", "branch's own diff differs" in why,
          True)

    try:
        answer("0" * 40, merged)
        check("an unknown sha cannot decide", "no error", "Undecidable")
    except Undecidable:
        check("an unknown sha cannot decide", "Undecidable", "Undecidable")

    # R12-DESIGN-REVIEW-READINESS: --mode ciproxy and --mode ciproxy-fail (incl. dr-14)
    def bot_commit(parent, path, text, subject, email="41898282+github-actions[bot]@users.noreply.github.com"):
        _t(seat, "checkout", "-q", "--detach", parent)
        full = os.path.join(seat, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text)
        _t(seat, "add", path)
        who = {"GIT_%s_%s" % (r, k): x for r in ("AUTHOR", "COMMITTER")
               for k, x in (("NAME", "bot"), ("EMAIL", email))}
        subprocess.run(["git", "-C", seat, "commit", "-q", "--allow-empty", "-m", subject],
                       check=True, env={**_GIT_ENV, **who})
        return _t(seat, "rev-parse", "HEAD").strip()

    # ciproxy-fail: delivery row carries; fix:, ci:, claims:, merge, and empty range (anc != head) return FRESH
    _t(seat, "checkout", "-q", "-b", "fix/cp-fail", reviewed)
    row_ok = bot_commit(reviewed, "dev/programme/delivery/99.md", "| 99 |\n",
                        "record: the delivery row for #99", "70032254+tvofi@users.noreply.github.com")
    claims_drop_base = bot_commit(reviewed, "tests/golden/claimed_drift.txt", "a\nb\n", "fix: claims")
    claims_drop = bot_commit(claims_drop_base, "tests/golden/claimed_drift.txt", "a\n",
                             "claims: drop the claims main already carries after the main merge",
                             "70032254+tvofi@users.noreply.github.com")
    ci_drop = bot_commit(claims_drop_base, "tests/golden/claimed_drift.txt", "a\n",
                         "ci: drop inherited claims")
    check("ciproxy-fail: same head carries", answer(reviewed, reviewed, mode="ciproxy-fail")[0], CARRY)
    check("ciproxy-fail: delivery row passing app_approve carries", answer(reviewed, row_ok, mode="ciproxy-fail")[0], CARRY)
    check("ciproxy-fail: fix: commit returns FRESH-REVIEW", answer(reviewed, coded, mode="ciproxy-fail")[0], FRESH)
    check("ciproxy-fail: claims: drop returns FRESH-REVIEW", answer(claims_drop_base, claims_drop, mode="ciproxy-fail")[0], FRESH)
    check("ciproxy-fail: ci: drop inherited claims returns FRESH-REVIEW", answer(claims_drop_base, ci_drop, mode="ciproxy-fail")[0], FRESH)
    check("ciproxy-fail: main merge returns FRESH-REVIEW", answer(reviewed, merged, mode="ciproxy-fail")[0], FRESH)
    # dr-14: anc != head with empty <anc>..<head> --not <main> range (anc is behind main1 on main's own line)
    check("dr-14 ciproxy-fail: empty branch-only range with anc != head returns FRESH-REVIEW",
          answer(base, main1, main=main1, mode="ciproxy-fail")[0], FRESH)

    # ciproxy: closure scope expansion & P844 VERSION mismatch with claims
    _t(seat, "checkout", "-q", "-b", "main-cp", main1)
    with open(os.path.join(seat, "VERSION"), "w", encoding="utf-8") as fh:
        fh.write("1.0.0\n")
    with open(os.path.join(seat, ".gitattributes"), "w", encoding="utf-8") as fh:
        fh.write("tests/closures.json merge=ledgermerge\ntests/closures_recorded/** merge=ledgermerge\n"
                 "tests/golden/claimed_drift.txt merge=claimnotes\n")
    os.makedirs(os.path.join(seat, "tests", "golden"), exist_ok=True)
    with open(os.path.join(seat, "tests", "closures.json"), "w", encoding="utf-8") as fh:
        fh.write('{"closures": {"tests/a.py": ["code.txt"]}}\n')
    with open(os.path.join(seat, "tests", "closure.py"), "w", encoding="utf-8") as fh:
        fh.write(
            "import json, sys\nfrom pathlib import Path\n"
            "c = json.loads(Path('tests/closures.json').read_text())['closures']\n"
            "fs = sys.argv[sys.argv.index('--files')+1:]\n"
            "mode = 'full' if any(f in ('force_full', 'tests/closures.json') for f in fs) or 'FULL' in c else 'scoped'\n"
            "run = sorted(c) if mode == 'full' else sorted(k for k, v in c.items() if set(v) & set(fs))\n"
            "print(json.dumps({'mode': mode, 'run': run}))\n"
        )
    with open(os.path.join(seat, "tests", "golden", "claimed_drift.txt"), "w", encoding="utf-8") as fh:
        fh.write("base\n")
    _t(seat, "add", "VERSION", ".gitattributes", "tests")
    main_cp = _commit(seat, "main: version and closures")
    _t(seat, "checkout", "-q", "-b", "fix/cp-pass", main_cp)
    with open(os.path.join(seat, "code.txt"), "w", encoding="utf-8") as fh:
        fh.write("x\n")
    with open(os.path.join(seat, "tests", "golden", "claimed_drift.txt"), "w", encoding="utf-8") as fh:
        fh.write("base\nbranch\n")
    _t(seat, "add", "code.txt", "tests/golden/claimed_drift.txt")
    cp_anc = _commit(seat, "fix: code + claim")
    cp_same_scope = bot_commit(cp_anc, "tests/closures.json", '{"closures": {"tests/a.py": ["code.txt", "other.txt"]}}\n',
                               "ci: re-record closures")
    cp_expand = bot_commit(cp_anc, "tests/closures.json", '{"closures": {"tests/a.py": ["code.txt"], "tests/b.py": ["code.txt"]}}\n',
                           "ci: re-record closures")
    cp_new_full = bot_commit(cp_anc, "tests/closures.json", '{"closures": {"tests/a.py": ["code.txt"], "FULL": ["x"]}}\n',
                             "ci: re-record closures")
    _t(seat, "checkout", "-q", "-b", "main-cp-v2", main_cp)
    with open(os.path.join(seat, "VERSION"), "w", encoding="utf-8") as fh:
        fh.write("1.0.1\n")
    _t(seat, "add", "VERSION")
    main_v2 = _commit(seat, "main: bump version")
    _t(seat, "checkout", "-q", "-b", "fix/cp-v2", cp_anc)
    _t(seat, "merge", "-q", "--no-ff", "-m", "Merge main-cp-v2", main_v2)
    cp_v2 = _t(seat, "rev-parse", "HEAD").strip()
    check("ciproxy: ci: re-record closures with unchanged scope carries",
          answer(cp_anc, cp_same_scope, main=main_cp, mode="ciproxy")[0], CARRY)
    check("ciproxy: ci: re-record closures expanding scope returns FRESH-REVIEW",
          answer(cp_anc, cp_expand, main=main_cp, mode="ciproxy")[0], FRESH)
    check("ciproxy: ci: re-record closures introducing MODE: FULL returns FRESH-REVIEW",
          answer(cp_anc, cp_new_full, main=main_cp, mode="ciproxy")[0], FRESH)
    check("ciproxy: P844 VERSION change with claims returns FRESH-REVIEW",
          answer(cp_anc, cp_v2, main=main_v2, mode="ciproxy", receipt_main=main_cp)[0], FRESH)
    check("ciproxy: P844 matching receipt_main VERSION carries",
          answer(cp_anc, cp_v2, main=main_v2, mode="ciproxy", receipt_main=main_v2)[0], CARRY)
    # R2 regression: real tests/closure.py + tests/closures.json (no stub)
    real_tests = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tests")
    real_cl_py = os.path.join(real_tests, "closure.py")
    real_cl_json = os.path.join(real_tests, "closures.json")
    if os.path.isfile(real_cl_py) and os.path.isfile(real_cl_json):
        _t(seat, "checkout", "-q", "-b", "main-real-cl", main1)
        real_data = json.load(open(real_cl_json, encoding="utf-8"))
        os.makedirs(os.path.join(seat, "tests"), exist_ok=True)
        for s_rel in real_data["closures"]:
            s_path = os.path.join(seat, s_rel)
            os.makedirs(os.path.dirname(s_path), exist_ok=True)
            open(s_path, "a", encoding="utf-8").close()
        with open(os.path.join(seat, "tests", "closure.py"), "w", encoding="utf-8") as fh:
            fh.write(open(real_cl_py, encoding="utf-8").read())
        with open(os.path.join(seat, "tests", "closures.json"), "w", encoding="utf-8") as fh:
            json.dump(real_data, fh, indent=1, sort_keys=True)
        with open(os.path.join(seat, ".gitattributes"), "w", encoding="utf-8") as fh:
            fh.write("tests/closures.json merge=ledgermerge\ntests/closures_recorded/** merge=ledgermerge\n")
        target_f = "tools/audit/seat/head_ready.py"
        os.makedirs(os.path.join(seat, os.path.dirname(target_f)), exist_ok=True)
        with open(os.path.join(seat, target_f), "w", encoding="utf-8") as fh:
            fh.write("# base\n")
        _t(seat, "add", ".gitattributes", "tests", target_f)
        main_rcl = _commit(seat, "main: real closures")
        _t(seat, "checkout", "-q", "-b", "fix/rcl", main_rcl)
        with open(os.path.join(seat, target_f), "w", encoding="utf-8") as fh:
            fh.write("# changed\n")
        _t(seat, "add", target_f)
        rcl_anc = _commit(seat, "fix: head_ready change")
        same_data = json.loads(json.dumps(real_data))
        same_data["closures"]["tests/doc_claims.py"].append("unrelated_non_pr_file.txt")
        rcl_same = bot_commit(rcl_anc, "tests/closures.json", json.dumps(same_data, indent=1, sort_keys=True),
                              "ci: re-record closures")
        exp_data = json.loads(json.dumps(real_data))
        for k in ("tests/doc_claims.py", "tests/golden.py"):
            if target_f not in exp_data["closures"][k]:
                exp_data["closures"][k].append(target_f)
        rcl_exp = bot_commit(rcl_anc, "tests/closures.json", json.dumps(exp_data, indent=1, sort_keys=True),
                             "ci: re-record closures")
        check("ciproxy real tests/closure.py: unchanged scope carries across ci: re-record closures",
              answer(rcl_anc, rcl_same, main=main_rcl, mode="ciproxy")[0], CARRY)
        check("ciproxy real tests/closure.py: expanded scope returns FRESH-REVIEW across ci: re-record closures",
              answer(rcl_anc, rcl_exp, main=main_rcl, mode="ciproxy")[0], FRESH)

    print("review_carry self-test: %d checks, %d failed" % (checks, failures))
    return 0 if failures == 0 else 1


def main(argv):
    if not argv:
        sys.stderr.write("review_carry: CANNOT DECIDE: no arguments\n")
        return 2
    if argv[0] == "--self-test":
        return self_test()
    try:
        return run(argv)
    except Undecidable as exc:
        sys.stderr.write("review_carry: CANNOT DECIDE: %s\n" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
