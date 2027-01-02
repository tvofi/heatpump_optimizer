# pick.py <group> <file> <ours|theirs|both|both-closed|drop-base|text> <note>: resolve the FIRST conflict region left in the file; with `text`
# the replacement is read from stdin (the token @EQ@ stands for a double equals sign, which the sending shell refuses bare).
# Appends what was done, and where, to out/resolutions.txt.
import sys
g, path, mode, note = sys.argv[1:5]
src = open(path, encoding="utf-8").read().split("\n")
i = next(k for k, l in enumerate(src) if l.startswith("<<<<<<< "))
j = next(k for k in range(i, len(src)) if src[k].startswith(">>>>>>> "))
parts, part = {"ours": [], "base": [], "theirs": []}, "ours"
for l in src[i + 1:j]:
    if part in ("ours",) and l.startswith("||||||| "): part = "base"
    elif part in ("ours", "base") and l in ("=" * 7,): part = "theirs"
    else: parts[part].append(l)
o, b = parts["ours"], parts["base"]
at = next((n for n in range(len(o) - len(b) + 1) if o[n:n + len(b)]==b), None)
new = {"ours": o, "theirs": parts["theirs"], "both": o + parts["theirs"],
       "both-closed": o + [src[j + 1], ""] + parts["theirs"],
       "drop-base": None if at is None else o[:at] + o[at + len(b):] + parts["theirs"]}.get(mode)
if mode in ("drop-base",) and new is None: sys.exit("base is not unchanged inside ours")
if mode.startswith("compose:"):  # compose:t1-2,o2 = theirs' lines 1-2, then ours' line 2 (b for the base side)
    new = []
    for tok in mode.split(":", 1)[1].split(","):
        a, _, z = tok[1:].partition("-")
        new += {"o": o, "t": parts["theirs"], "b": b}[tok[0]][int(a) - 1:int(z or a)]
if new is None: new = sys.stdin.read().replace("@EQ@", "=" * 2).rstrip("\n").split("\n")
open(path, "w", encoding="utf-8").write("\n".join(src[:i] + new + src[j + 1:]))
open("$F/out/resolutions.txt", "a").write(f"{g} {path}:{i + 1} HAND {mode} (ours={len(parts['ours'])} base={len(parts['base'])} theirs={len(parts['theirs'])} -> {len(new)} lines): {note}\n")
