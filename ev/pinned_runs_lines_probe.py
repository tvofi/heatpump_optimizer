import re,shlex,sys; from pathlib import Path
sys.path.insert(0,"tools/pr"); import ci_predict as c
t=Path(sys.argv[1]).read_text()
for job in c.restore_jobs(t):
    body="\n".join(l for l in c.job_text(t,job).splitlines() if not l.lstrip().startswith("#")).replace("\\\n"," ")
    for prog,rest in re.findall(r"(?:node|python3(?: -I)?|bash)\s+([\w./-]+\.(?:mjs|py|sh))([^;&|\n]*)",body):
        rest=rest.split(">")[0]
        try: shlex.split(rest)
        except ValueError as e: print(job,prog,"|",rest.strip()[:110])
