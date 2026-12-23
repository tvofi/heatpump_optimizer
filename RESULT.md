head=cfd6c77fc547bbcf96dfb4e1c96b83611880307f
target=cfd6c77fc547bbcf96dfb4e1c96b83611880307f
main=6502411cdb458605dea7a4404789603bb46815ff
merged-tree=f90118f6599bc61be88bdcd2069904715bcac241
batch=1e65077b5379b26c579b1ccf117b8858494dfbc4
VERDICT: PASS

Composed from six part results. Parts a, b, c, e and f ran on batch e8b3a1104bdb6706290005d36cb725b74a6752c2; part d failed there on main's own class-ratchet red and was run again on 1e65077b5379b26c579b1ccf117b8858494dfbc4, which is that batch plus #4874.
The two trees differ only in:
dev/audit/config/class_ratchet.json
dev/programme/delivery/4874.md
tools/audit/classes/n_swallowed_failure.py

part a: batch e8b3a110 56758d9173ae90969daa74fb386b4aea19ba7b23 PASS
part b: batch e8b3a110 b87a6b91d0328ac170a80c86b032884856ddf3ff PASS
part c: batch e8b3a110 07ed1ea0182be0d6963946f28dade910b26f803c PASS
part e: batch e8b3a110 0dae88d9e6b2d929eb34ddcc7409892c1c58a94c PASS
part f: batch e8b3a110 0af4dc3616f0ebaeafe2aad606fff0901694817f PASS
part d: batch 1e65077b 7a631d709f06048a446dea17a175e5576b40ba06 PASS

