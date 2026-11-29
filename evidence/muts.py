import sys
M = {
 "M17": ("front=a.front, only=a.only)", "front=a.front)"),
 "M18": ("        except Stop as s:\n            code, line = None, s.why", "        except KeyError as s:\n            code, line = None, str(s)"),
 "R1_noOnGreen": ("READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK) + READMIT_ON_GREEN", "READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK)"),
 "R2_headredcls": ('cls=CI_TIMEOUT if red == ["TIMEOUT"] else None)', 'cls=CI_TIMEOUT if "TIMEOUT" in red else None)'),
 "R3_landcls": ('raise Stop("approve", "head moved", cls=HEAD_MOVED)', 'raise Stop("approve", "head moved")'),
 "R4_mandatecls": ('"head moved before the mandate approval", cls=HEAD_MOVED)', '"head moved before the mandate approval")'),
 "R5_carryrc": ("return None if code == 0 else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict", "return None if code in (0, 2) else (\n            f\"readmit: [{cls}] skip at this verdict; the verdict"),
 "R6_nofetch": ('        self.run(["git", "fetch", "-q", "origin", self.base, v, h])\n', ''),
 "R7_onmain": ("return classify_cmd(self, h, pr, False)", "return classify_cmd(self, h, pr, True)"),
 "R8_greenwait": ("        if code != 0:\n            return (f\"readmit: [{cls}]", "        if code not in (0, 3):\n            return (f\"readmit: [{cls}]"),
 "R9_onlyignored": ("others = [] if only else t.ready_batch", "others = t.ready_batch"),
 "R10_nosha": ("        if not is_sha(h):\n            return f\"readmit:", "        if False:\n            return f\"readmit:"),
 "R11_verdictmatch": ("if rec.get(\"state\") != \"skipped\" or str(item.get(\"verdict\") or \"\") != str(rec.get(\"verdict\") or \"\"):", "if rec.get(\"state\") != \"skipped\":"),
 "R13_carriedcls": ('"head moved before the carried approval", cls=HEAD_MOVED)', '"head moved before the carried approval")'),
 "R12_fourapproval": ("        if code != 0:\n            return (f\"readmit: [{cls}]", "        if code not in (0, 4):\n            return (f\"readmit: [{cls}]"),
 "R14_ongreenguard": ("        if cls not in READMIT_ON_GREEN:\n            return None\n", "        if False:\n            return None\n"),
 "R16_preflightpass": ('return None if status == "PASS" else f"{step}: {why} (the pre-flight park', 'return None if True else f"{step}: {why} (the pre-flight park'),
 "R17_mainmovedcls": ("READMIT_ON_GREEN = (CI_TIMEOUT, MAIN_MOVED, HEAD_MOVED)", "READMIT_ON_GREEN = (CI_TIMEOUT, HEAD_MOVED)"),
 "R18_readmitnoop": ("            why = t.readmit_refusal(item, queue_seen_read(t.state).get(str(pr)) or {})\n", "            pass\n"),

}
name, path = sys.argv[1], sys.argv[2]
if name == "NULL": sys.exit(0)
a, b = M[name]
s = open(path).read()
n = s.count(a)
assert n == 1, (name, n)
open(path, "w").write(s.replace(a, b))
