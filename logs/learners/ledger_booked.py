"""priced() removal: compare only what reaches the books (paid price, returned costs, ledger rows), not the stretch tuples."""
src = open('<box>/w3/ledger_takeout.py').read().replace('for n, (name, edits)', 'for n, (name, edits) in []:#')
src = src.replace("out += flat([[p.hours, p.spot, p.fee, p.scenario_price, p.priced(), p.priced(scenario=True), p.priced(fee=False)] for p in parts])", "pass")
exec(src)
m = load(EDITS["priced: no-surplus return"], 4)
for tk, N in (("normal", 3000), ("zero", 500)):
    res = [cmp(case(base, i, "random", tk), case(m, i, "random", tk)) for i in range(N)]
    nums = [v for v in res if not isinstance(v, str)]
    print(f"priced removed, booked values only, total={tk} n={N}: shape/kind_changed={N-len(nums)} numeric_differ={sum(v>0 for v in nums)} max_rel={max(nums):.2g}")
