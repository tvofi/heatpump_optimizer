#!/bin/bash
# G1_3: does the tree's only live-ruleset comparator (tools/policy/counts.mjs liveRequiredContexts +
# requiredContextsDrift, the `required-contexts` class policy-docs runs with GITHUB_TOKEN) notice a change to
# the two rulesets that carry no required context -- main-protect 22628467 (deletion, non_fast_forward) and
# release-tags-protect 23937752 (tag creation/update/deletion)?  A fake `gh` on PATH serves the three live
# rulesets as saved in $SCRATCH (ruleset_*.json) and a branch-rules view built from them; nothing touches GitHub.
# Key: number of drift messages requiredContextsDrift returns per arm.  Run from the tree root.
# Usage: bash G1_3.sh <scratch-dir>
set -u
S=${1:?scratch dir}; T=$(mktemp -d); mkdir -p "$T/bin" "$T/rs"
cp "$S"/ruleset_*.json "$T/rs/"
cat > "$T/bin/gh" <<'GH'
#!/usr/bin/env python3
import json, sys, os, glob
d = os.environ["FAKE_RS"]; path = sys.argv[2]
rs = {int(os.path.basename(p)[8:-5]): json.load(open(p)) for p in glob.glob(d + "/ruleset_*.json")}
if path.endswith("/rules/branches/main"):
    out = []
    for i, r in rs.items():
        if r["target"] != "branch": continue
        for rule in r["rules"]:
            out.append({**rule, "ruleset_source_type": "Repository", "ruleset_source": r["source"], "ruleset_id": i})
    print(json.dumps(out)); sys.exit(0)
i = int(path.rsplit("/", 1)[1]); print(json.dumps(rs[i]))
GH
chmod +x "$T/bin/gh"
cat > "$T/drive.mjs" <<'JS'
import { liveRequiredContexts, requiredContextsDrift } from './tools/policy/counts.mjs'
import fs from 'node:fs'
const fx = JSON.parse(fs.readFileSync('tools/policy/fixtures/required-contexts.json', 'utf8'))
const live = liveRequiredContexts()
const d = live ? requiredContextsDrift('fixture', fx, live) : null
console.log(JSON.stringify({ read: !!live, drift: d ? d.length : -1, objects: live ? Object.keys(live.objects) : [] }))
JS
cp "$T/drive.mjs" ./.g1_3_drive.mjs
arm() { # $1 label, $2 python edit over $T/rs
  rm -rf "$T/rs"; mkdir -p "$T/rs"; cp "$S"/ruleset_*.json "$T/rs/"
  [ -n "$2" ] && python3 -c "$2" "$T/rs"
  out=$(PATH="$T/bin:$PATH" FAKE_RS="$T/rs" node ./.g1_3_drive.mjs 2>/dev/null | tail -1)
  echo "# $1 $out"
  echo "$out" | python3 -c "import json,sys; print(json.load(sys.stdin)['drift'])"
}
E1='import json,sys;p=sys.argv[1]+"/ruleset_22628467.json";d=json.load(open(p));d["rules"]=[r for r in d["rules"] if r["type"]!="non_fast_forward"];json.dump(d,open(p,"w"))'
E2='import json,sys;p=sys.argv[1]+"/ruleset_23937752.json";d=json.load(open(p));d["enforcement"]="disabled";json.dump(d,open(p,"w"))'
E3='import json,sys;p=sys.argv[1]+"/ruleset_23698884.json";d=json.load(open(p));d["rules"][0]["parameters"]["dismiss_stale_reviews_on_push"]=True;json.dump(d,open(p,"w"))'
b=$(arm baseline ""); n1=$(arm drop_non_fast_forward_22628467 "$E1"); n2=$(arm disable_tag_ruleset_23937752 "$E2"); n3=$(arm null_flip_23698884_param "$E3")
for v in "$b" "$n1" "$n2" "$n3"; do echo "$v" | grep '^#'; done
B=$(echo "$b" | tail -1); N1=$(echo "$n1" | tail -1); N2=$(echo "$n2" | tail -1); N3=$(echo "$n3" | tail -1)
echo "RESULT baseline_drift=$B"
echo "RESULT detected_22628467_change=$([ "$N1" -gt "$B" ] && echo 1 || echo 0)"
echo "RESULT detected_23937752_change=$([ "$N2" -gt "$B" ] && echo 1 || echo 0)"
echo "RESULT null_detected_23698884_change=$([ "$N3" -gt "$B" ] && echo 1 || echo 0)"
echo "RESULT uncontrolled_rulesets=$(( 2 - $([ "$N1" -gt "$B" ] && echo 1 || echo 0) - $([ "$N2" -gt "$B" ] && echo 1 || echo 0) ))"
rm -f ./.g1_3_drive.mjs; rm -rf "$T"
