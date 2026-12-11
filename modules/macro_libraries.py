"""Loading .hml macro libraries: the standard library in macros/ first, then
the project's own libraries from the target folder, into one shared macro
namespace.
"""
import os

from modules.freshness import mtime
from modules.preprocess import preserve_empty_lines
from modules.source_tree import walk_sources
from modules.transformer import HslTransformer

HSL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STDLIB_DIR = os.path.join(HSL_ROOT, "macros")


def _library_paths(target_folder):
    """Every .hml under the standard library and the target folder.

    The standard library comes first so project libraries can call its macros;
    each source is sorted on its own for a deterministic order. Paths are
    deduped by real path, so a target inside the standard library folder is
    not read twice.
    """
    seen = set()
    paths = []
    for base in (STDLIB_DIR, target_folder):
        batch = []
        for root, _dirs, files in walk_sources(base):
            for f in files:
                if not f.endswith('.hml'):
                    continue
                p = os.path.realpath(os.path.join(root, f))
                if p not in seen:
                    seen.add(p)
                    batch.append(p)
        batch.sort()
        paths.extend(batch)
    return paths


def load_macro_libraries(target_folder, parser):
    """Compile every macro library into a shared macro dict.

    Returns (macros, macros_mtime) on success, or None on error (a duplicate
    macro name or an unreadable library), after printing the reason.
    macros_mtime is the newest library timestamp: an implicit dependency of
    every output, since all files compile through the macro-aware transformer.
    """
    hml_paths = _library_paths(target_folder)

    macros_mtime = 0.0
    for p in hml_paths:
        m = mtime(p)
        if m is not None and m > macros_mtime:
            macros_mtime = m

    if hml_paths:
        print(f"Found macro libraries: {len(hml_paths)}. Loading...")

    macros = {}
    # One transformer fills the shared macro dict across all files.
    hml_transformer = HslTransformer(external_macros=macros)
    macro_origin = {}  # macro name -> file that first defined it

    for hml_path in hml_paths:
        relative_path = os.path.relpath(hml_path, target_folder)
        try:
            with open(hml_path, "r", encoding="utf-8-sig") as f:
                hml_tree = parser.parse(preserve_empty_lines(f.read()))

            # Snapshot before transforming, so we can report what this file
            # contributes and detect duplicate macro names across files.
            before = dict(macros)
            hml_transformer.transform(hml_tree)

            added = [k for k in macros if k not in before]
            overridden = [k for k in macros
                          if k in before and macros[k] is not before[k]]

            # Duplicate macro definitions are a hard error: the standard
            # library and project macros share one namespace.
            if overridden:
                print("Error: duplicate macro definition(s):")
                for name in sorted(overridden):
                    first = os.path.relpath(macro_origin.get(name, '?'), target_folder)
                    print(f"  - '{name}' redefined in {relative_path} "
                          f"(first defined in {first})")
                return None

            for name in added:
                macro_origin[name] = hml_path

            print(f"  - {relative_path}: +{len(added)} macro(s)")

        except Exception as e:
            print(f"Error while reading macro library '{relative_path}': {e}")
            return None

    print(f"Successfully loaded macros: {len(macros)}")
    return macros, macros_mtime
