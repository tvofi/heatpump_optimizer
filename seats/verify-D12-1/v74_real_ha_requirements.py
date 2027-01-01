"""D12-s1-74, verifier's own harness (V2/V3).

Metric: number of custom_components/heatpump_optimizer/*.py modules that fail to
import in REAL Home Assistant, in a venv that starts without paho-mqtt, after Home
Assistant's own loader path (config_entries flow start -> async_process_deps_reqs
-> RequirementsManager) has handled the integration.

Arms (each a fresh process, paho-mqtt uninstalled before each):
  bare     import the modules with no loader path (the finder's situation)
  loader   start the user config flow through hass.config_entries, then import
  nodep    as loader, on a manifest copy with "mqtt" taken out of after_dependencies
Run:  <venv with homeassistant==2026.12.4 numpy scipy pip, no paho>/bin/python \
        v74_real_ha_requirements.py <tree root without ._* archive files>
Expected: bare 11, loader 0 (paho installed by HA), nodep 11.  Tolerance: exact.
A venv of its own is required: the loader arm lets HA pip-install into it.
"""
import asyncio, importlib, importlib.util, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
DOMAIN = "heatpump_optimizer"


def child(arm, root):
    cfg = Path(tempfile.mkdtemp(prefix="v74_"))
    shutil.copytree(Path(root) / "custom_components", cfg / "custom_components",
                    ignore=shutil.ignore_patterns("._*", "__pycache__"))
    pkg = cfg / "custom_components" / DOMAIN
    if arm == "nodep":
        m = json.loads((pkg / "manifest.json").read_text())
        m["after_dependencies"].remove("mqtt")
        (pkg / "manifest.json").write_text(json.dumps(m))
    out = {"arm": arm, "paho_before": importlib.util.find_spec("paho") is not None}
    sys.path.insert(0, str(cfg))
    if arm != "bare":
        from homeassistant import config_entries, loader, requirements
        from homeassistant.core import HomeAssistant
        from homeassistant.helpers import area_registry, device_registry, entity_registry
        asked = []
        real = requirements.pkg_util.install_package

        def spy(req, *a, **k):
            ok = real(req, *a, **k)
            asked.append([req, ok])
            return ok
        requirements.pkg_util.install_package = spy

        async def go():
            hass = HomeAssistant(str(cfg))
            hass.config.skip_pip = False
            loader.async_setup(hass)
            hass.config_entries = config_entries.ConfigEntries(hass, {})
            integ = await loader.async_get_integration(hass, DOMAIN)
            out["loaded_from"] = integ.pkg_path
            try:
                await requirements.async_get_integration_with_requirements(hass, DOMAIN)
                out["requirements"] = "resolved"
            except Exception as e:
                out["requirements"] = f"{type(e).__name__}: {e}"
            importlib.invalidate_caches()
            try:
                # stand in for a booted http component; the flow path needs only its presence
                hass.config.components.add("http")
                r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
                out["flow"] = str(r.get("type"))
            except Exception as e:
                out["flow"] = f"{type(e).__name__}: {e}"
            await hass.async_stop(force=True)
        asyncio.run(go())
        out["installs"] = asked
    importlib.invalidate_caches()
    errs = {}
    mods = sorted(p.stem for p in pkg.glob("*.py") if p.stem != "__init__")
    for m in mods:
        try:
            importlib.import_module(f"custom_components.{DOMAIN}.{m}")
        except Exception as e:
            errs[m] = f"{type(e).__name__}: {e}"
    out.update(total=len(mods), failed=len(errs), errors=errs,
               paho_after=importlib.util.find_spec("paho") is not None)
    shutil.rmtree(cfg)
    print("CHILD " + json.dumps(out))


def main(root):
    from homeassistant.const import __version__
    print(f"RESULT ha_version={__version__}")
    c0, t0 = time.process_time(), time.thread_time()
    for arm in ("bare", "nodep", "loader"):
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "-q", "-y", "paho-mqtt"],
                       capture_output=True)
        p = subprocess.run([sys.executable, __file__, "--child", arm, root],
                           capture_output=True, text=True)
        line = [l for l in p.stdout.splitlines() if l.startswith("CHILD ")]
        if not line:
            print(f"ARM {arm} CRASHED\n{p.stderr[-3000:]}"); continue
        d = json.loads(line[0][6:])
        print("DETAIL", json.dumps({k: v for k, v in d.items() if k != "errors"}))
        print("DETAIL errors", sorted(set(d["errors"].values())), sorted(d["errors"]))
        print(f"RESULT {arm}_failed_modules={d['failed']} count")
    subprocess.run([sys.executable, "-m", "pip", "uninstall", "-q", "-y", "paho-mqtt"], capture_output=True)
    print(f"RESULT thread_factor={(time.process_time()-c0)/max(time.thread_time()-t0,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "--child":
        child(sys.argv[2], sys.argv[3])
    else:
        main(sys.argv[1])
