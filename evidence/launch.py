# reviewer's launcher: main's #4674 removed const.PLATFORMS, which the finders' harnesses read
import sys, os, runpy
sys.path[:0]=[os.getcwd()+"/tests/hastub",os.getcwd()+"/tests",os.getcwd()+"/custom_components"]
import heatpump_optimizer as h
from heatpump_optimizer import const
if not hasattr(const,"PLATFORMS"): const.PLATFORMS=h.PLATFORM_LIST
sys.argv=sys.argv[1:]
sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0])))
runpy.run_path(sys.argv[0],run_name="__main__")
