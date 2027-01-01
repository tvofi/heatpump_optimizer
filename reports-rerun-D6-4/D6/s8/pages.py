"""Document probes for claims.py: links, YAML examples and pictures of docs/dashboard-card.md.
Pictures: `picture` compares what a caption says is drawn with pictures.json, the text read off each PNG by
eye, and holds only while the PNG still has the recorded sha256. `figure` draws the SVG figures again in a
temporary copy of the tree and compares the texts in them."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
DOC = Path("docs/dashboard-card.md")
CARD = Path("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js")


def _slug(h):
    return re.sub(r"[^\w\- ]", "", re.sub(r"[`*]", "", h).strip().lower()).replace(" ", "-")


def anchor(target):
    """A relative link's file and heading exist."""
    name, _, frag = target.partition("#")
    path = DOC.parent / name if name else DOC
    heads = {_slug(l.lstrip("#")) for l in path.read_text(encoding="utf-8").splitlines() if re.match(r"#+ ", l)}
    return frag in heads and target in DOC.read_text(encoding="utf-8"), f"{path}#{frag}: heading present {frag in heads}"


@lru_cache(None)
def _blocks():
    import yaml
    out = [yaml.safe_load(b) for b in re.findall(r"```yaml\n(.*?)```", DOC.read_text(encoding="utf-8"), re.S)]
    return [b for b in out if isinstance(b, dict) and "heatpump" in str(b.get("type", ""))]


def yaml_examples():
    """Every option and series key of every card example is one the card reads."""
    src = re.sub(r"(?m)^\s*//.*$|/\*[\s\S]*?\*/", "", CARD.read_text(encoding="utf-8"))
    keys = {k for b in _blocks() for k in b if k != "type"} | {k for b in _blocks() for k in (b.get("series") or {})}
    bad = sorted(k for k in keys if not re.search(rf"(?:onfig|cfg|c)\??\.{k}\b|[\"']{k}[\"']", src))
    return bool(keys) and not bad, f"{len(_blocks())} examples, keys {sorted(keys)}; not read by the card: {bad}"


def picture(name, *phrases):
    """Each phrase stands for something the caption says the picture shows."""
    p = json.loads((HERE / "pictures.json").read_text(encoding="utf-8"))[name]
    for f, h in p["sha256"].items():
        if hashlib.sha256(Path(f).read_bytes()).hexdigest()[:16] != h: return True, f"{f} has changed since it was read"
    lack = [x for x in phrases if x not in p["text"]]
    return not lack, f"{name} shows: {p['text'][:260]}; not in it: {lack}"


@lru_cache(None)
def _drawn():
    d = Path(tempfile.mkdtemp(prefix="hpo-fig-", dir="/tmp"))
    for x in ("tests", "docs", "custom_components", "tools"): shutil.copytree(x, d / x, ignore=shutil.ignore_patterns("__pycache__", "rounds"))
    env = {**os.environ, "PYTHONPATH": "tests/hastub"}
    runs = [subprocess.Popen([sys.executable, "tests/plan_view.py"], cwd=d, env={**env, **e}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for e in ({"HPO_PLANDATA": str(d / "a.json")}, {"HPO_PLANDATA": str(d / "b.json"), "HPO_PLAN_TWO_ZONE": "1"})]
    [r.wait() for r in runs]
    subprocess.run(["node", "docs/img/card/make_card_figures.mjs"], cwd=d, env={**env, "HPO_PLANDATA": str(d / "a.json"), "HPO_PLANDATA_TWO_ZONE": str(d / "b.json")}, check=True, capture_output=True)
    subprocess.run(["node", "tests/setup_qa_render.mjs"], cwd=d, env={**env, "HPO_PLANDATA": str(d / "a.json"), "HPO_QA_OUTDIR": "docs/img/model", "HPO_QA_PREFIX": "hydronic-"}, check=True, capture_output=True)
    return d


def _words(path):
    t = re.sub(r"<style>.*?</style>", "", Path(path).read_text(encoding="utf-8"), flags=re.S)
    return [x.strip() for x in re.findall(r">([^<>]+)<", t) if x.strip()]


def figure(*names):
    """The committed SVG carries the same texts as one drawn by this tree's card."""
    out = {}
    for n in names:
        a, b = _words(f"docs/img/{n}.svg"), _words(_drawn() / f"docs/img/{n}.svg")
        out[n] = "same texts" if a == b else f"{len(set(a) - set(b))} texts only in the committed one, e.g. {sorted(set(a) - set(b))[:1]}"
    return all(v == "same texts" for v in out.values()), str(out)
