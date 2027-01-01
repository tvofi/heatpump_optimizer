p="pass2.py"; s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
rep('def chunk(st, script, sites, k, batch):\n    """A forked run of `script` over `sites`; its rows go to rows.jsonl as they come."""',
'''def chunk(st, script, sites, k, batch, second=False):
    """A forked run of `script` over `sites`; its rows go to rows.jsonl as they come. In the second pass a
    script that never executes the line counts as letting it live (method `unreached`): a site every script
    lets live is run again in processes of its own before it is called a finding."""''')
rep('''            R.append(W + "rows.jsonl", tag(dict(json.loads(l), batch=batch)))
''','''            r = dict(json.loads(l), batch=batch)
            if second and r["status"] == "unreached" and script != "tests/entities.py":
                r.update(status="survived", method="unreached", check="")
            R.append(W + "rows.jsonl", tag(r))
''')
rep("got[a:a + CHUNK[s]], k, batch)","got[a:a + CHUNK[s]], k, batch, True)")
open(p,"w").write(s)
