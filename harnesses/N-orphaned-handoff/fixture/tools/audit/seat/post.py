def owe(pr, sha):
    run([*ledger, "open", "postmerge-owed", str(pr), sha, "why"])
def clear(pr, sha):
    run([*ledger, "close", "postmerge-owed", str(pr), sha, "clean"])
def note():
    return "handoff-no-pr"
