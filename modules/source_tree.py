"""Walking a mod folder for HSL sources.

A nested git checkout (such as a core/ submodule) belongs to another
repository and builds there, so the compiler, the macro loader, orphan pruning
and the watcher all skip it. walk_sources is the one place that rule lives.
"""
import os


def is_nested_checkout(dirpath, top):
    """True if dirpath is a nested git checkout inside top (e.g. a submodule).

    The top folder itself is never treated as nested, even though it usually
    contains a .git entry. Submodule checkouts carry a .git file (or dir),
    so a single existence check covers both layouts.
    """
    if os.path.realpath(dirpath) == os.path.realpath(top):
        return False
    return os.path.exists(os.path.join(dirpath, ".git"))


def walk_sources(top):
    """os.walk over `top` that never descends into a nested git checkout."""
    top = str(top)
    for root, dirs, files in os.walk(top):
        dirs[:] = [d for d in dirs
                   if not is_nested_checkout(os.path.join(root, d), top)]
        yield root, dirs, files
