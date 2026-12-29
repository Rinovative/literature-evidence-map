"""Give the deck its diagrams of the connections: list the connections without words for an agent, then check and file its answers.

Responsibilities:
  - Add the arguments of `connections` and its handler to the parser `cli_main` gives
  - Run one step and print the answers filed, the lines no connection belongs to and the refused answers with their reasons
    (the first ones of each, then their number), the open file with its connections and what comes next

Design principles:
  - Thin orchestration: the connections, the checks, the files and the lock live in `literature_evidence_map.outputs.connections`
  - One command for every step: it is run again until nothing is open
  - A refusal for the project exits with status 1 and the error on stderr; a refused answer and an unused line are named and
    exit with status 0

This module does NOT:
  - Start an agent, choose the words or build the deck (`build` draws the diagrams)

Notes:
  Usage (on ICE on the login node, since it holds the project lock):
    literature-evidence-map connections --project P

"""

import argparse
import sys
from pathlib import Path

from literature_evidence_map import outputs

from . import cli_translate as translate


def add_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the arguments of `connections` and its handler to `parser`."""
    parser.add_argument("--project", type=Path, required=True, help="project folder")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace) -> int:
    """Run one step and print what it left, or exit with status 1 on a refusal."""
    try:
        left = outputs.connections.connect(args.project)
    except (ValueError, OSError, RuntimeError) as error:  # a held lock is a RuntimeError
        print(f"connections failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    translate.print_first("lines that belong to no connection, left in the answer file", [translate.short(line) for line in left.unused])
    translate.print_first("refused, open again with the reason", [f"{translate.short(text)}: {problem}" for text, problem in left.refused.items()])
    print(f"filed {left.filed}, open {left.open}, refused {len(left.refused)}")
    if left.file is not None:
        print(f"next: one writer agent on the model haiku answers {left.file}; then run connections again")
    else:
        print("next: run build, which draws the diagrams at the end of the deck")
    return 0
