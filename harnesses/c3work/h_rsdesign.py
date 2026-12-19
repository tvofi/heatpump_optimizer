# units of roster_sync citing the orch-machinery design's rules (B<n>, section 6.4) while neither its path nor its commit resolves here
import sys, re, subprocess, os
sys.path.insert(0, "tools/audit"); import text_ledger as tl
p = sys.argv[1]
path_ok = os.path.exists("dev/audit/design/orch-machinery/DESIGN.md")
sha_ok = subprocess.run(["git", "cat-file", "-e", "09174d94^{commit}"], capture_output=True).returncode == 0
src = open(p).read()
pointer = "dev/audit/design/orch-machinery/DESIGN.md" in src
units = [u for u in tl.units_of("tools/audit/seat/roster_sync.py", src, "D5")
         if re.search(r"design 6\.4|design's B\d|design B\d|\(B11\)", u[3])]
print(len(units) if not (path_ok or sha_ok) and (units and (pointer or True)) else 0)
