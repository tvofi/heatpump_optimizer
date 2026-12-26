import os,shutil,subprocess as s,sys
H=os.path.expanduser("~"); F="custom_components/heatpump_optimizer/dhw_learning.py"; src=open(f"{H}/wt/{F}").read()
M=[("null","class StandbyCooling:","class StandbyCooling:"),("payload does not record the setting",'            "cooling_configured": self.standby.configured,\n',''),
("load ignores the edit","if rate is None or self.superseded(stored):","if rate is None:"),
("older store always gives way",'return stored.get("cooling_samples") == 0',"return True"),
("unreadable record counts as an edit","        except (TypeError, ValueError, OverflowError):\n            return False\n\n    def apply(","        except (TypeError, ValueError, OverflowError):\n            return True\n\n    def apply("),
("record saved at every start",'if "cooling_rate" in stored and stored.get("cooling_configured") != self.configured:','if "cooling_rate" in stored:'),
("reset forgets the setting","        self.configured = rate\n",""),
]
k=int(sys.argv[1])
for name,a,b in M[k::2]:
    assert src.count(a)==1,(name,src.count(a)); d=f"{H}/n{k}"; shutil.rmtree(d,ignore_errors=True)
    shutil.copytree(H+"/wt",d,ignore=shutil.ignore_patterns(".git","node_modules","mutation_ledger"),symlinks=True); open(f"{d}/{F}","w").write(src.replace(a,b))
    # the #4926 section alone: the file's preamble up to its first section, then the section, then the close
    t=open(d+"/tests/features_model.py").read(); i=t.index("# #4926: an edit of a setting"); PRE=os.environ["PRE"]; open(d+"/tests/one_section.py","w").write(PRE+t[i:])
    r=s.run([sys.executable,"tests/"+("one_section.py" if PRE else "features_model.py")],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True)
    bad=[l.strip()[:140] for l in (r.stdout+r.stderr).splitlines() if l.strip().startswith("FAIL")]
    print(name,"| rc",r.returncode,"|",len(bad),"failed",bad[:2],flush=True); shutil.rmtree(d,ignore_errors=True)
