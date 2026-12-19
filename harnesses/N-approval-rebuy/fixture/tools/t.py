import subprocess
APPROVER_LOGIN = "hpo-approver[bot]"


def still_approved(reviews, reviewed, head):
    if reviewed != head:
        out = subprocess.run(["python3", "tools/audit/seat/review_carry.py", reviewed, head]).returncode
        if out:
            return False
    return any(r.get("commit_id") == reviewed for r in reviews)


def bot_at(reviews, h):
    return any(r.get("commit_id") == h and r["user"]["login"] == APPROVER_LOGIN for r in reviews)
