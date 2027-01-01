import collections, json, re

W = "@ROOT@/work/"
rows = [json.loads(l) for l in open(W + "rows.jsonl")]
fk = [r for r in rows if r["method"] == "fork" and r["status"] == "killed"]
tb = [r for r in fk if r["check"].startswith("traceback")]
print("forked kills", len(fk), "by traceback", len(tb))
print(collections.Counter(re.sub(r"\(.*", "", r["check"]) for r in tb).most_common(15))
aio = re.compile(r"inside a task|event loop|different loop|Runner\.run|cancel scope|current task|asyncio|coroutine|Future|Bad file descriptor|Broken ?[Pp]ipe|EOFError|ConnectionReset|child process|multiprocessing")
h = [r for r in fk if aio.search(r["check"])]
print("fork-environment signatures", len(h))
for (s, c), n in collections.Counter((r["script"][6:-3], r["check"][:130]) for r in h).most_common(14):
    print("  ", n, s, c)
print("runtime/OS errors", [(n, k) for k, n in collections.Counter(re.sub(r"\(.*", "", r["check"]) for r in tb if re.search(r"RuntimeError|OSError|UpdateFailed|Timeout|ConfigEntryNotReady", r["check"])).most_common()])
