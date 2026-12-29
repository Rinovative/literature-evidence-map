"""Give a project its second language: list its own texts for translating agents, then check and file what they answered.

Responsibilities:
  - Add the arguments of `translate` and its handler to the parser `cli_main` gives
  - Run one step and print each open file with its texts and words, the answer lines no text belongs to, the refused
    translations with their reasons and the hints of a term translated otherwise (the first ones of each, then their
    number), the counts and how the open files are handed out

Design principles:
  - Thin orchestration: the texts, the checks, the files and the lock live in `literature_evidence_map.outputs.translation`
  - One command for every step: it is run again until nothing is open
  - A refusal for the project exits with status 1 and the error on stderr; a refused translation, an unused line and a hint
    are named and exit with status 0

This module does NOT:
  - Start an agent, translate a text or build an output (`build` writes the second set once every text is translated)

Notes:
  Usage (on ICE on the login node, since it holds the project lock):
    literature-evidence-map translate --project P

"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from literature_evidence_map import outputs

_SHOWN = 10  # lines printed of a list that may be long
_TEXT_CHARS = 80  # characters of a text that name it


def add_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the arguments of `translate` and its handler to `parser`."""
    parser.add_argument("--project", type=Path, required=True, help="project folder")
    parser.set_defaults(handler=run)


def short(text: str) -> str:
    """Return the text in one line, cut after the characters that name it."""
    line = " ".join(text.split())
    return line if len(line) <= _TEXT_CHARS else f"{line[:_TEXT_CHARS]}…"


def print_first(title: str, lines: Sequence[str]) -> None:
    """Print the title with the number of lines and the first of them, nothing without a line."""
    if lines:
        print(f"{title}: {len(lines)}{f', the first {_SHOWN}' if len(lines) > _SHOWN else ''}")
        for line in lines[:_SHOWN]:
            print(f"  {line}")


def run(args: argparse.Namespace) -> int:
    """Run one step of the translation and print what it left, or exit with status 1 on a refusal."""
    try:
        left = outputs.translation.translate(args.project)
    except (ValueError, OSError, RuntimeError) as error:  # a held lock is a RuntimeError
        print(f"translate failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    for path, lines in left.unused.items():
        print_first(f"lines that belong to no open text, left in {path}", [short(line) for line in lines])
    print_first("refused, open again with the reason", [f"{short(text)}: {problem}" for text, problem in left.refused.items()])
    print_first("hints, a term translated otherwise", [f"{term} = {short(new)}: {short(text)}" for term, new, text in left.hints])
    for path, (texts, words) in left.files.items():
        print(f"open {path}: {texts} texts, {words} words")
    counts = f"translated {left.translated}, open {left.open}, refused {len(left.refused)}, equal to their text {left.same}"
    print(f"{outputs.translation.LANGUAGES[left.language]}: {counts}")
    if any(path.name == outputs.translation.TABLE for path in left.files):
        print("next: one writer agent takes the table alone; then run translate again")
    elif left.files:
        print("next: a writer agent takes up to three files, all agents at once; then run translate again")
    else:
        print("next: run build, which writes the outputs in both languages")
    return 0
