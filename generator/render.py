"""Render every README style into assets/<style>/. Run data.py first."""
import importlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

STYLES = ["neon", "film", "pixel", "cinematic"]


def main(only=None):
    data = json.loads((HERE / "data.json").read_text())
    for name in only or STYLES:
        mod = importlib.import_module(name)
        out = ROOT / "assets" / name
        files = mod.render(data, out)
        print(f"{name}: {len(files)} files")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
