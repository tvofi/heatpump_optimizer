"""House 168 of gen_configs.json through two coordinator cycles; see gen_levels.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_levels
gen_levels.check(168)
