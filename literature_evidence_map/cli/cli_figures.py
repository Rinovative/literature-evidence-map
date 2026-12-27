"""Show which figures of works the deck build can cut, as crops and page images in the cache folder.

Responsibilities:
  - Add the arguments of `figures` and its handler to the parser `cli_main` gives
  - Load the project, run the preview of the named works and print one line per figure (key, page, the figure's name such
    as `p005_01` or `slide_1_1`, `cut` or the reason, file, the start of the caption) and the folder

Design principles:
  - Thin orchestration: the captions, the crops and the files live in `literature_evidence_map.outputs.figures`
  - A refusal of the call exits with status 1 and the error on stderr; a figure that cannot be cut and a work without
    PDF are named and exit with status 0

This module does NOT:
  - Write into the project, take its lock or choose a figure

Notes:
  Usage (on ICE on the login node):
    literature-evidence-map figures --project P --cache C KEY [KEY ...]

"""

import argparse
import sys
import textwrap
from pathlib import Path

from literature_evidence_map import outputs
from literature_evidence_map.project import project_store as store

_SHOWN = 90  # characters of a caption a line shows at most


def add_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the arguments of `figures` and its handler to `parser`."""
    parser.add_argument("--project", type=Path, required=True, help="project folder")
    parser.add_argument("--cache", type=Path, required=True, help="existing cache folder outside every project folder")
    parser.add_argument("keys", nargs="+", metavar="KEY", help="work keys")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace) -> int:
    """Write the previews and print what they hold, or exit with status 1 on a refusal."""
    try:
        found = outputs.figures.write_previews(store.load_project(args.project), args.project, args.cache, args.keys)
    except (ValueError, OSError, RuntimeError) as error:  # a cache inside a project is a RuntimeError
        print(f"figures failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    for item in found:
        file = "-" if item.file is None else item.file.name
        # whole words, so that it can be filed as the quote; a script without spaces has none to cut at
        caption = textwrap.shorten(item.caption, _SHOWN, placeholder="") or item.caption[:_SHOWN]
        print(f"{item.work}\tpage {item.page or '-'}\t{item.name or '-'}\t{item.reason or 'cut'}\t{file}\t{caption}")
    print(f"folder: {args.cache / outputs.figures.FOLDER}/<key>/")
    return 0
