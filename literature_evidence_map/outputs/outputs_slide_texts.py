"""The texts of a slide: their look, the pieces they are put together from and how much room they take.

Responsibilities:
  - Hold a text with its look and its links (`Text`) and put one together from linked pieces (`pieces`, `joined`)
  - Estimate the height of a text wrapped into a width (`wrapped_height`), shrink or cut it to a box (`fit`) and keep a name on one
    line (`one_line`)
  - Measure a text on one line (`advance`) and count the lines a paragraph of several texts takes (`line_count`)

Design principles:
  - No font file is read: a field's height is estimated from its character count (`CHAR_WIDTH` of the em of Arial, whose
    metrics LibreOffice's Liberation Sans shares); what must end at an exact edge or stand in a drawing without crossing
    anything is measured by Arial's advance widths (`_ADVANCES`)

This module does NOT:
  - Add anything to a slide or know a colour (`outputs_slides`), or place a box (`outputs_diagrams`)
"""

import dataclasses
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal, cast

CHAR_WIDTH = 0.52  # the mean advance of a character in ems
_MEAN_ADVANCE = 556  # of a character `_ADVANCES` does not list: the ASCII ones of this width (digits, most small letters) and a mean beyond ASCII
# The other advance widths in 1/1000 em of Arial of the printable ASCII characters and of the dot and the ellipsis of a line, by width
_ADVANCES: Mapping[str, int] = MappingProxyType(
    {
        char: width
        for width, chars in (
            (191, "'"),
            (222, "ijl"),
            (260, "|"),
            (278, " !,./:;I[\\]ft"),
            (333, "()-`r\N{MIDDLE DOT}"),
            (334, "{}"),
            (355, '"'),
            (389, "*"),
            (469, "^"),
            (500, "Jcksvxyz"),
            (584, "+<=>~"),
            (611, "FTZ"),
            (667, "&ABEKPSVXY"),
            (722, "CDHNRUw"),
            (778, "GOQ"),
            (833, "Mm"),
            (889, "%"),
            (944, "W"),
            (1000, "\N{HORIZONTAL ELLIPSIS}"),
            (1015, "@"),
        )
        for char in chars
    }
)
LINE = 1.2  # the line pitch in ems
STEP = 0.5  # points a text shrinks by per try
PT_CM = 2.54 / 72
_BREAKS = re.compile(r" |[^ -]*-|[^ -]+")  # the parts of a text a line may end after
_SAFE, _BOLD = 1.03, 1.1  # what a text in a drawing is taken wider than measured, and a bold one
ELLIPSIS = "\N{HORIZONTAL ELLIPSIS}"
DOT = " \N{MIDDLE DOT} "

type Role = Literal["ink", "accent", "second", "third", "grey", "header"]  # the colour of a text, by its role in the palette
type Link = int | str | None  # a slide number to jump to, a relative path to open, or no link


@dataclass(frozen=True, slots=True)
class Text:
    """A text with its look: the points it starts at and shrinks to at most; a marked one is italic grey, its suffix survives a cut.

    `link` is the link of the whole text (`outputs_slides`); `runs` are the pieces that are runs of their own, each by its end
    and its link (`pieces`).
    """

    text: str
    size: float = 12
    floor: float = 9
    bold: bool = False
    color: Role = "ink"
    marked: bool = False
    suffix: str = ""
    link: Link = None
    runs: tuple[tuple[int, Link], ...] = ()


def wrapped_height(text: str, width: float, size: float) -> float:
    """Return the height in cm of the text wrapped greedily at word boundaries into the width at the font size (module principles: an estimate)."""
    em = size * PT_CM
    per_line = max(1, math.floor(width / (em * CHAR_WIDTH)))
    lines = 0
    for paragraph in text.split("\n"):
        lines, used = lines + 1, 0
        for word in paragraph.split():
            if used and used + 1 + len(word) <= per_line:
                used += 1 + len(word)
                continue
            lines += (1 if used else 0) + (len(word) - 1) // per_line  # a new line, and the extra lines of a word longer than one
            used = (len(word) - 1) % per_line + 1
    return lines * em * LINE


def advance(text: str, size: float) -> float:
    """Return the width in cm of the text on one line in Arial at the size (`_ADVANCES`)."""
    return sum(_ADVANCES.get(char, _MEAN_ADVANCE) for char in text) / 1000 * size * PT_CM


def fits(text: str, width: float, height: float, size: float) -> bool:
    """Whether the text fits the box at the font size (`wrapped_height`)."""
    return wrapped_height(text, width, size) <= height


def fit(text: Text, width: float, height: float) -> tuple[float, str, bool]:
    """Return the largest size down to the floor at which the text fits, else the text cut by words with an ellipsis, and whether it was cut."""
    for step in range(int((text.size - text.floor) / STEP) + 1):
        if fits(text.text + text.suffix, width, height, text.size - step * STEP):
            return text.size - step * STEP, text.text + text.suffix, False
    words = text.text.split()
    while words:
        words.pop()
        shown = " ".join(words) + ELLIPSIS + text.suffix
        if fits(shown, width, height, text.floor):
            return text.floor, shown, True
    return text.floor, ELLIPSIS + text.suffix, True


def one_line(before: str, name: str, after: str, width: float, size: float) -> tuple[str, bool]:
    """Return the three parts as one line of at most the width (`advance`), and whether the name was cut, by characters with an ellipsis."""
    shown, kept = name, len(name)
    while kept and advance(before + shown + after, size) > width:
        kept -= 1
        shown = name[:kept] + ELLIPSIS
    return before + shown + after, shown != name


def pieces(parts: Sequence[tuple[str, Link]], text: Text) -> Text:
    """Return the text continued by the pieces, each its own run with its link."""
    shown, runs = text.text, [(len(text.text), cast("Link", None))]
    for piece, link in parts:
        shown += piece
        runs.append((len(shown), link))
    return dataclasses.replace(text, text=shown, runs=tuple(runs))


def joined(parts: Sequence[tuple[str, Link]]) -> list[tuple[str, Link]]:
    """Return the parts with a middle dot between them, which belongs to no link."""
    return [part for index, piece in enumerate(parts) for part in (((DOT, None), piece) if index else (piece,))]


def line_count(texts: Sequence[Text], width: float) -> int:
    """Return the lines of a paragraph of the texts one after the other, wrapped at spaces and after hyphens into the width in cm."""
    lines, used, word = 1, 0.0, 0.0
    parts = [(part, text.size, _BOLD if text.bold else _SAFE) for text in texts for part in _BREAKS.findall(text.text + text.suffix)]
    for part, size, wide in [*parts, (" ", 0.0, _SAFE)]:  # the last one ends the last word
        length = advance(part, size) * wide
        if part != " ":
            word += length
        if part[-1] in " -":  # the word ends here, a space after it may hang over the edge
            if word and used and used + word > width:
                lines, used = lines + 1, 0.0
            lines += max(0, math.ceil(word / width) - 1)  # a word longer than a line
            used, word = used + word + (length if part == " " else 0.0), 0.0
    return lines
