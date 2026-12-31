"""Crops of a PDF's figures, each found from a caption the agent chose by physical page and quote.

Responsibilities:
  - Verify a caption quote on its stated page alone (`evidence_quotes.locate_quote`): it must occur exactly once there,
    start a line with a caption lead (a figure label with its number, then a delimiter, the line end, a capital letter
    or, in a caption set in another size than the body text, a change of font) and run on in the band of its lead line;
    a quote found only across a page break is refused as such
  - Delimit the one figure region adjoining the caption above or below, within its column or full-width band, from the
    page's line boxes (`evidence_layout.read_page_layout`) and the ink of the rendered page (module notes)
  - Render the crop from the original PDF with the pinned render profile `RENDER` and return it with its caption
    locator, the caption's whole text, its rectangle and binding, or one refusal reason (`Refusal`), for a group of one
    or two requests (`resolve_figures`), each member resolved on its own so a refused member leaves its partner usable
  - Cut the region a request states instead of searching one, its edges snapped to white (module notes)
  - List the lines of page texts that read as a figure caption, each as a quote a request can name (`list_captions`)

Design principles:
  - A stated region says which figure is meant, so the rules that find or doubt one (a caption's lead, its uniqueness on
    the page, the layout) do not apply to it, and an OCR page works; its edges never run through ink
  - Fail closed with one reason, never a fallback crop: a caption not on the page alone, one running over a page break,
    a duplicate anchor, no caption lead, a page without line geometry (an OCR page: its text may verify the caption,
    only a stated region is cut), no region, competing regions, clipped or contaminated bounds, too few pixels; where
    the figure's extent or ownership is unclear, the crop is refused rather than guessed
  - Deterministic: the same PDF bytes, page texts, request and display give the same rectangle and the same image bytes
    (the PDFium build, pypdfium2, Pillow and its zlib, all named in `RENDER`); the PDF bytes must have the sha256 of the
    page texts
  - The image is a regenerable cache artifact: nothing is written
  - Documents, pages and bitmaps are closed on every path

This module does NOT:
  - Choose figures, store requests or crops (the project's presentation record), arrange a pair or place a crop on a
    slide (the renderer owns both), or recognise line geometry on OCR pages

Notes:
  Region (PDF points on the unrotated page, `COORDINATES`):
    A caption block is its lead line, the lines the quote covers and the lines that run on below in the same band, font
    size within `_SIZE` and boxes at most `_LEADING` line heights apart or overlapping. Its band is the page's full
    width, or on a two-column page (at least `_COLUMN_LINES` lines of `_COLUMN_WIDTH` of the page width entirely in
    each half) the half its lead line lies in unless that line reaches `_CENTRE` past the centre on both sides; every
    line of the block must lie in that band. The caption's text (`FigureCrop.text`) is the block's lines in one line.
    Barriers: body lines (the page's most common line size by characters, to 0.5 pt, within `_BODY_SIZE`, either prose,
    at least `_WIDE` of a column wide without a word gap above `_SPACE` ems, so side-by-side labels PDFium joins into
    one line are none, or touching such a line), lines of a larger size (headings), the lines of every figure caption
    block, lines starting a table caption (`_TABLE`) and lines in the top or bottom `_MARGIN` of the page (running
    heads, page numbers).
    A side's region runs from the caption block to the nearest barrier in the band (else the page edge). Its ink is the
    grey below `_INK` rendered at `_ANALYSIS_SCALE`, without the outermost runs of ink rows (from the far edge inward)
    that at least `_SEPARATION` of white parts from the rest and that are rules (at most `_RULE` high) or lie wholly in
    the outer `_DECORATION` of the page (header bars); ink spanning less than `_FIGURE` either way is a stray mark.
    A side may hold a table when a table caption lies beyond it in the band before any figure caption: only another
    caption ends a table, whose header may be set larger than the body and whose rows may read like prose. Such a side
    is never the figure's, and with ink it competes with the other side. A side bounded by another figure caption is
    shared: it is this caption's when that caption has ink on its own far side, else that caption's. Exactly one side
    with ink must remain.
    That ink must be one whole figure. A line that is no barrier and that the region's boundary cuts contaminates it. A
    line in it is the figure's only when artwork (the ink outside the word boxes, not its bounding box) lies within
    `_LABEL` of the line's box or the line lies within `_LABEL` of another line of the figure; any other line
    contaminates it, and so does ink without artwork. Groups of artwork that at least `_PANEL` of white parts across
    the ink compete unless the caption and the figure's lines name at least as many panels (`_PANEL_NAME`). A rule
    left out outside the decoration zone, and a heading beyond the region within `_LABEL` of the ink (away from the
    caption, anywhere across the band), may be the figure's and clip it, as does ink within `_EDGE` of the band's sides
    or the far edge. The crop is the ink padded by `_PAD` within the region.
    Known limit: a line of the figure set like body text bounds the region as the page's, so the crop stops short of it.
  Stated region (`FigureRequest.region`):
    The page is rendered whole once with the render profile. The ink (the grey below `_INK`) is read off that image and
    the crop is cut out of it, so no outermost row or column of the crop holds ink and every page PDFium renders works, a
    turned one as it is displayed; the rectangle only reports the pixels, in points from the image's lower left corner.
    Every edge line must be free of ink within the crop's extent on the other axis. One that is not moves to the nearest
    free line at most `_SNAP` of the page's size from where it was stated, of two equally near ones to the outer. The
    edges bound each other's lines, so they are placed in turn until a turn changes nothing, in at most `_ROUNDS`
    turns; an edge without a free line in reach, or edges that never settle, are `clipped`. The crop is the ink inside,
    at least `_FIGURE` in both directions (else `no_region`), padded by up to `_PAD` as far as the page stays white. Its
    caption's text needs the caption block, so it is None where the search could not start from the caption either.
  Render profile `crop/1` of `RENDER`: the crop rectangle (for a stated region the whole page) at `_CROP_DPI` dpi, as
  pypdfium2 cuts it from the page's crop box (without a stated region a rotated page is `no_geometry`), annotations and
  forms not drawn, RGB on white, PNG encoded by Pillow with its defaults. Bump it when any of these changes.
  Pixels: a crop is refused when the display box the renderer proposes would show the PNG PDFium rendered at more than
  `MAX_UPSCALE` times its size (the aspect-preserving fit of its pixels).

"""

import contextlib
import dataclasses
import hashlib
import io
import itertools
import math
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path
from typing import Any, Literal

import numpy as np
import numpy.typing as npt
import pypdfium2 as pdfium  # type: ignore[import-untyped]  # pypdfium2 ships no py.typed marker
from PIL import Image, features

from . import evidence_layout as layout
from . import evidence_quotes as quotes
from . import evidence_text as text

type Box = layout.Box
type Refusal = Literal[
    "caption_not_on_page",
    "caption_spans_pages",
    "duplicate_anchor",
    "not_a_caption",
    "no_geometry",
    "no_region",
    "competing_regions",
    "clipped",
    "contaminated",
    "too_few_pixels",
]
type Region = tuple[float, float, float, float]  # left, top, right, bottom as shares of the displayed page's width and height from its top left

COORDINATES = "pdf-points unrotated left-bottom-right-top"  # the system of `FigureCrop.box`, that of evidence_layout
_CROP_DPI = 300
RENDER = (
    f"crop/1 {_CROP_DPI}dpi rgb png pypdfium2/{metadata.version('pypdfium2')} pdfium/{pdfium.PDFIUM_INFO}"
    f" pillow/{metadata.version('pillow')} zlib/{features.version_codec('zlib')}"
)
MAX_UPSCALE = 2.0  # the largest factor a display may enlarge a crop's rendered pixels by
_CROP_SCALE = _CROP_DPI / 72
_ANALYSIS_SCALE = 2.0  # pixels per point of the ink mask
_INK = 245  # grey level below which a rendered pixel is ink
_LEAD = re.compile(r"[^\S\r\n]*(?:Fig(?:ure)?|FIG(?:URE)?|F I G U R E|Abb(?:ildung)?|ABB(?:ILDUNG)?)\.?[^\S\r\n]*\d+[A-Za-z]?")
_DELIMITER = re.compile(r"[^\S\r\n]*(?:[.:|\N{EN DASH}\N{EM DASH}-]|$)")
_CAPITAL = re.compile(r"[^\S\r\n]+(?:\([A-Za-z]\)[^\S\r\n]*)?[A-ZÄÖÜ]")  # a caption's text after its label; a reference runs on in lower case
_GAP = 1.0  # points between a region and the caption or barrier that bounds it
_EDGE = 1.0  # points within which ink touches a region's edge, and that a word's glyphs reach beyond its box
_PAD = 2.0  # points of white around the ink of a crop
_CENTRE = 4.0  # points a full-width caption reaches past the page centre on both sides
_COLUMN_LINES, _COLUMN_WIDTH = 3, 0.25  # lines of this share of the page width entirely in each half make two columns
_BODY_SIZE = 0.5  # points a body line's size differs from the page's most common one at most
_WIDE = 0.4  # share of a column's width a line of prose reaches
_SPACE = 1.5  # ems between two words of a line of prose at most
_MARGIN = 0.06  # share of the page height at its top and bottom whose lines are running heads and page numbers
_DECORATION = 0.1  # share of the page height at its top and bottom whose outermost ink is a decoration (a header bar)
_RULE = 2.0  # points an outermost run of ink is high at most to be a rule (under a running head)
_SEPARATION = 4.0  # points of white that part an outer rule or decoration from a figure at least
_LEADING = 0.6  # line heights two lines of a caption are apart at most, or overlap at most (sub- and superscripts)
_FIGURE = 12.0  # points a figure's ink spans at least in both directions; less is a stray mark between lines
_TABLE = re.compile(r"[^\S\r\n]*(?:Table|TABLE|Tab\.|Tabelle|TABELLE)[^\S\r\n]*[\dIVX]+")  # a table caption bounds a region
_SIZE = 0.3  # points the font size of a caption's continuation differs at most
_LABEL = 12.0  # points a line of a figure (a label, a legend, a title) lies from its artwork or another of its lines at most
_PANEL = 24.0  # points of white across a figure's artwork that part two groups needing panel names to be one figure
_PANEL_NAME = re.compile(r"\(([A-Za-z]|left|right|top|bottom)\)")  # a panel the caption or a line of the figure names
_SNAP = 0.02  # share of the page's width or height an edge of a stated region moves to reach white at most
_ROUNDS = 8  # turns in which the edges of a stated region settle at most
_CAPTION_CHARS = 4  # letters and digits a caption quote holds at least, a label and its number: a page may end with no more
_CAPTION_LETTERS = 24  # letters a listed caption holds at least, else the lines below join it, above `quotes.MIN_QUOTE_CHARS`
_BROKEN = ("-", chr(0xFFFE))  # how a word split at the line end reads in a normalized line


@dataclass(frozen=True, slots=True)
class FigureRequest:
    """A figure the agent chose: its 1-based physical page, a quote of its caption from the caption's start and, if stated, its region.

    A region holds `left < right` and `top < bottom` within 0 to 1 (`project_schema.SlideFigure` checks it).
    """

    page: int
    caption: str
    region: Region | None = None


@dataclass(frozen=True, slots=True)
class CaptionLocator:
    """The verified caption: its page, the raw offsets of the quoted passage in that page's text and the match status."""

    page: int
    start: int
    end: int
    status: quotes.QuoteStatus


@dataclass(frozen=True, slots=True)
class FigureCrop:
    """The outcome of one request: the crop and its rendered PNG, or the refusal with what was verified before it.

    `box` is in `COORDINATES` (of a stated region on the displayed page), `pixels` the PNG's width and height, `render` the
    profile id; `pdf_sha256` and `pages_sha256` bind the PDF bytes and the page texts. `text` is the whole caption of a
    crop as its block on the page reads (`_wording`), None for a stated region whose caption has no block (module notes).
    """

    request: FigureRequest
    caption: CaptionLocator | None
    box: Box | None
    coordinates: str
    pixels: tuple[int, int] | None
    image: bytes | None
    pdf_sha256: str
    pages_sha256: str
    render: str
    refusal: Refusal | None
    text: str | None


@dataclass(frozen=True, slots=True)
class _Block:
    """A caption block: its lines' indices, their box and its band (left and right edge)."""

    lines: frozenset[int]
    box: Box
    band: tuple[float, float]


@dataclass(frozen=True, slots=True)
class _Side:
    """The region beyond one edge of a caption block, its ink (None without) and the caption bounding it.

    `table` tells whether a table's caption may own the side, `uncertain` whether a mark left out of it may be the
    figure's (a rule apart from the ink, a heading next to it).
    """

    region: Box
    ink: Box | None
    neighbour: _Block | None
    table: bool
    uncertain: bool


@dataclass(frozen=True, slots=True)
class _Page:
    """The geometry of the requested page: text, lines, crop box, columns, body size, ink, barriers and other caption blocks."""

    text: str
    lines: tuple[layout.Line, ...]
    cropbox: Box
    two_column: bool
    size: float  # the font size of the body text (`_body_size`)
    mask: npt.NDArray[np.bool_]  # ink of the page rendered at `_ANALYSIS_SCALE`, row 0 at the crop box's top
    artwork: npt.NDArray[np.bool_]  # the same ink without the boxes of the words
    barriers: Mapping[int, str] = dataclasses.field(default_factory=dict)  # each barrier line's kind (`_barriers`)
    blocks: Mapping[int, _Block] = dataclasses.field(default_factory=dict)  # every other caption block by each line
    tables: frozenset[int] = frozenset()  # the lines that start a table caption


def _is_lead(page_text: str, line: layout.Line | tuple[int, int], words: Sequence[layout.Word], body: float) -> bool:
    """Whether a line starts with a caption lead: a figure label and number, then a delimiter, the line end, a capital letter or a new font.

    A new font alone marks a caption only when its text is set in another size than the body text's `body`: a reference
    in the body keeps the body's size.
    """
    start, end = (line.start, line.end) if isinstance(line, layout.Line) else line
    lead = _LEAD.match(page_text, start, end)
    if lead is None:
        return False
    if _DELIMITER.match(page_text, lead.end(), end) or _CAPITAL.match(page_text, lead.end(), end):
        return True
    before = [word for word in words if word.start < lead.end()]
    after = [word for word in words if word.start >= lead.end()]
    return bool(before and after) and before[-1].font != after[0].font and abs(after[0].font.size - body) > _BODY_SIZE


def _body_size(lines: Sequence[layout.Line]) -> float:
    """Return the font size of the body text: the most common line size by characters, to 0.5 pt (0 without lines)."""
    sizes: Counter[float] = Counter()
    for line in lines:
        if line.font is not None:
            sizes[round(line.font.size * 2) / 2] += line.end - line.start
    return max(sizes, key=lambda size: (sizes[size], size)) if sizes else 0.0


def _union(boxes: Sequence[Box]) -> Box:
    return (min(box[0] for box in boxes), min(box[1] for box in boxes), max(box[2] for box in boxes), max(box[3] for box in boxes))


def _band(page: _Page, box: Box) -> tuple[float, float]:
    """Return the band of a caption's lead line: the page width, or the column half it lies in (module notes)."""
    left, _, right, _ = page.cropbox
    centre = (left + right) / 2
    if not page.two_column or (box[0] < centre - _CENTRE and box[2] > centre + _CENTRE):
        return (left, right)
    return (left, centre) if box[0] < centre - _CENTRE else (centre, right)


def _column(page: _Page) -> float:
    """Return the width of a column: half the page on a two-column page, else the page."""
    return (page.cropbox[2] - page.cropbox[0]) / (2 if page.two_column else 1)


def _prose(line: layout.Line, column: float) -> bool:
    """Whether a line is prose: at least `_WIDE` of a column wide without a gap of more than `_SPACE` ems between words."""
    if line.box is None or line.font is None or line.box[2] - line.box[0] < _WIDE * column:
        return False
    return all(right.box[0] - left.box[2] <= _SPACE * line.font.size for left, right in itertools.pairwise(line.words))


def _within(box: Box, band: tuple[float, float]) -> bool:
    return box[0] >= band[0] - _CENTRE and box[2] <= band[1] + _CENTRE


def _block(page: _Page, first: int, last: int) -> _Block | None:
    """Return the caption block from line `first` through `last` and the lines running on, None when one leaves the lead's band."""
    members = list(range(first, last + 1))
    boxes = [box for index in members if (box := page.lines[index].box) is not None]
    if len(boxes) < len(members):
        return None
    band = _band(page, boxes[0])  # the lead line's band, which a quoted continuation never widens
    if not all(_within(box, band) for box in boxes):
        return None
    for index in range(last + 1, len(page.lines)):
        above, line = page.lines[index - 1], page.lines[index]
        if above.box is None or above.font is None or line.box is None or line.font is None:
            break
        gap, height = above.box[1] - line.box[3], above.box[3] - above.box[1]
        if not -_LEADING * height <= gap <= _LEADING * height or abs(line.font.size - above.font.size) > _SIZE:
            break
        if not _within(line.box, band) or _is_lead(page.text, line, line.words, page.size):
            break
        members.append(index)
        boxes.append(line.box)
    return _Block(frozenset(members), _union(boxes), band)


def _barriers(page: _Page, captions: frozenset[int]) -> dict[int, str]:
    """Return the lines no region crosses with their kind: heading, body, margin (running heads, page numbers), caption, table."""
    boxed = [(index, line.box, line.font) for index, line in enumerate(page.lines) if line.box is not None and line.font is not None]
    sized = {index: box for index, box, font in boxed if abs(font.size - page.size) <= _BODY_SIZE}
    wide = {index for index in sized if _prose(page.lines[index], _column(page))}

    def touching(box: Box, other: Box) -> bool:
        height = box[3] - box[1]
        return box[0] < other[2] and other[0] < box[2] and max(box[1] - other[3], other[1] - box[3]) <= height

    body = wide | {index for index, box in sized.items() if any(touching(box, sized[other]) for other in wide)}
    headings = {index for index, _, font in boxed if font.size > page.size + _BODY_SIZE}
    _, bottom, _, top = page.cropbox
    margin = (top - bottom) * _MARGIN
    margins = {index for index, box, _ in boxed if box[1] >= top - margin or box[3] <= bottom + margin}
    kinds = (("heading", headings), ("body", body), ("margin", margins), ("caption", captions), ("table", page.tables))
    return {index: kind for kind, members in kinds for index in members}  # a later kind wins


def _pixels(cropbox: Box, box: Box) -> tuple[slice, slice]:
    """Return the rows and columns of an ink mask (`_ANALYSIS_SCALE`, row 0 at the crop box's top) inside a box."""
    rows = (math.ceil((cropbox[3] - box[3]) * _ANALYSIS_SCALE), math.floor((cropbox[3] - box[1]) * _ANALYSIS_SCALE))
    columns = (math.ceil((box[0] - cropbox[0]) * _ANALYSIS_SCALE), math.floor((box[2] - cropbox[0]) * _ANALYSIS_SCALE))
    return slice(max(rows[0], 0), max(rows[1], 0)), slice(max(columns[0], 0), max(columns[1], 0))


def _extent(page: _Page, window: npt.NDArray[np.bool_], top: int, left: int) -> Box | None:
    """Return the box of the ink of a mask's window whose first row and column are `top` and `left`, None without ink."""
    rows, columns = np.flatnonzero(window.any(axis=1)), np.flatnonzero(window.any(axis=0))
    if not len(rows):
        return None
    x, y, scale = page.cropbox[0], page.cropbox[3], _ANALYSIS_SCALE
    first, last, start, end = top + int(rows[0]), top + int(rows[-1]) + 1, left + int(columns[0]), left + int(columns[-1]) + 1
    return (x + start / scale, y - last / scale, x + end / scale, y - first / scale)


def _runs(flags: npt.NDArray[np.bool_], gap: float) -> list[tuple[int, int]]:
    """Return the runs (start, end) of the true entries of `flags` that at least `gap` false entries part."""
    found = np.flatnonzero(flags)
    breaks = np.flatnonzero(np.diff(found) > gap)
    bounds = zip([0, *(breaks + 1)], [*breaks, len(found) - 1], strict=True) if len(found) else ()
    return [(int(found[start]), int(found[end]) + 1) for start, end in bounds]


def _page(page_object: Any, page_layout: layout.PageLayout) -> _Page | None:  # noqa: ANN401 - an untyped pypdfium2 page
    """Return the page's geometry without barriers and caption blocks, None when its crop box is not the page PDFium renders."""
    cropbox: Box = tuple(page_object.get_cropbox())
    if abs(cropbox[2] - cropbox[0] - page_object.get_width()) > _EDGE or abs(cropbox[3] - cropbox[1] - page_object.get_height()) > _EDGE:
        return None
    centre, wide = (cropbox[0] + cropbox[2]) / 2, _COLUMN_WIDTH * (cropbox[2] - cropbox[0])
    boxes = [line.box for line in page_layout.lines if line.box is not None and line.box[2] - line.box[0] >= wide]
    two_column = sum(box[2] <= centre for box in boxes) >= _COLUMN_LINES and sum(box[0] >= centre for box in boxes) >= _COLUMN_LINES
    bitmap = page_object.render(scale=_ANALYSIS_SCALE, grayscale=True, draw_annots=False, may_draw_forms=False)
    try:
        mask = np.asarray(bitmap.to_pil()) < _INK  # a new array: the bitmap's buffer is released below
    finally:
        bitmap.close()
    artwork = mask.copy()
    for left, bottom, right, top in (word.box for line in page_layout.lines for word in line.words):
        artwork[_pixels(cropbox, (left - _EDGE, bottom - _EDGE, right + _EDGE, top + _EDGE))] = False
    return _Page(page_layout.text, page_layout.lines, cropbox, two_column, _body_size(page_layout.lines), mask, artwork)


def _ink(page: _Page, region: Box, *, upward: bool) -> tuple[Box | None, bool]:
    """Return the box of the ink inside a region without its outer rules and decorations (module notes), None without ink.

    The flag tells whether a rule left out lies outside the decoration zone, so that it may be the figure's.
    """
    rows, columns = _pixels(page.cropbox, region)
    window = page.mask[rows, columns]
    runs = _runs(window.any(axis=1), 1)
    runs = runs if upward else runs[::-1]  # from the far edge inward
    scale, height = _ANALYSIS_SCALE, page.mask.shape[0]
    zone = (page.cropbox[3] - page.cropbox[1]) * _DECORATION * scale  # pixels of the decoration zone at the top and bottom edge
    rule = False
    while runs:
        start, end = runs[0]
        gap = (runs[1][0] - end if upward else start - runs[1][1]) if len(runs) > 1 else math.inf
        decoration = rows.start + end <= zone if upward else rows.start + start >= height - zone
        if gap < _SEPARATION * scale or not (end - start <= _RULE * scale or decoration):
            break
        rule, runs = rule or not decoration, runs[1:]
    first, last = min((run[0] for run in runs), default=0), max((run[1] for run in runs), default=0)
    box = _extent(page, window[first:last], rows.start + first, columns.start)
    if box is None or min(box[2] - box[0], box[3] - box[1]) < _FIGURE:  # none, or a stray mark between lines
        return None, rule
    return box, rule


def _side(page: _Page, block: _Block, *, upward: bool) -> _Side:
    """Return the region beyond the caption block's top (`upward`) or bottom up to the nearest barrier in its band."""
    left, right = block.band

    def beyond(box: Box) -> bool:
        in_band = box[0] < right - _EDGE and box[2] > left + _EDGE
        return in_band and (box[1] >= block.box[3] - _EDGE if upward else box[3] <= block.box[1] + _EDGE)

    found = [(index, box) for index in page.barriers if index not in block.lines and (box := page.lines[index].box) is not None and beyond(box)]
    found.sort(key=lambda item: (item[1][1] if upward else -item[1][3], item[0]))  # the nearest first
    nearest = found[0] if found else None
    if upward:
        region = (left, block.box[3] + _GAP, right, page.cropbox[3] if nearest is None else nearest[1][1] - _GAP)
    else:
        region = (left, page.cropbox[1] if nearest is None else nearest[1][3] + _GAP, right, block.box[1] - _GAP)
    owner = next((kind for index, _ in found if (kind := page.barriers[index]) in {"caption", "table"}), "")  # only a caption ends a table
    ink, rule = _ink(page, region, upward=upward)
    headings = [box for index, box in found if page.barriers[index] == "heading"]
    heading = ink is not None and any((box[1] - ink[3] if upward else ink[1] - box[3]) <= _LABEL for box in headings)
    return _Side(region, ink, None if nearest is None else page.blocks.get(nearest[0]), owner == "table", rule or heading)


def _flawed(page: _Page, block: _Block, side: _Side, *, upward: bool) -> Refusal | None:
    """Return why a side's ink is not one whole figure: contaminated, competing regions or clipped (module notes)."""
    region, ink = side.region, side.ink
    assert ink is not None  # noqa: S101 - only a side with ink is judged
    named = [page.lines[index] for index in block.lines]  # the lines that may name the figure's panels
    labels: list[Box] = []
    for index, line in enumerate(page.lines):
        box = line.box
        if box is None or index in page.barriers:
            continue
        meets = box[0] < region[2] and box[2] > region[0] and box[1] < region[3] and box[3] > region[1]
        inside = box[0] >= region[0] and box[2] <= region[2] and box[1] >= region[1] and box[3] <= region[3]
        if meets and not inside:
            return "contaminated"
        if inside and box[1] < ink[3] and box[3] > ink[1]:  # a line of the ink, not of a decoration left out
            named.append(line)
            labels.append(box)

    rows, columns = _pixels(page.cropbox, ink)
    artwork = np.zeros_like(page.artwork)
    artwork[rows, columns] = page.artwork[rows, columns]  # the artwork of the ink alone

    def near(box: Box, other: Box) -> bool:
        return max(box[0] - other[2], other[0] - box[2], box[1] - other[3], other[1] - box[3]) <= _LABEL

    def drawn(box: Box) -> bool:  # artwork itself, not its bounding box, lies within `_LABEL` of the box
        return bool(artwork[_pixels(page.cropbox, (box[0] - _LABEL, box[1] - _LABEL, box[2] + _LABEL, box[3] + _LABEL))].any())

    reach: list[Box] = []
    while joined := [label for label in labels if drawn(label) or any(near(label, other) for other in reach)]:
        reach += joined
        labels = [label for label in labels if label not in joined]
    if labels or not artwork.any():
        return "contaminated"
    groups = max(len(_runs(artwork.any(axis=axis), _PANEL * _ANALYSIS_SCALE)) for axis in (0, 1))
    names = {name.lower() for line in named for name in _PANEL_NAME.findall(page.text, line.start, line.end)}
    if groups > max(len(names), 1):
        return "competing_regions"
    far = region[3] - ink[3] if upward else ink[1] - region[1]
    return "clipped" if side.uncertain or min(ink[0] - region[0], region[2] - ink[2], far) <= _EDGE else None


def _crop(page: _Page, ours: _Block) -> Box | Refusal:
    """Return the crop of the one figure region of the caption block, or why there is none."""
    blocks: dict[int, _Block] = {}
    for index, line in enumerate(page.lines):
        if index not in ours.lines and index not in blocks and _is_lead(page.text, line, line.words, page.size):
            other = _block(page, index, index)
            if other is not None:
                blocks.update(dict.fromkeys(other.lines, other))
    tables = frozenset(index for index, line in enumerate(page.lines) if _TABLE.match(page.text, line.start, line.end))
    page = dataclasses.replace(page, blocks=blocks, tables=tables)
    page = dataclasses.replace(page, barriers=_barriers(page, ours.lines | frozenset(blocks)))
    chosen: list[tuple[_Side, bool]] = []
    for upward in (True, False):
        side = _side(page, ours, upward=upward)
        if side.ink is not None and (side.neighbour is None or _side(page, side.neighbour, upward=upward).ink is not None):
            chosen.append((side, upward))  # a shared side is the neighbour's when the neighbour has no figure of its own
    if len(chosen) != 1 or chosen[0][0].table:  # a side a table's caption may own competes, yet is never the figure's
        return "competing_regions" if len(chosen) > 1 else "no_region"
    side, upward = chosen[0]
    flaw = _flawed(page, ours, side, upward=upward)
    if flaw is not None:
        return flaw
    region, ink = side.region, side.ink
    assert ink is not None  # noqa: S101 - a chosen side has ink
    return (max(region[0], ink[0] - _PAD), max(region[1], ink[1] - _PAD), min(region[2], ink[2] + _PAD), min(region[3], ink[3] + _PAD))


def _render(page_object: Any, crop: Box = (0, 0, 0, 0)) -> Image.Image:  # noqa: ANN401 - an untyped pypdfium2 page
    """Render the page without the points `crop` cuts off its left, bottom, right and top with the profile `RENDER`."""
    bitmap = page_object.render(scale=_CROP_SCALE, crop=crop, draw_annots=False, may_draw_forms=False, rev_byteorder=True)
    try:
        return bitmap.to_pil().convert("RGB")  # a copy: the bitmap's buffer is released below
    finally:
        bitmap.close()


def _inked(mask: npt.NDArray[np.bool_], edges: Sequence[int], index: int, line: int) -> bool:
    """Whether a column (`index` 0 or 2) or row (1 or 3) of a mask holds ink between the two edges on the other axis.

    `edges` are the first column, first row, last column and last row of a rectangle.
    """
    left, top, right, bottom = edges
    return bool((mask[line, left : right + 1] if index % 2 else mask[top : bottom + 1, line]).any())


def _snapped(mask: npt.NDArray[np.bool_], region: Region) -> list[int] | None:
    """Return the edges (`_inked`) of a stated region moved to white (module notes), None when one has no white line in reach."""
    sizes = (mask.shape[1], mask.shape[0]) * 2
    stated = [min(int(share * size), size - 1) for share, size in zip(region, sizes, strict=True)]
    edges = list(stated)
    for _ in range(_ROUNDS):
        before = list(edges)
        for index, (size, line) in enumerate(zip(sizes, stated, strict=True)):
            reach, outward = int(_SNAP * size), 1 if index > 1 else -1
            moves = sorted(range(-reach, reach + 1), key=lambda move: (abs(move), -move))  # the nearest first, of two the outer one
            places = (line + move * outward for move in moves)
            edges[index] = next((place for place in places if 0 <= place < size and not _inked(mask, edges, index, place)), line)
        if edges == before:
            return None if any(_inked(mask, edges, index, line) for index, line in enumerate(edges)) else edges
    return None


def _cut(document: Any, page: int, region: Region) -> tuple[Box, Image.Image] | Refusal:  # noqa: ANN401 - an untyped pypdfium2 document
    """Return the rectangle and the image of a stated region, judged and cut on the same pixels (module notes), or why there is none."""
    page_object = document[page - 1]
    try:
        image = _render(page_object)  # the whole page as it is displayed
    finally:
        page_object.close()
    mask = np.asarray(image.convert("L")) < _INK
    snapped = _snapped(mask, region)
    if snapped is None:
        return "clipped"
    left, top, right, bottom = snapped
    window = mask[top : bottom + 1, left : right + 1]
    rows, columns = np.flatnonzero(window.any(axis=1)), np.flatnonzero(window.any(axis=0))
    if not len(rows) or min(np.ptp(rows), np.ptp(columns)) + 1 < _FIGURE * _CROP_SCALE:
        return "no_region"
    edges = [left + int(columns[0]), top + int(rows[0]), left + int(columns[-1]), top + int(rows[-1])]
    for _ in range(round(_PAD * _CROP_SCALE)):  # line by line, each judged over the extent reached: the outermost lines stay free of ink
        for index, step in enumerate((-1, -1, 1, 1)):
            line = edges[index] + step
            if 0 <= line < mask.shape[1 - index % 2] and not _inked(mask, edges, index, line):
                edges[index] = line
    left, top, right, bottom = edges[0], edges[1], edges[2] + 1, edges[3] + 1
    box = (left / _CROP_SCALE, (image.height - bottom) / _CROP_SCALE, right / _CROP_SCALE, (image.height - top) / _CROP_SCALE)
    return box, image.crop((left, top, right, bottom))


def _spans_pages(quote: str, pages: Sequence[str], page: int) -> bool:
    """Whether the quote verifies only across the break after the stated page or the one before it."""
    return any(
        not quotes.locate_quote(quote, pages[start - 1], document=pages)
        and quotes.verify_quote(quote, pages, start).status in {"verified", "verified_normalized"}
        for start in (page - 1, page)
        if 1 <= start <= len(pages)
    )


def _line_bounds(page_text: str) -> list[tuple[int, int]]:
    """Return the start and end of each line of a page text without its break: those of its layout."""
    bounds: list[tuple[int, int]] = []
    offset = 0
    for kept in page_text.splitlines(keepends=True):
        bounds.append((offset, offset + len(kept.splitlines()[0])))
        offset += len(kept)
    return bounds


def _anchor(document: Any, texts: text.PageTexts, request: FigureRequest, start: int, end: int) -> tuple[_Page, _Block] | Refusal:  # noqa: ANN401 - an untyped pypdfium2 document
    """Return the requested page's geometry and the block of the caption quoted at these offsets of its text, or why there is none."""
    page_text = texts.pages[request.page - 1]
    bounds = _line_bounds(page_text)
    first = next(index for index, (left, right) in enumerate(bounds) if left <= start < right)
    last = next(index for index, (left, right) in enumerate(bounds) if left < end <= right)
    page_layout = layout.read_page_layout(document, texts, request.page)
    lines = page_layout.lines if page_layout is not None else ()
    if page_text[bounds[first][0] : start].strip() or not _is_lead(page_text, bounds[first], lines[first].words if lines else (), _body_size(lines)):
        return "not_a_caption"
    if page_layout is None:
        return "no_geometry"
    with contextlib.closing(document[request.page - 1]) as page_object:
        page = _page(page_object, page_layout)
    if page is None:
        return "no_geometry"
    block = _block(page, first, last)
    return "not_a_caption" if block is None else (page, block)


def _wording(page: _Page, block: _Block) -> str:
    """Return a caption block's text in one line, its hyphenation at line ends undone.

    PDFium's mark of a hyphen at a line end reads as a hyphen where no word is joined (before a digit), any other
    character without a printed form as U+FFFD.
    """
    raw = page.text[page.lines[min(block.lines)].start : page.lines[max(block.lines)].end]
    words = quotes.normalize(quotes.join_wraps(raw)).replace(chr(0xFFFE), "-")
    return "".join(char if char.isprintable() else "\N{REPLACEMENT CHARACTER}" for char in words)


def _resolve(document: Any, texts: text.PageTexts, request: FigureRequest, display: tuple[int, int]) -> FigureCrop:  # noqa: ANN401 - an untyped pypdfium2 document
    """Resolve one request (`resolve_figures`)."""

    def outcome(refusal: Refusal | None, caption: CaptionLocator | None = None, box: Box | None = None) -> FigureCrop:
        return FigureCrop(request, caption, box, COORDINATES, None, None, texts.sha256, texts.pages_sha256, RENDER, refusal, None)

    def cropped(caption: CaptionLocator, box: Box, image: Image.Image) -> FigureCrop:
        if min(display[0] / image.width, display[1] / image.height) > MAX_UPSCALE:  # the fit of the pixels PDFium rendered
            return outcome("too_few_pixels", caption, box)
        png = io.BytesIO()
        image.save(png, format="PNG")
        words = None if isinstance(anchor, str) else _wording(*anchor)
        return dataclasses.replace(outcome(None, caption, box), pixels=image.size, image=png.getvalue(), text=words)

    if not 1 <= request.page <= len(texts.pages):
        return outcome("caption_not_on_page")
    page_text = texts.pages[request.page - 1]
    found = quotes.locate_quote(request.caption, page_text, minimum=_CAPTION_CHARS, document=texts.pages)
    if not found:
        return outcome("caption_spans_pages" if _spans_pages(request.caption, texts.pages, request.page) else "caption_not_on_page")
    (status, start, end), *others = found
    if others and request.region is None:
        return outcome("duplicate_anchor")
    caption = CaptionLocator(request.page, start, end, status)
    anchor = _anchor(document, texts, request, start, end)
    if request.region is not None:
        cut = _cut(document, request.page, request.region)
        return outcome(cut, caption) if isinstance(cut, str) else cropped(caption, *cut)
    if isinstance(anchor, str):
        return outcome(anchor, caption)
    box = _crop(*anchor)
    if isinstance(box, str):
        return outcome(box, caption)
    edges = anchor[0].cropbox
    with contextlib.closing(document[request.page - 1]) as page_object:
        image = _render(page_object, (box[0] - edges[0], box[1] - edges[1], edges[2] - box[2], edges[3] - box[3]))
    return cropped(caption, box, image)


def list_captions(pages: Sequence[str]) -> tuple[tuple[int, str], ...]:
    """Return every line of the page texts that reads as a figure caption, as its 1-based page and a quote, each pair once in page order.

    Such a line starts with a figure label and number followed by a delimiter, the line end or a capital letter
    (`_is_lead` on the text alone). The quote is the normalized line without a word split at its end, with the lines
    below it until it holds `_CAPTION_LETTERS` letters, so `resolve_figures` finds it again.
    """

    def quoted(raw: str) -> str:
        words = quotes.normalize(quotes.join_wraps(raw)).split(" ")
        return " ".join(words[:-1] if words[-1].endswith(_BROKEN) else words)

    found: list[tuple[int, str]] = []
    for number, page_text in enumerate(pages, start=1):
        bounds = _line_bounds(page_text)
        for index, (start, end) in enumerate(bounds):
            if _is_lead(page_text, (start, end), (), 0.0):
                quotes_to_line = (quoted(page_text[start:last]) for _, last in bounds[index:])
                enough = (quote for quote in quotes_to_line if sum(map(str.isalpha, quote)) >= _CAPTION_LETTERS)
                found.append((number, next(enough, quoted(page_text[start:end]))))
    return tuple(dict.fromkeys(found))


def resolve_figures(pdf: Path, texts: text.PageTexts, requests: Sequence[FigureRequest], *, display: tuple[int, int]) -> tuple[FigureCrop, ...]:
    """Resolve a group of one or two figure requests on a PDF, each member on its own.

    Parameters
    ----------
    pdf : Path
        The PDF file the page texts were read from.
    texts : evidence.text.PageTexts
        Its page texts, as `evidence_text.load_page_texts` serves them.
    requests : Sequence[FigureRequest]
        One or two requests, each a physical page, a caption quote and optionally the figure's region on that page.
    display : tuple[int, int]
        Width and height in pixels of the box the renderer proposes to show a figure in; a crop whose rendered pixels it
        would enlarge more than `MAX_UPSCALE` times is refused (`too_few_pixels`).

    Returns
    -------
    tuple[FigureCrop, ...]
        One outcome per request in order: the crop rectangle and its PNG, or the refusal reason with the caption
        locator when the caption verified; a refused member leaves its partner as it is.

    Raises
    ------
    ValueError
        If there are not one or two requests, the display box is not positive, or the PDF bytes have another sha256
        than the page texts.

    """
    if not 1 <= len(requests) <= 2:  # noqa: PLR2004 - a group is one figure or a pair
        msg = f"a figure group has one or two requests, not {len(requests)}"
        raise ValueError(msg)
    if min(display) < 1:
        msg = f"the display box {display} must be positive"
        raise ValueError(msg)
    data = pdf.read_bytes()
    sha256 = hashlib.sha256(data).hexdigest()
    if sha256 != texts.sha256:
        msg = f"{pdf} has sha256 {sha256}, its page texts were read from {texts.sha256}"
        raise ValueError(msg)
    document = pdfium.PdfDocument(data)
    try:
        return tuple(_resolve(document, texts, request, display) for request in requests)
    finally:
        document.close()
