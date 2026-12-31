"""Detached worktrees of HEAD for the on-disk drivers (tests/mutation_table.py clone_tree needs a checkout with no file removed).

metric: none (helper of diskdrive.py and typedrive.py)
cmd: imported, not run
expected: one complete tree per worker; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import subprocess
def add(dest):
    subprocess.run(["git", "worktree", "add", "--detach", "-q", str(dest), "HEAD"], check=True, stdout=subprocess.DEVNULL); return dest
def drop(dest): subprocess.run(["git", "worktree", "remove", "--force", str(dest)], check=False)
