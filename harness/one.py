import sys,os,json,runpy
sys.argv=["combi_loop.py",json.dumps(dict(kind=sys.argv[1],zones=2,climate="winter_cold",prices="winter_typical",arm="asis",solve_min=60,seed=int(sys.argv[2])))]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),"combi_loop.py"),run_name="__main__")
