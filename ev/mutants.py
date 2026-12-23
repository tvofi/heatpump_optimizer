"""Reviewer's mutants: one edit per copy of tools/audit/seat, its self-test run, the red arms named."""
import shutil, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SRC=Path(sys.argv[1]); W=Path(sys.argv[2])
M=[
("cg-null","content_guard.py",None,None),
("cg-deleted-branch-vouches","content_guard.py",'if "refs/heads/" + ref.removeprefix(pre) in live]',']'),
("cg-messages-unread","content_guard.py","elif messages and kind in (b\"commit\", b\"tag\"):","elif False:"),
("cg-old-lines-kept","content_guard.py","found = [x for x in found if x[1] not in before.get(x[0], ((), False))[0]]","pass"),
("cg-hook-exits-0","content_guard.py","return 1 if out else 0\n\n\ndef install","return 0\n\n\ndef install"),
("cg-tooldir-exempt-gone","content_guard.py",'if c != "local-tool-path"]',']'),
("cg-word-exemption-removed (mine)","content_guard.py",'if not (word and c == "listed-word"):','if True:'),
("cg-word-exemption-always (mine)","content_guard.py",'if not (word and c == "listed-word"):','if c != "listed-word" or not before:'),
("cg-url-remote/have dropped (mine)","content_guard.py","[*known, *have]","[*known]"),
("cg-gzip-unread (mine)","content_guard.py","raw = gzip.decompress(raw)","pass"),
("cg-paths-unread (mine)","content_guard.py","lines.append((path, path))","pass"),
("cg-withheld-path-echoed (mine)","content_guard.py","'(name withheld)' if c == 'listed-word' or rp.leaks(path, ident) else path","path"),
("os-null","origin_scan.py",None,None),
("os-old-finding-not-carried","origin_scan.py",'lines = sorted({*old["lines"], *lines})','pass'),
("os-silent-remote-clean","origin_scan.py","        return 2\n    ident","        return 0\n    ident"),
("os-ancestor-test-dropped (mine)","origin_scan.py","capture_output=True).returncode == 0:\n                lines = sorted","capture_output=True).returncode >= 0:\n                lines = sorted"),
]
def one(i):
    n,f,a,b=M[i]; d=W/str(i)/"tools/audit/seat"; d.mkdir(parents=True)
    for x in ("content_guard.py","ref_privacy.py","origin_scan.py"): shutil.copy(SRC/x,d/x)
    if a is not None:
        s=(d/f).read_text(); assert s.count(a)==1,(n,s.count(a)); (d/f).write_text(s.replace(a,b))
    r=subprocess.run([sys.executable,"-I",str(d/f),"--self-test"],capture_output=True,text=True,timeout=100)
    red=[l[5:120] for l in r.stdout.splitlines() if l.startswith("FAIL")]
    return f"{'KILLED ' if r.returncode else 'PASSES '} {n}: {red[:3] or r.stderr.strip()[-120:]}"
with ThreadPoolExecutor(4) as ex:
    for l in ex.map(one,range(len(M))): print(l)
