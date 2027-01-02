import sys
p = sys.argv[1]; s = open(p).read()
old = "    return days.flatMap(zoned).concat(planned.filter((p) => !(parseStamp(p) < through)));"
assert s.count(old) in (1,)
new = """    // Left of the clock is the record, right of it the plan: a quarter not recorded yet is an empty row, which ends every line.
    const now = Math.floor(Date.now() / PLAN_STEP_MS) * PLAN_STEP_MS;
    const open = [];
    for (let t = through; t < Math.min(now, this.span[1]); t += PLAN_STEP_MS) open.push({ t: new Date(t).toISOString() });
    return days.flatMap(zoned).concat(open, planned.filter((p) => !(parseStamp(p) < Math.max(through, now))));"""
open(p, "w").write(s.replace(old, new))
