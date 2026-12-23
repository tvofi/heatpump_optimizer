"""compare.py <head.json> <base.json> <main.json>: the texts byte for byte, and the planted control."""
import json, sys
docs = [json.load(open(p)) for p in sys.argv[1:4]]
for name, d in zip(("head", "merge-base", "main"), docs):
    print(name, "jinja2", d["jinja2"], "exit", d["exit"], "renders", len(d["renders"]),
          "autoescape", sorted({r["autoescape"] for r in d["renders"]}), "bare plant", repr(d["plant_bare"]),
          "special in values", d["special_chars_in_string_values"], "in texts", d["special_chars_in_texts"])
h = docs[0]
for name, o in zip(("merge-base", "main"), docs[1:]):
    same = [a.get("text") == b.get("text") and "text" in a for a, b in zip(h["renders"], o["renders"])]
    diff = [a != b for a, b in zip(h["planted"], o["planted"])]
    print(f"head vs {name}: identical {sum(same)}/{len(same)}; planted `a < b` in the data differs {sum(diff)}/{len(diff)}")
