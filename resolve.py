# resolve.py <group> <file>...: resolve the conflict regions of a file (zdiff3 markers) that a rule can resolve, leave the rest for a hand.
# Rules, in order; each prints one line, so the record of what was kept is the run's own output:
#   BESIDE      the base block sits unchanged inside one side (that side only added lines around it): the other side's version of the
#               block is put in its place, the added lines stay
#   KEPT-BOTH   the base side is empty (both put lines at the same place) and no top-level name is defined twice: ours, then theirs
#   NAMES       every line is an import's name list: the names are merged as sets, three ways (a name one side dropped stays dropped)
#   DROPPED     one side removed (or moved away) a block the other edited: the removal is taken, and the edit it swallows is written
#               to out/dropped.txt -- it is owed to wherever the block went
#   SHRUNK      as DROPPED, where one side replaced the block by a quarter of it or less (a call to the block's new owner)
#   UNREAD      outside custom_components/, lines both sides rewrote: the incoming side, unread -- a trial's shortcut, never a resolution
# A .py result that no longer parses is not written.
import difflib, json, os, re, sys
g = sys.argv[1]
SEP = "=" * 7
TOP = re.compile(r"^(?:def |class |async def )?(\w+)(?=\(|:| =|$)")
def tops(ls):
    return {m.group(1) for l in ls if l[:1].strip() and (m := TOP.match(l)) and (l.startswith(("def ", "class ", "async def ")) or " = " in l[:80])}
def inside(o, b):
    return next((n for n in range(len(o) - len(b) + 1) if o[n:n + len(b)]==b), None) if b else None
def names(ls, bare_ok):
    mods = {}
    for l in ls:
        s = l.strip()
        if not s: continue
        m = re.match(r"from (\S+) import ([\w ,]+)$", s)
        if m: key, rest = m.group(1), m.group(2)
        elif bare_ok and re.fullmatch(r"[\w ,]+,", s): key, rest = "", s
        else: return None
        mods.setdefault(key, []).extend(n.strip() for n in rest.split(",") if n.strip())
    return mods
def merged_names(o, b, t, indent):
    out = []
    for key in list(o) + [k for k in t if k not in o]:
        O, B, T = o.get(key, []), b.get(key, []), t.get(key, [])
        R = [n for n in O if not (n in B and n not in T)] + [n for n in T if n not in O and n not in B]
        if sorted(O)==O: R = sorted(R)
        if R: out.append(indent + (f"from {key} import " + ", ".join(R) if key else ", ".join(R) + ","))
    return out
for path in sys.argv[2:]:
    try:
        src = open(path, encoding="utf-8").read().split("\n")
    except (OSError, UnicodeDecodeError) as e:
        print(f"{g} {path}: LEFT unreadable {e}"); continue
    out, probe, notes, drops, i, left = [], [], [], [], 0, 0
    while i < len(src):
        if not src[i].startswith("<<<<<<< "):
            out.append(src[i]); probe.append(src[i]); i += 1; continue
        j, parts, part = i + 1, {"ours": [], "base": [], "theirs": []}, "ours"
        while not src[j].startswith(">>>>>>> "):
            if part in ("ours",) and src[j].startswith("||||||| "): part = "base"
            elif part in ("ours", "base") and src[j] in (SEP,): part = "theirs"
            else: parts[part].append(src[j])
            j += 1
        ours, base, theirs = parts["ours"], parts["base"], parts["theirs"]
        show = lambda ls: " / ".join(l.strip()[:80] for l in ls[:2]) + (" ..." if len(ls) > 2 else "")
        where, new, py = f"{g} {path}:{len(out) + 1}", None, path.endswith(".py")
        same = tops(ours) & tops(theirs) if py else set()
        in_import = py and any(l.startswith("from ") and l.rstrip().endswith("import (") for l in out[-60:]) and not any(l.strip().startswith(")") for l in out[-60:][max((n for n, l in enumerate(out[-60:]) if l.rstrip().endswith("import (")), default=0):])
        no, nb, nt = (names(x, in_import) for x in (ours, base, theirs)) if py else (None, None, None)
        at_o, at_t = inside(ours, base), inside(theirs, base)
        if base and at_o is not None:
            new = ours[:at_o] + theirs + ours[at_o + len(base):]
            notes.append(f"{where} BESIDE ours only added {len(ours) - len(base)} line(s) around the block, theirs' version of it ({len(theirs)} for {len(base)} lines) is taken | ours adds: {show(ours[:at_o] + ours[at_o + len(base):])} | theirs: {show(theirs)}")
        elif base and at_t is not None:
            new = theirs[:at_t] + ours + theirs[at_t + len(base):]
            notes.append(f"{where} BESIDE theirs only added {len(theirs) - len(base)} line(s) around the block, ours' version of it ({len(ours)} for {len(base)} lines) is taken | theirs adds: {show(theirs[:at_t] + theirs[at_t + len(base):])} | ours: {show(ours)}")
        elif not base and ours and theirs and not same:
            new = ours + theirs
            notes.append(f"{where} KEPT-BOTH ours+{len(ours)} theirs+{len(theirs)} | ours: {show(ours)} | theirs: {show(theirs)}")
        elif no is not None and nb is not None and nt is not None and (no or nt):
            new = merged_names(no, nb, nt, re.match(r"\s*", (ours or theirs)[0]).group(0))
            notes.append(f"{where} NAMES merged three ways: {show(new)}")
        elif base and (not theirs or not ours):
            gone, kept = ("theirs", ours) if not theirs else ("ours", theirs)
            new = []
            diff = [l for l in difflib.unified_diff(base, kept, "base", "edited", n=0, lineterm="") if not l.startswith(("---", "+++"))]
            drops.append(f"##### {where}: {gone} removed this block of {len(base)} lines; the other side's edit of it is dropped here and owed where the block went\n" + "\n".join(diff) + "\n")
            notes.append(f"{where} DROPPED {gone} removed the block ({len(base)} lines), the other side's edit of it ({sum(l[:1] in '+-' for l in diff)} changed lines) is swallowed: see dropped.txt")
        small = theirs if len(theirs) * 4 <= len(base) else ours if len(ours) * 4 <= len(base) else None
        if new is None and len(base) >= 8 and small is not None:
            gone, kept = ("theirs", ours) if small is theirs else ("ours", theirs)
            new = small
            diff = [l for l in difflib.unified_diff(base, kept, "base", "edited", n=0, lineterm="") if not l.startswith(("---", "+++"))]
            drops.append(f"##### {where}: {gone} replaced this block of {len(base)} lines by {len(small)} (a move to a new owner); the other side's edit of the old block is dropped here and owed to the new owner\n" + "\n".join(diff) + "\n")
            notes.append(f"{where} SHRUNK {gone} replaced {len(base)} lines by {len(small)}: {show(small)} | the other side's edit of the old block ({sum(l[:1] in '+-' for l in diff)} changed lines) is swallowed: see dropped.txt")
        if new is None and ours and theirs and not path.startswith("custom_components/"):
            new = theirs
            notes.append(f"{where} UNREAD outside the package both sides rewrote the same lines (ours={len(ours)} base={len(base)} theirs={len(theirs)}): the incoming side is taken unread | ours: {show(ours)} | theirs: {show(theirs)}")
        if new is None and os.environ.get("COARSE"):
            new = theirs
            notes.append(f"{where} COARSE the incoming side is taken unread (ours={len(ours)} base={len(base)} theirs={len(theirs)})" + (f" BOTH DEFINE {sorted(same)}" if same else ""))
        if new is None:
            left += 1
            notes.append(f"{where} LEFT ours={len(ours)} base={len(base)} theirs={len(theirs)}" + (f" BOTH DEFINE {sorted(same)}" if same else ""))
            out += src[i:j + 1]; probe += ours
        else:
            out += new; probe += new
        i = j + 1
    try:
        if py: compile("\n".join(probe), path, "exec")
        if path.endswith(".json") and not left: json.loads("\n".join(out))
    except (SyntaxError, ValueError) as e:
        print(f"{g} {path}: LEFT the rules' result does not parse ({e}); file untouched"); continue
    open(path, "w", encoding="utf-8").write("\n".join(out))
    if drops: open("$F/out/dropped.txt", "a").write("\n".join(drops))
    print("\n".join(notes))
