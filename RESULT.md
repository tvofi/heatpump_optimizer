# RESULT: d2-next-reds2

head=4490adece5f72706bfc6c4f87c5b8e7d1ecb2b4d
target=4490adece5f72706bfc6c4f87c5b8e7d1ecb2b4d
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=6427c058c2fc9b649c63a12b0eaac5863dfaef59

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/structure.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_model.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py: NOT RUN
mypy-1: NOT RUN
mypy-2: NOT RUN
mypy-3: NOT RUN

NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
