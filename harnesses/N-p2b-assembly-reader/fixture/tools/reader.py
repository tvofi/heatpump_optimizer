PATHS = (".github/workflows/ci.yml",)
def umbrella(runs):
    return [r for r in runs if r.get("path") in PATHS or r["path"] == ".github/workflows/ci.yml"]
def jobs(doc):
    return [j for j in doc["jobs"] if j.get("name") == "gate"]
def sarif(doc):
    return doc["runs"][0]["tool"]["driver"]["name"] == "CodeQL"
