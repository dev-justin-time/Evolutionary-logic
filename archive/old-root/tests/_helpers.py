import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKAGES = os.path.join(ROOT, "packages")

def load_module(name, package):
    path = os.path.join(PACKAGES, package, "src", name + ".py")
    spec = importlib.util.spec_from_file_location(f"{package}_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
