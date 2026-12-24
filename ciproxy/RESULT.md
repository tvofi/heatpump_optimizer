VERDICT: PASS
head=37ae88a3abb304c3f3e25c144e370250000911cf
target=refs/heads/ciproxy/batchb-37ae88a3-typing
main=dc1c212439
tree=e3287af1585b5d81b001c4ad1a933f4cba4e950b

Planned commands:
- pip install --require-hashes --no-deps -r tests/requirements-typing.txt (venv, python 3.14): rc=0
- tests/typing_ruler.py --mypy: rc=0

Red checks (full lines of FAIL / error):
    | ~/typing/out/logs/typing_ruler.log:9:  ok   mypy exited 0 or 1 (clean, or errors found)
    | ~/typing/out/logs/typing_ruler.log:10:  ok   production-only by construction: every error line is under custom_components/heatpump_optimizer/
    | ~/typing/out/logs/typing_ruler.log:12:########## errors by module (reported, not ratcheted) ##########
    | ~/typing/out/logs/typing_ruler.log:13:  ok   errors did not grow
