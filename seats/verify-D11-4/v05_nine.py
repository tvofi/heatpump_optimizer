"""v05_nine.py: the nine jobs of D11-s3-05 and the edit that empties them together (finder's jobs.edit)."""
NINE=['dependabot-automerge.yml:arm','dependency-graph.yml:check','dependency-graph.yml:submit','governance.yml:wave-script','ha-typing-bump.yml:check','hassfest.yml:hassfest','kernel-points.yml:kernel-points','nightly.yml:nightly-gate','nightly.yml:nightly-gate-record']
def empty(c, names=NINE):
    import jobs as J
    for f in sorted({n.split(':')[0] for n in names}):
        p=f'{c}/.github/workflows/{f}'; s=open(p).read(); open(p,'w').write(J.edit(s,[n.split(':')[1] for n in names if n.startswith(f+':')],'empty'))
