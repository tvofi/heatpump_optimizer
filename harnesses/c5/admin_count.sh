#!/usr/bin/env bash
# The admin-services comment block in tests/features_surface.py states how many
# actions the admin gate covers; count the async_register_admin_service calls
# in services.py and the entries of the test's own _ad_admin table.
ROOT="${1:-.}"
python3 -I - "$ROOT" <<'PY'
import re, sys, pathlib
root = pathlib.Path(sys.argv[1])
t = (root / "tests/features_surface.py").read_text()
blk = re.search(r"# R11-OWNER-HACS-ADMIN-SERVICES.*?# -{20,}", t, re.S).group(0)
blk = " ".join(l.lstrip("# ") for l in blk.splitlines())
words = {"six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}
m = re.search(r"read off the registry, is the (\w+)", blk)
stated = words.get(m.group(1), -1) if m else -1
svc = (root / "custom_components/heatpump_optimizer/services.py").read_text()
registered = len(re.findall(r"^\s*async_register_admin_service\(", svc, re.M))
tbl = re.search(r"_ad_admin = \{(.*?)\n\}", t, re.S).group(1)
table = len(re.findall(r'^\s*"\w+":', tbl, re.M))
print(f"stated={stated} registered={registered} test_table={table}")
print(f"RESULT gated_count_mismatch={int(stated != registered)}")
PY
