"""The new top-level options key on the base: ignored or refused? And E3 for a group whose room has a plain thermometer."""
import os, sys
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub")]
from custom_components.heatpump_optimizer.entry_config import EntryConfig
a = EntryConfig.from_mapping({}); b = EntryConfig.from_mapping({"bare_valves": {"valve.bed": {"curve": "linear", "proof": None}}}); print("an unknown top-level key: ignored," , "config equal:", a==b)
