import glob, json, os, sys
from jsonschema import Draft7Validator
repo, d = sys.argv[1], sys.argv[2]
sch = json.load(open(os.path.join(repo, "dev/audit/config/finding.schema.json")))
v = Draft7Validator({"definitions": sch["definitions"], "$ref": "#/definitions/finding"})
bad = 0
for f in sorted(glob.glob(os.path.join(d, "D*.json"))):
    errs = [e.message[:200] for e in v.iter_errors(json.load(open(f)))]
    bad += bool(errs)
    print(os.path.basename(f), "PASS" if not errs else "FAIL " + " ; ".join(errs))
print(f"validator: jsonschema Draft7, {len(glob.glob(os.path.join(d,'D*.json')))} files, {bad} failing")
