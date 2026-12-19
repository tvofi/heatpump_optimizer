import importlib.util, sys
import os, sys
sys.path.insert(0, os.getcwd())
def load(modname, path=None):
    full = 'custom_components.heatpump_optimizer.' + modname
    if not path:
        return importlib.import_module(full)
    import custom_components.heatpump_optimizer  # package
    spec = importlib.util.spec_from_file_location(full, path)
    m = importlib.util.module_from_spec(spec); sys.modules[full] = m; spec.loader.exec_module(m); return m
