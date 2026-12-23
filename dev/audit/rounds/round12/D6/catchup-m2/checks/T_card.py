"""D6.M2 group T: menu paths the card prints in five languages, against the options menu titles of that language."""
import json, re, subprocess
from lib import claim, ROOT
from T import _load, LANGS, PKG

CARD = PKG + "www/heatpump-optimizer-card.js"
_JS = ('const s=require("fs").readFileSync(process.argv[1],"utf8");const a=s.indexOf("const STRINGS = {");'
       'const b=s.indexOf("\\nconst DEFAULTS = {");console.log(JSON.stringify(Function(s.slice(a,b)+"\\nreturn STRINGS")()))')
C = json.loads(subprocess.check_output(["node", "-e", _JS, str(ROOT / CARD)]))


def _titles(lang):
    return {v for k, v in _load(lang).items() if k.startswith("options/") and (k.endswith("/title") or "/menu_options/" in k or k.endswith("/name"))}


for _l in LANGS:
    _root = C[_l]["advisor.step_tuning"].split("→")[0].strip()
    for _k, _v in C[_l].items():
        if not _k.startswith("advisor.step_"):
            continue
        _segs = [x.strip() for part in re.split(r", (?:then|sedan|dann|derefter|deretter|sitten) ", _v) for x in part.split("→")]
        _segs = [x for x in _segs if x != _root]
        def _f(segs=_segs, lang=_l):
            return [s for s in segs if s in _titles(lang)]
        _f.__name__ = f"path_{_l}_{_k.split('.')[-1]}"
        claim(CARD, _v, _segs, "translations:options titles")(_f)
