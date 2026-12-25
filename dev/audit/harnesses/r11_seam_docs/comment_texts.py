"""Companion to D5/s2/comments.py's false_units (which reads the facts, flat at both ends): each of its two false
units' claim TEXT against the fact it names, in the checkout it runs in.

    python3 -I dev/audit/harnesses/r11_seam_docs/comment_texts.py     (from a checkout root)
"""
import json, re, sys
from pathlib import Path
mmf = Path("docs/img/model/make_model_figures.py").read_text()
mcf = Path("docs/img/card/make_card_figures.mjs").read_text()
closure = Path("tests/closure.py").read_text()
closures = json.loads(Path("tests/closures.json").read_text())
in_except = "docs/img/model/make_model_figures.py" in closure
dc = next((v for k, v in closures["closures"].items() if k.endswith("doc_claims.py")), None)
in_closure = bool(dc) and "docs/img/model/make_model_figures.py" in json.dumps(dc)
says_unread = "nothing under ``tests/`` reads it" in mmf
print(f"RESULT fact_inert_except={int(in_except)} fact_in_doc_claims_closure={int(in_closure)}")
print(f"RESULT docstring_says_nothing_reads_it={int(says_unread)}")
mm_font = re.search(r'^FONT = "(.*)"', mmf, re.M) or re.search(r"^FONT = '(.*)'", mmf, re.M)
cf_font = re.search(r"^const FONT = `(.*)`;", mcf, re.M).group(1)
readme_hero_css = "font-family" in Path("README.md").read_text().split("## ", 1)[0]
says_readme = "matching the hero in README.md" in mcf
says_model = "make_model_figures.py's FONT" in mcf
print(f"RESULT fact_readme_hero_has_font_stack={int(readme_hero_css)} fact_font_equals_model_figures={int(bool(mm_font) and mm_font.group(1) == cf_font)}")
print(f"RESULT font_comment_says_readme_hero={int(says_readme)} font_comment_says_model_figures={int(says_model)}")
false = int(says_unread and in_except and in_closure) + int(says_readme and not readme_hero_css) \
      + int(says_model and not (bool(mm_font) and mm_font.group(1) == cf_font))
print(f"RESULT false_comment_texts={false}")
