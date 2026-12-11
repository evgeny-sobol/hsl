"""Command-line arguments shared by compiler.py and watcher.py."""
import argparse


def clean_path_arg(arg):
    """Strip stray surrounding quotes from a path argument.

    On Windows a trailing backslash before the closing quote (for example
    "C:\\...\\Hearts of Iron IV\\") escapes the quote, leaving a literal '"' in
    the argument. Quotes are illegal in Windows paths, so stripping them from
    the ends is always safe.
    """
    return arg.strip().strip('"')


def build_arg_parser(description):
    """Parser for `[target_dir] [vanilla_root] [--force | -f]`. The watcher
    adds its own options on top, so both scripts read paths the same way."""
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument("target_dir", nargs="?", default=".", type=clean_path_arg,
                    help="folder with .hsl/.include sources (default: .)")
    ap.add_argument("vanilla_root", nargs="?", type=clean_path_arg,
                    help="game root folder, needed for .include deltas")
    ap.add_argument("-f", "--force", action="store_true",
                    help="rebuild everything, ignoring the mtime check")
    return ap
