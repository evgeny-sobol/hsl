"""HSL compiler: builds every .hsl and .include file in a mod folder into the
HoI4 .txt files next to them.

Build orchestration lives here; preprocessing, parsing support, macro loading,
.include splicing and code generation live in modules/.
"""
import os
import re
import sys
from lark import Lark
from lark.indenter import Indenter
from modules.transformer import HslTransformer
from modules import includes
from modules.cli import build_arg_parser, clean_path_arg
from modules.codegen import generate_hoi4_code
from modules.freshness import macro_floor, is_fresh
from modules.macro_libraries import load_macro_libraries
from modules.preprocess import EMPTY_LINE_MARKER, preserve_empty_lines
from modules.pruning import prune_orphan_txt, GENERATED_MARKER
from modules.source_tree import walk_sources

HERE = os.path.dirname(os.path.abspath(__file__))

_EMPTY_LINE_RE = re.compile(r'^[ \t]*' + re.escape(EMPTY_LINE_MARKER) + r'$',
                            re.MULTILINE)


class HslIndenter(Indenter):
    NL_type = '_NL'
    OPEN_PAREN_types = ['_LPAR', '_LSQB']
    CLOSE_PAREN_types = ['_RPAR', '_RSQB']
    INDENT_type = '_INDENT'
    DEDENT_type = '_DEDENT'
    tab_len = 2


def compile_fragment(lines, parser, transformer, cache=None):
    """
    Compile a snippet of HSL source lines into HoI4 code.

    Returns tab-indented code starting at column 0, with no trailing newline.
    This is the exact per-file pipeline used by compile_folder, minus the file
    I/O, so .include payloads compile identically to standalone .hsl files
    (macros included, since the shared transformer is passed in).

    `cache` (optional dict) memoizes results by payload text. Since macros are
    fixed for the duration of a run, identical payloads (common when many
    focuses get the same ai_will_do override) are parsed only once.
    """
    src = "\n".join(lines)
    if cache is not None and src in cache:
        return cache[src]

    prepared = preserve_empty_lines(src + "\n")
    tree = parser.parse(prepared)
    ast_data = transformer.transform(tree)
    code = generate_hoi4_code(ast_data)
    code = _EMPTY_LINE_RE.sub('', code)
    code = code.rstrip("\n")

    if cache is not None:
        cache[src] = code
    return code


def process_include_file(include_path, target_folder, vanilla_root, parser, transformer,
                         macros_mtime=0.0, force=False, fragment_cache=None):
    """
    Splice an .include delta into its vanilla counterpart and write the
    resulting .txt next to the .include file.

    The .include mirrors the vanilla directory layout: an .include at
    <mod>/common/on_actions/foo.include targets <vanilla>/common/on_actions/foo.txt.

    Returns one of: 'built', 'skipped' (output already up to date), or
    'missing' (vanilla source not found). Rebuild is skipped when the output
    exists and is newer than all three ingredients: the .include, the vanilla
    .txt, and the newest .hml macro library (macros_mtime). `force` bypasses
    the freshness check.
    """
    rel = os.path.relpath(include_path, target_folder)
    rel_txt = rel.rsplit('.', 1)[0] + ".txt"
    vanilla_path = os.path.join(vanilla_root, rel_txt)
    out_path = os.path.splitext(include_path)[0] + ".txt"

    if not os.path.exists(vanilla_path):
        print(f"  Vanilla source not found: {vanilla_path}")
        return 'missing'

    if not force and is_fresh(out_path, [include_path, vanilla_path], macros_mtime):
        return 'skipped'

    with open(vanilla_path, "r", encoding="utf-8-sig") as f:
        vanilla_text = f.read()
    with open(include_path, "r", encoding="utf-8-sig") as f:
        include_src = f.read()

    result = includes.transpile_include_source(
        vanilla_text,
        include_src,
        lambda payload: compile_fragment(payload, parser, transformer, fragment_cache),
    )

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(GENERATED_MARKER + "\n" + result)
    return 'built'


def _compile_hsl_file(hsl_path, root, target_folder, parser, transformer,
                      macros_mtime, force):
    """Compile one standalone .hsl file into its sibling .txt.

    Returns 'skipped' (up to date), 'built' (compiled), or 'error'.
    """
    filename = os.path.basename(hsl_path)
    txt_path = os.path.join(root, filename.rsplit('.', 1)[0] + ".txt")
    relative_path = os.path.relpath(hsl_path, target_folder)

    # Incremental build: skip if the .txt is newer than the .hsl. A changed
    # .hml only forces a rebuild when this file actually calls a macro.
    floor = macro_floor(hsl_path, txt_path, macros_mtime)
    if not force and is_fresh(txt_path, [hsl_path], floor):
        return 'skipped'

    print(f"Compiling: {relative_path}...")
    try:
        with open(hsl_path, "r", encoding="utf-8-sig") as f:
            source_code = f.read()

        final_code = compile_fragment(source_code.split("\n"), parser, transformer)

        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(GENERATED_MARKER + "\n" + final_code + "\n")
        return 'built'
    except Exception as e:
        print(f"Error in file {filename}: {e}")
        return 'error'


def _compile_include_file(include_path, target_folder, vanilla_root, parser,
                          transformer, macros_mtime, force, fragment_cache):
    """Splice one .include into its vanilla file, reporting problems.

    Returns 'built', 'skipped', 'no-vanilla' (no vanilla root given) or
    'error'."""
    relative_path = os.path.relpath(include_path, target_folder)
    filename = os.path.basename(include_path)

    if vanilla_root is None:
        print(f"Including: {relative_path}...")
        print("  No vanilla root provided (pass it as the 2nd argument). Skipped.")
        return 'no-vanilla'

    # A changed .hml only forces an include rebuild when the .include
    # payload calls a macro. out_path mirrors process_include_file.
    inc_out = os.path.splitext(include_path)[0] + ".txt"
    inc_floor = macro_floor(include_path, inc_out, macros_mtime)

    try:
        status = process_include_file(include_path, target_folder, vanilla_root,
                                      parser, transformer,
                                      macros_mtime=inc_floor, force=force,
                                      fragment_cache=fragment_cache)
    except (KeyError, ValueError) as e:
        # Address resolution / structural errors: report and keep going.
        print(f"Including: {relative_path}...")
        print(f"  {filename}: {e}")
        return 'error'
    except Exception as e:
        print(f"Including: {relative_path}...")
        print(f"  Error in include {filename}: {e}")
        return 'error'

    if status == 'built':
        print(f"Including: {relative_path}...")
    elif status == 'missing':
        # process_include_file has already reported the missing vanilla file.
        return 'error'
    return status


def compile_folder(target_folder, vanilla_root=None, force=False):
    """
    Recursively finds all .hsl and .include files in the specified directory and
    all its subdirectories, then compiles them into the game's .txt files.

    .hsl     - full files, compiled standalone into a sibling .txt.
    .include - delta injections spliced into a mirrored vanilla file; requires
               vanilla_root to locate the original .txt.
    """
    target_folder = clean_path_arg(target_folder)
    if vanilla_root:
        vanilla_root = clean_path_arg(vanilla_root)
    grammar_path = os.path.join(HERE, "modules", "grammar.lark")
    if not os.path.exists(grammar_path):
        print(f"Error: Grammar file '{grammar_path}' not found!")
        return False
    print(f"Loading grammar from {grammar_path}...")
    parser = Lark.open(grammar_path, start='start', parser='lalr', postlex=HslIndenter())
    transformer = HslTransformer()

    loaded = load_macro_libraries(target_folder, parser)
    if loaded is None:
        return False
    transformer.macros, macros_mtime = loaded

    if not os.path.exists(target_folder):
        print(f"Error: The specified directory '{target_folder}' does not exist!")
        return False

    print(f"Scanning directory '{target_folder}' and all subdirectories...")
    print("-" * 50)

    counts = {'built': 0, 'skipped': 0, 'error': 0}

    # Per-run memo for compiled .include payloads (safe: macros are fixed now).
    fragment_cache = {}

    # Within a folder all .hsl files build before the .include files. Keep
    # that order: the transformer numbers generated names (break flags, rand
    # temps) across the whole run, so the order shows in the output.
    for root, _dirs, files in walk_sources(target_folder):
        for filename in files:
            if filename.endswith('.hsl'):
                status = _compile_hsl_file(os.path.join(root, filename), root,
                                           target_folder, parser, transformer,
                                           macros_mtime, force)
                if status in counts:
                    counts[status] += 1
        for filename in files:
            if filename.endswith('.include'):
                status = _compile_include_file(os.path.join(root, filename),
                                               target_folder, vanilla_root,
                                               parser, transformer, macros_mtime,
                                               force, fragment_cache)
                if status in counts:
                    counts[status] += 1

    print("-" * 50)
    removed_count = prune_orphan_txt(target_folder)
    summary = f"Recursive compilation completed! Total files processed: {counts['built']}"
    if counts['skipped']:
        summary += f", up to date (skipped): {counts['skipped']}"
    if removed_count:
        summary += f", orphans removed: {removed_count}"
    if counts['error']:
        summary += f", ERRORS: {counts['error']}"
    print(summary)
    return counts['error'] == 0


if __name__ == "__main__":
    args = build_arg_parser("Compile HSL sources into HoI4 script.").parse_args()
    ok = compile_folder(args.target_dir, args.vanilla_root, force=args.force)
    sys.exit(0 if ok else 1)
