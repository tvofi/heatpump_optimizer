import subprocess, sys, shutil, filecmp
wt, orig = sys.argv[1], sys.argv[2]
f = wt + "/tests/replay.py"
src = open(orig).read()
OLD = '    header = "\\n  replay:\\n"\n'
M = {
 "regex_back": (OLD, '    m = re.search(r"\\n  replay:\\n(?:    .*\\n|[ \\t]*\\n)*?    timeout-minutes: (\\d+)\\n", workflow)\n    return int(m.group(1)) if m else None\n' + OLD),
 "blank_ends_job": ('if not line.startswith("    ") and line.strip(" \\t"):', 'if not line.startswith("    "):'),
 "first_header_only": ("start = workflow.find(header, start + 1)", "start = -1"),
 "no_job_end": ('            if not line.startswith("    ") and line.strip(" \\t"):\n                break\n', ''),
 "strip_spaces_only": ('line.strip(" \\t")', 'line.strip(" ")'),
 "search_not_fullmatch": ("_REPLAY_CAP_LINE.fullmatch(line)", "_REPLAY_CAP_LINE.match(line)"),
 "startswith_3sp": ('line.startswith("    ")', 'line.startswith("   ")'),
}
code = '''
import replay
r=replay.controls(); f=[x for x in r if not x[1]]
print("FAILS", [(x[0],x[2][:60]) for x in f])
'''
for name,(a,b) in M.items():
    assert src.count(a)==1, name
    open(f,"w").write(src.replace(a,b))
    p = subprocess.run([sys.executable,"-c",code],cwd=wt,env={"PYTHONPATH":"tests/hastub:tests","PATH":"/usr/bin:/bin"},capture_output=True,text=True,timeout=180)
    c = subprocess.run([sys.executable,"-I",sys.argv[3],wt],capture_output=True,text=True,timeout=180)
    print(name, "|", (p.stdout.strip() or p.stderr.strip()[-200:]), "| corpus:", c.stdout.strip(), "rc", c.returncode, flush=True)
    shutil.copy(orig,f)
print("RESTORED", filecmp.cmp(orig,f,shallow=False))
