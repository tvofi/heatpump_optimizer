import sys; sys.argv=["arch_score.py","--stored"]
src=open("tests/arch_score.py").read()
if len(sys.argv)>1 and __import__("os").environ.get("FIX"):
    a='"class HeatPumpOptimizerCoordinator:\\n    def __init__(self):\\n        self.x = 1\\n\\n"\n                "    async def _async_update_data(self):\\n        return self.x\\n"'
    assert src.count(a)==1, src.count(a)
    src=src.replace(a, a.replace('"class HeatPumpOptimizerCoordinator:','"from homeassistant.helpers.update_coordinator import DataUpdateCoordinator\\n\\n\\nclass HeatPumpOptimizerCoordinator(DataUpdateCoordinator):',1))
import os
sys.path[:0]=[os.path.abspath("tests")]
g={"__name__":"archscore_part","__file__":os.path.abspath("tests/arch_score.py")}
exec(compile(src,g["__file__"],"exec"),g)
g["dead_public_names"]()
