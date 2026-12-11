"""Let Blender's Python import the add-on straight from the repository.

Blender wants a package directory (with __init__.py) called `shape_draw`, while a
repository keeps its files at the top level. This copies the four files into a
throwaway package and puts it on sys.path, so `import shape_draw` just works.
"""
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ("__init__.py", "shape_draw.py", "blender_manifest.toml", "LICENSE")


def install_as_package():
    tmp = tempfile.mkdtemp(prefix="shapedraw_test_")
    pkg = os.path.join(tmp, "shape_draw")
    os.makedirs(pkg)
    for name in FILES:
        shutil.copy(os.path.join(ROOT, name), pkg)
    if tmp not in sys.path:
        sys.path.insert(0, tmp)
    return tmp
