"""The text files an agent answers: the marks of their lines and the way they and their answer files are read.

Responsibilities:
  - Give every text of an open file a short mark (`marks`), name the file its answers go into (`answer_path`) and read
    either file as lines (`read_lines`)

Design principles:
  - A mark is drawn from the text itself: an agent that counts lines instead of copying their marks, or answers late, never
    gives a text the answer to another

This module does NOT:
  - Know what is asked, check an answer or write a file (`outputs_translation`, `outputs_connections`)
"""

import hashlib
from collections.abc import Iterable
from pathlib import Path

ANSWER = ".answer.txt"  # the end of an answer file's name
_LETTERS = str.maketrans("0123456789abcdef", "bcdfghjkmpqrtvwx")  # consonants, so that no mark reads as a word
_LENGTH = 4  # letters of a mark, more only where a text of the same file has these already


def marks(texts: Iterable[str]) -> list[str]:
    """Return the mark of each text of a file, in their order."""
    given: dict[str, None] = {}
    for text in texts:
        letters = hashlib.sha256(text.encode()).hexdigest().translate(_LETTERS)
        given[next(mark for end in range(_LENGTH, len(letters)) if (mark := letters[:end]) not in given)] = None
    return list(given)


def answer_path(path: Path) -> Path:
    """Return the file beside an open file that takes its answers."""
    return path.with_name(path.stem + ANSWER)


def read_lines(path: Path) -> list[str]:
    """Return the lines of a UTF-8 text file, a byte order mark and carriage returns left out; refuse any other file."""
    try:
        return [line.removesuffix("\r") for line in path.read_bytes().decode("utf-8-sig").split("\n")]
    except UnicodeDecodeError as error:
        msg = f"{path} is no UTF-8 text: {error}"
        raise ValueError(msg) from error
