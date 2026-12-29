"""Workbook output of a literature project: works, matrices, methods, relations and implementations, a sheet for each (REFERENCE.md section 6).

Responsibilities:
  - Project the records of the shown works (`outputs_checks.shown_project`, no excluded work) onto the sheets, in this
    order: works (a row per work with the project's `presentation.xlsx_columns` first, theme and sub-theme as a column
    each, and «Preprint» in the PDF version column where the filed PDF is the preprint of the published entry,
    `schema.Metadata.holds_preprint`), one sheet per matrix of the project (the works that show something in it), by method (family, method, works),
    builds on (a work and the works that extend, adopt from or use it), implementations (guiding question, building
    block, implementations) and the legend (what each sheet holds with its number of rows, the tiers and the codes of
    the matrices, the order of the works, the marking rule)
  - Leave out a sheet without rows (never the works and the legend) and a column without a value in its sheet
  - Give the works and the matrix sheets an autofilter, and the three outline sheets Excel's row grouping: a bold group
    row above its rows, everything below the first level collapsed
  - Make each column as wide as its texts need (module notes) and wrap what is longer
  - Link a work's citation label to its filed PDF and its key to its web page wherever a sheet shows them, and the words
    of `code` and `weights` to their first address (module notes)
  - Fill a matrix cell with a pale tone of its code's `light` colour under black text, joined codes with that of their
    first coloured one; no other cell has a fill
  - Mark every statement, matrix cell and relation whose item is `unverified` or `missing` (`outputs_checks.item_status`;
    a cell that needs no quote has no status and stays unmarked) in italic grey, a tinted cell in italics alone, a text
    of the implementations sheet followed by its status word, and the title of every work whose bibliography was not
    found in OpenAlex or Crossref (`outputs_checks.bibliography_found`) the same way, followed by its label
  - Serialise the workbook in memory and return its bytes with the rows per sheet, the number of marked cells, the
    counts of the `unverified` and `missing` statement items and the works not found; a process temporary folder
    (openpyxl's scratch) inside a project refuses first

Design principles:
  - The workbook's bytes are a pure function of the project: document times and zip member times are fixed
    (`common.files.fix_zip_times`), widths follow from the texts alone and no formula or error value is written (every
    text is a string, also one that starts with `=` or reads `#N/A`)
  - Texts and web addresses lose the characters XML 1.0 cannot hold (control characters other than tab and line breaks,
    surrogates, U+FFFE and U+FFFF); a text longer than an Excel cell holds (32,767 UTF-16 code units) refuses the build
    instead of being cut, and the error names the sheet, the cell and what its row shows
  - Headers, sheet names and words come from one table per project language; the aspects' name (`aspects_label`, else
    «Aspekte» or «Aspects») fills the `{name}` of their headers, and a matrix sheet is named by the matrix's label under
    Excel's rules for sheet names
  - The works and matrix sheets and the works of a building block follow the one order of the outputs, the deck's
    (`project_sorting.chapters`); questions and blocks follow the taxonomy, the other outlines put the larger group first
    and in it the works by tier or relation, then the newest first
  - A tier stands as its code (its key) in every sheet, as in the deck; the legend gives its label and description
  - The look is the same in every project and theme, with Excel's automatic text colour, so copied rows carry no colours
    but the matrix tints

This module does NOT:
  - Show quotes, verify quotes, load the project, take its lock or write a file
    (`outputs_build` does)

Notes:
  The item path whose status decides: `how` and `transfer` by `implementations[<legacy_id>]`, a claim by
  `claims.<name>`, the scope by `matrix.scope`, a matrix cell by `matrix.cells.<column>`, a relation by
  `relations[<id>]`. The works sheet counts the claims, the scope and every `how` and `transfer` whose item is
  `unverified` or `missing`; the build summary counts each of these items once (an implementation's `how` and `transfer` as one), not
  the matrix cells and relations, nor the other evidence items of the graph projection that `status` and the page count.
  Links: a PDF as `../pdfs/<path>` and an http(s) address, both percent-encoded; any other address gets no link and the
  text stays plain. A work's web page is its DOI's (an arXiv id is stored as its DOI), without a DOI the open-access
  address, else the OpenAlex record. Project `xlsx_columns` without `citation` leave the works sheet without a PDF link.
  A group heading of «builds on» names its target work without a link.
  Column width (`_width`), one rule for all sheets: the longest line among header and cells sets it, up to a cap of 60
  digits, Excel's unit, at which a longer text wraps. Outliers wrap too and do not count: cells longer than 1.5 times
  what 9 of 10 cells of the column need, so none in a column of fewer than ten. The header's longest word always fits.
  A group row does not count and does not wrap: its text runs on over the empty cells beside it.
  Row height: Excel fits a row without a stored height to its wrapped texts when it opens the file, so visible rows
  store none. Whether it does so for a row that opens hidden is not documented, so a hidden row of several lines stores
  its height, estimated from the wrapped texts and rather too high than too low.

"""

import math
import re
import textwrap
from collections import Counter
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO
from itertools import count, pairwise
from types import MappingProxyType
from typing import TYPE_CHECKING, cast
from urllib.parse import quote
from zipfile import ZIP_DEFLATED, ZipFile

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import Outline
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.writer.excel import ExcelWriter

from literature_evidence_map import common
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_sorting as sorting
from literature_evidence_map.project import project_store as store

from . import outputs_checks as checks
from . import outputs_slides as slides

if TYPE_CHECKING:
    from openpyxl.cell.cell import Cell

_FIXED_TIME = datetime(2000, 1, 1)  # noqa: DTZ001 - a fixed document time, not a clock reading
_MAX_TEXT = 32_767  # UTF-16 code units in an Excel cell; openpyxl would cut a longer text without notice
_NOT_XML = re.compile(r"[^\t\n\r\x20-\U0000D7FF\U0000E000-\U0000FFFD\U00010000-\U0010FFFF]")  # a character outside XML 1.0
_MAX_NAME, _NOT_NAME = 31, re.compile(r"[\[\]:*?/\\\s]+")  # Excel's rules for a sheet name; line breaks and tabs become a space too
_ROLES = ("extends", "adopts", "uses")  # the relations of the «builds on» sheet, the strongest first
_CODE = "code."  # prefix of a matrix column's key: a project's column key may equal one of the fixed keys
_IDENTITY = ("label", "year", "tier", "method")  # the columns before a matrix's own, which stay in view
_WORK_COLUMNS = ("result", "limit", "title", "code", "weights", "implementations", "pdf_version", "unchecked", "key")  # after the chosen columns
_METHOD_COLUMNS = ("label", "year", "tier", "method_short", "mechanism", "result", "key")
_RELATION_COLUMNS = ("role", "label", "year", "tier", "detail", "page", "key")
_IMPLEMENTATION_COLUMNS = ("label", "tier", "name", "how", "transfer", "aspects", "transfer_aspects", "key")
_LEGEND_COLUMNS = ("sheet", "symbol", "about", "rows", "omitted")
_CHOSEN: Mapping[str, tuple[str, ...]] = MappingProxyType(  # the sheet's columns of a name in `xlsx_columns` where they are not that name
    {"citation": ("label",), "cluster": ("theme", "subtheme")},
)
# Column widths in digits of the sheet's font, Excel's unit (module notes): the bounds, what counts as an outlier and the room beside a text.
_LEAST, _CAP = 6, 60
_USUAL, _OUTLIER = 0.9, 1.5  # an outlier needs more than 1.5 times what 9 of 10 cells do
_WIDE, _BOLD = 1.3, 1.1  # a capital, `m` or `w` against a digit, bold against plain text
_MARGIN, _BUTTON, _INDENT = 2, 3, 1.5  # the cell's margins, a header's filter button, an outline level
_LINE, _MAX_HEIGHT = 15, 409  # points of a line of text and of the highest row Excel holds
# Texts as (German, English) pairs: sheet names, what a sheet holds, column headers (`{name}`: the aspects' name) and words.
_SHEET_NAMES: Mapping[str, tuple[str, str]] = MappingProxyType(
    {
        "works": ("Arbeiten", "Works"),
        "methods": ("Nach Methode", "By method"),
        "relations": ("Baut auf", "Builds on"),
        "implementations": ("Umsetzungen", "Implementations"),
        "legend": ("Legende", "Legend"),
    },
)
_ABOUT: Mapping[str, tuple[str, str]] = MappingProxyType(
    {
        "works": ("Eine Zeile je Arbeit.", "One row per work."),
        "matrix": (
            "Die Kürzel der Matrix, eine Zeile je Arbeit; Arbeiten ohne aussagekräftiges Kürzel sind weggelassen.",
            "The codes of the matrix, one row per work; works without a telling code are left out.",
        ),
        "methods": (
            "Arbeiten nach Methodenfamilie und Methode, unter jeder ihrer Familien; das Plus am Rand öffnet eine Gruppe.",
            "Works by method family and method, under each of their families; the plus at the margin opens a group.",
        ),
        "relations": (
            "Arbeiten, auf denen andere des Projekts aufbauen, und darunter diese; das Plus am Rand öffnet eine Gruppe.",
            "Works others of the project build on, and below each the works that do; the plus at the margin opens a group.",
        ),
        "implementations": (
            "Umsetzungen nach Leitfrage und Baustein, unter jedem ihrer Bausteine; das Plus am Rand öffnet eine Gruppe.",
            "Implementations by guiding question and building block, under each of their blocks; the plus at the margin opens a group.",
        ),
    },
)
_HEADERS: Mapping[str, tuple[str, str]] = MappingProxyType(
    {
        "key": ("Schlüssel", "Key"),
        "label": ("Zitierlabel", "Citation label"),
        "title": ("Titel", "Title"),
        "year": ("Jahr", "Year"),
        "tier": ("Stufe", "Tier"),
        "theme": ("Thema", "Theme"),
        "subtheme": ("Unterthema", "Sub-theme"),
        "method": ("Methode", "Method"),
        "method_short": ("Begriff", "Term"),
        "area": ("Bereich", "Area"),
        "contribution": ("Beitragsart", "Contribution"),
        "mechanism": ("Mechanismus", "Mechanism"),
        "result": ("Ergebnis", "Result"),
        "limit": ("Geltungsbereich", "Limit"),
        "code": ("Code", "Code"),
        "weights": ("Gewichte", "Weights"),
        "implementations": ("Umsetzungen", "Implementations"),
        "pdf_version": ("PDF-Fassung", "PDF version"),
        "unchecked": ("Ungeprüfte Aussagen", "Unchecked statements"),
        "scope": ("Geltung", "Scope"),
        "role": ("Beziehung", "Relation"),
        "detail": ("Was übernommen wird", "What is taken up"),
        "page": ("Seite", "Page"),
        "name": ("Umsetzung", "Implementation"),
        "how": ("Wie", "How"),
        "transfer": ("Transfer", "Transfer"),
        "aspects": ("{name}", "{name}"),
        "transfer_aspects": ("{name} im Transfer", "{name} in transfer"),
        "sheet": ("Blatt", "Sheet"),
        "symbol": ("Kürzel", "Code"),  # of a tier or a matrix, apart from a work's source code
        "about": ("Inhalt", "Contents"),
        "rows": ("Zeilen", "Rows"),
        "omitted": ("Weggelassene Arbeiten", "Works left out"),
    },
)
_WORDS: Mapping[str, tuple[str, str]] = MappingProxyType(
    {
        "aspects": ("Aspekte", "Aspects"),  # the project's name for its aspects when it sets no `aspects_label`
        "work": ("Arbeit", "work"),
        "works": ("Arbeiten", "works"),
        "implementation": ("Umsetzung", "implementation"),
        "implementations": ("Umsetzungen", "implementations"),
        "no_family": ("(ohne Familie)", "(no family)"),
        "no_method": ("(ohne Methode)", "(no method)"),
        "no_block": ("(ohne Baustein)", "(no block)"),
        "other": ("(andere)", "(other)"),  # question of an implementation without assignment whose text names no guiding question
        "extends": ("erweitert", "extends"),  # the relation words of the page
        "adopts": ("übernimmt aus", "adopts from"),
        "uses": ("verwendet", "uses"),
        "links": (
            "Das Zitierlabel öffnet das abgelegte PDF, der Schlüssel die Webseite der Arbeit (ihre DOI).",
            "The citation label opens the filed PDF, the key the work's web page (its DOI).",
        ),
        "order": (
            "Arbeiten und Matrizen stehen in der Reihenfolge der Präsentation: nach Stufe, Thema und Unterthema, darin die neuesten zuerst.",
            "Works and matrices stand in the order of the deck: by tier, theme and sub-theme, the newest first within each.",
        ),
        "marking": (
            "Kursiv grau: im PDF-Text nicht bestätigt (in einer eingefärbten Zelle nur kursiv), bei einer Umsetzung mit dem Status: "
            f"[{checks.STATUS_LABELS['de']['unverified']}] oder, ohne Zitat, [{checks.STATUS_LABELS['de']['missing']}]. "
            f"Ein kursiv grauer Titel: Bibliografie {checks.BIBLIOGRAPHY_LABELS['de']}.",
            "Italic grey: not confirmed in the PDF text (in a tinted cell italics alone), for an implementation with its status: "
            f"[{checks.STATUS_LABELS['en']['unverified']}] or, without a quote, [{checks.STATUS_LABELS['en']['missing']}]. "
            f"An italic grey title: bibliography {checks.BIBLIOGRAPHY_LABELS['en']}.",
        ),
        "evidence": (
            "Zitat und Seite jeder Aussage stehen auf der Seite des Wissensgraphen.",
            "The quote and page of every statement stand on the knowledge graph page.",
        ),
    },
)
_FACE = "Calibri"  # Excel's default font, named with its size because a font without them would fall back to another
_HEADER = Font(name=_FACE, size=11, bold=True)
_MARK = Font(name=_FACE, size=11, italic=True, color="808080")
_LINK = Font(name=_FACE, size=11, color="0563C1", underline="single")
_SHARE = 0.3  # of a code's colour in the fill of its cells, the rest is white


@dataclass(frozen=True, slots=True)
class _Styled:
    """A cell text with a link target, the marking of an unconfirmed item or the fill of its matrix code (`#rrggbb`)."""

    text: str
    link: str | None = None
    marked: bool = False
    tint: str | None = None


type _Cell = str | int | None | _Styled


@dataclass(frozen=True, slots=True)
class _Row:
    """A row: what it shows, as an error names it, its cells by column key and its outline level; a row above a deeper one heads a group."""

    origin: str
    cells: Mapping[str, _Cell]
    level: int = 0


@dataclass(frozen=True, slots=True)
class _Sheet:
    """A sheet: its name, what it holds, its columns with their headers and its rows.

    `frozen` counts the columns that stay in view beside the header; `omitted` and `codes` are the works left out of a
    matrix sheet and the codes of its matrix, for the legend.
    """

    title: str
    about: str
    headers: Mapping[str, str]
    rows: list[_Row]
    frozen: int = 0
    filtered: bool = False
    omitted: int | None = None
    codes: Collection[schema.MatrixCode] = ()


@dataclass(frozen=True, slots=True)
class XlsxSummary:
    """Result of a build: rows below the header per sheet name, marked cells, status counts and the works not found.

    `unverified` and `missing` count the items behind the workbook's statements, each once (module notes), not every
    evidence item of the project; `not_found` holds the keys of the works whose bibliography was not found in OpenAlex
    or Crossref, in project order.
    """

    rows: Mapping[str, int]
    marked_cells: int
    unverified: int
    missing: int
    not_found: tuple[str, ...]


def _text(value: str) -> str:
    """Return the text without the characters XML 1.0 cannot hold; every cell text, web address and sheet name passes here."""
    return _NOT_XML.sub("", value)


def _sheet_name(label: str, taken: set[str]) -> str:
    """Return the label as a sheet name by Excel's rules and add it to the names `taken` (case-folded).

    Forbidden characters become a space, apostrophes at the ends go, a name taken already gets a number, and the text
    before the number is shortened to `_MAX_NAME` UTF-16 code units in all, back to its last whole word where it has
    several; a label that leaves nothing gives «Matrix».
    """
    base = _NOT_NAME.sub(" ", _text(label)).strip(" '") or "Matrix"
    for number in count(1):
        suffix = f" ({number})" if number > 1 else ""
        shortened = base.encode("utf-16-le")[: 2 * (_MAX_NAME - len(suffix))].decode("utf-16-le", "ignore")
        if shortened != base and not base[len(shortened)].isspace():
            shortened = shortened.rpartition(" ")[0] or shortened
        name = shortened.rstrip(" '") + suffix
        if name.casefold() not in taken:
            break
    taken.add(name.casefold())
    return name


def _web(addresses: Iterable[str]) -> str | None:
    """Return the first http(s) address, percent-encoded, or None without one."""
    encoded = (quote(_text(address).strip(), safe="%/:?#[]@!$&'()*+,;=") for address in addresses)  # what is reserved or encoded already stays
    return next((url for url in encoded if url.lower().startswith(("http://", "https://"))), None)


def _page(metadata: schema.Metadata) -> str | None:
    """Return the address of the work's web page (module notes), None without one."""
    if doi := schema.normalize_doi(_text(metadata.doi or "")):
        return f"https://doi.org/{quote(doi, safe='/')}"
    opened = metadata.open_access.url if metadata.open_access else None
    record = f"https://openalex.org/{metadata.openalex_id}" if metadata.openalex_id else None
    return _web(filter(None, (opened, record)))


def _linked(word: str, links: list[schema.Link]) -> _Styled | None:
    """Return the word linked to the first web address of the links, the word alone without one, or None without links."""
    return _Styled(word, _web(link.url for link in links)) if links else None


def _marked(work: schema.Work, path: str, text: str, statuses: Mapping[checks.Status, str] | None = None) -> _Cell:
    """Return the text of the work's item at the path, marked when `unverified` or `missing`, then followed by its status word if words are given."""
    status = checks.item_status(work, path)
    return text if status is None or status == "verified" else _Styled(f"{text} [{statuses[status]}]" if statuses else text, marked=True)


def _statements(work: schema.Work) -> list[tuple[str, schema.Statement]]:
    """Return the statement items the works sheet counts (module notes): scope, claims, every `how` and `transfer`."""
    claims = ((f"claims.{name}", getattr(work.claims, name)) for name in type(work.claims).model_fields)
    found = [("matrix.scope", work.matrix.scope), *claims]
    for implementation in work.implementations:
        found += [(f"implementations[{implementation.legacy_id}]", item) for item in (implementation.how, implementation.transfer)]
    return [(path, item) for path, item in found if item is not None]


class _View:
    """The sheets of one project."""

    def __init__(self, project: store.Project, pdf_paths: Mapping[str, str]) -> None:
        self.project, self.pdf_paths = project, pdf_paths
        settings, index = project.settings, 0 if project.settings.language == "de" else 1

        def chosen(table: Mapping[str, tuple[str, str]]) -> dict[str, str]:
            return {key: pair[index] for key, pair in table.items()}

        self.names, self.about, self.words = chosen(_SHEET_NAMES), chosen(_ABOUT), chosen(_WORDS)
        self.headers = {key: text.format(name=settings.aspects_label or self.words["aspects"]) for key, text in chosen(_HEADERS).items()}
        self.ranks = {tier.key: rank for rank, tier in enumerate(settings.tiers)}
        self.works = [work for chapter in sorting.chapters(project) for work in chapter.works]  # the deck's order

    def sheets(self) -> list[_Sheet]:
        """Return the sheets in their order, without those that have no rows, and the legend last."""
        taken = {name.casefold() for name in self.names.values()}
        matrices = [self.matrix(matrix, taken) for matrix in self.project.settings.matrices]
        built = [sheet for sheet in (*matrices, self.methods(), self.relations(), self.implementations()) if sheet is not None and sheet.rows]
        built.insert(0, self.overview())
        return [*built, self.legend(built)]

    def used(self, columns: Iterable[str], rows: list[_Row]) -> dict[str, str]:
        """Return the headers of the columns that hold a value in a row, of all columns of a sheet without rows."""
        return {column: self.headers[column] for column in columns if not rows or any(row.cells.get(column) not in (None, "") for row in rows)}

    def identity(self, work: schema.Work) -> dict[str, _Cell]:
        """Return the cells the sheets show of a work: citation (linked to its PDF), year, tier code, method and key (linked to its web page)."""
        metadata, classification = work.metadata, work.classification
        path = self.pdf_paths.get(metadata.pdf.name) if metadata.pdf else None
        pdf = None if path is None else f"../{common.paths.PDFS.as_posix()}/{quote(path, safe='/')}"
        own = {"label": _Styled(metadata.citation_label, pdf), "year": metadata.year}
        return {**own, "tier": classification.tier, "method": classification.method, "key": _Styled(work.key, _page(metadata))}

    def claim(self, work: schema.Work, name: str) -> _Cell:
        statement = getattr(work.claims, name)
        return None if statement is None else _marked(work, f"claims.{name}", statement.text)

    def heading(self, name: str, number: int, column: str, level: int = 0, counted: str = "work") -> _Row:
        """Return the row of an outline group: its name and the number of works or implementations (`counted`) in it."""
        return _Row(f"group {name}", {column: f"{name} \N{MIDDLE DOT} {number} {self.words[counted if number == 1 else f'{counted}s']}"}, level)

    def overview(self) -> _Sheet:
        """Return the works sheet: a row per work, the project's `xlsx_columns` first."""
        settings = self.project.settings
        sections = {section.key: section for section in sorting.sections(self.project.taxonomy)}
        contributions, not_found = schema.CONTRIBUTION_LABELS[settings.language], checks.BIBLIOGRAPHY_LABELS[settings.language]
        rows = []
        for work in self.works:
            metadata, classification, links = work.metadata, work.classification, work.links
            title = metadata.title
            section = sections[classification.cluster] if classification.cluster else None
            cells: dict[str, _Cell] = {
                **self.identity(work),
                "theme": sections[section.root].name if section else None,
                "subtheme": section.name if section and section.key != section.root else None,
                "area": classification.area,
                "contribution": contributions[classification.contribution] if classification.contribution else None,
                "mechanism": slides.mechanism(work),
                "result": self.claim(work, "result"),
                "limit": self.claim(work, "limit"),
                "title": title if checks.bibliography_found(work) else _Styled(f"{title} [{not_found}]", marked=True),
                "code": _linked(self.headers["code"], links.code),
                "weights": _linked(self.headers["weights"], links.weights),
                "implementations": len(work.implementations),
                "pdf_version": "Preprint" if metadata.holds_preprint else None,
                "unchecked": sum(checks.item_status(work, path) in checks.OPEN for path, _ in _statements(work)),
            }
            rows.append(_Row(f"work {work.key}", cells))
        columns = (column for name in settings.presentation.xlsx_columns for column in _CHOSEN.get(name, (name,)))
        return _Sheet(self.names["works"], self.about["works"], self.used((*columns, *_WORK_COLUMNS), rows), rows, frozen=1, filtered=True)

    def matrix(self, matrix: schema.MatrixSpec, taken: set[str]) -> _Sheet | None:
        """Return the sheet of a matrix with the works that hold a code with a letter or digit in it, None without one."""
        tints = {entry.code: entry.colour.light for entry in matrix.codes if entry.colour is not None}
        rows = []
        for work in self.works:
            held = {column.key: code for column in matrix.columns if (code := work.matrix.cells.get(column.key))}
            if not any(character.isalnum() for code in held.values() for character in code):
                continue
            cells = self.identity(work)
            if work.matrix.scope is not None:
                cells["scope"] = _marked(work, "matrix.scope", work.matrix.scope.text)
            for key, code in held.items():
                unconfirmed = checks.item_status(work, f"matrix.cells.{key}") in checks.OPEN
                tint = next((tints[part] for part in code.split("+") if part in tints), None)
                cells[f"{_CODE}{key}"] = _Styled(code, marked=unconfirmed, tint=tint)
            rows.append(_Row(f"work {work.key}", cells))
        if not rows:
            return None
        before, after = self.used(_IDENTITY, rows), self.used(("scope", "key"), rows)
        own = {name: column.label for column in matrix.columns if any((name := f"{_CODE}{column.key}") in row.cells for row in rows)}
        title, omitted = _sheet_name(matrix.label, taken), len(self.works) - len(rows)
        return _Sheet(title, self.about["matrix"], before | own | after, rows, len(before), filtered=True, omitted=omitted, codes=matrix.codes)

    def methods(self) -> _Sheet | None:
        """Return the outline of the works by family (`project_sorting.work_families`) and method, None when no work has either."""
        words, labels = self.words, {item.code: item.label for item in self.project.taxonomy.method_families}
        families = {work.key: sorting.work_families(self.project.taxonomy, work) for work in self.works}
        tagged = any(families.values())
        if not tagged and not any(work.classification.method for work in self.works):
            return None
        grouped: dict[tuple[str, str], dict[str, list[schema.Work]]] = {}  # by the family's label and heading, then by method
        for work in sorted(self.works, key=self.rank):
            named = [(labels[code], f"{code} \N{MIDDLE DOT} {labels[code]}") for code in families[work.key]]
            for family in named or [(words["no_family"], words["no_family"])]:
                grouped.setdefault(family, {}).setdefault(work.classification.method or words["no_method"], []).append(work)
        rows, level = [], int(tagged)
        for total, (_, heading), methods in sorted((-sum(map(len, methods.values())), family, methods) for family, methods in grouped.items()):
            if tagged:
                rows.append(self.heading(heading, -total, "label"))
            for method, works in sorted(methods.items(), key=lambda item: (-len(item[1]), item[0])):
                rows.append(self.heading(method, len(works), "label", level))
                for work in works:
                    own = {"method_short": work.classification.method_short, "mechanism": slides.mechanism(work)}
                    rows.append(_Row(f"work {work.key}", {**self.identity(work), **own, "result": self.claim(work, "result")}, level + 1))
        return _Sheet(self.names["methods"], self.about["methods"], self.used(_METHOD_COLUMNS, rows), rows)

    def rank(self, work: schema.Work) -> tuple[int, int, str, str]:
        """Return the place of a work by tier order, then newest first, citation and key; without a tier or year last."""
        tier = work.classification.tier
        place = self.ranks[tier] if tier in self.ranks else len(self.ranks)
        return place, -(work.metadata.year or 0), work.metadata.citation_label, work.key

    def relations(self) -> _Sheet:
        """Return the outline of the works others build on; a work counts once per target, in its strongest role (`_ROLES`)."""
        works = self.project.works
        users: dict[str, list[tuple[int, int, str, str, schema.Relation]]] = {}
        for work in works.values():
            strongest: dict[str, schema.Relation] = {}
            for relation in sorted((item for item in work.relations if item.role in _ROLES), key=lambda item: _ROLES.index(item.role)):
                if relation.target in works and relation.target != work.key:
                    strongest.setdefault(relation.target, relation)
            for target, relation in strongest.items():
                place = (_ROLES.index(relation.role), -(work.metadata.year or 0), work.metadata.citation_label, work.key)
                users.setdefault(target, []).append((*place, relation))
        rows = []
        for target, found in sorted(users.items(), key=lambda item: (-len(item[1]), works[item[0]].metadata.citation_label, item[0])):
            named = (works[target].metadata.citation_label, works[target].classification.method_short)
            rows.append(self.heading(" \N{MIDDLE DOT} ".join(filter(None, named)), len(found), "role"))
            for *_, key, relation in sorted(found, key=lambda item: item[:4]):
                own = {"role": self.words[relation.role], "detail": _marked(works[key], f"relations[{relation.id}]", relation.detail)}
                rows.append(_Row(f"work {key}", self.identity(works[key]) | own | {"page": relation.citing.page}, 1))
        return _Sheet(self.names["relations"], self.about["relations"], self.used(_RELATION_COLUMNS, rows), rows)

    def implementations(self) -> _Sheet:
        """Return the outline of the implementations by guiding question and building block, both in the order of the taxonomy.

        A block's heading also names the method groups that hold it, by which the blocks of a question are ordered. An
        implementation stands under each block it is assigned to, inside a block in the order of the works. One without
        assignment stands under the last heading, «(no block)», of the guiding question whose name its text equals, else
        of «(other)», the last question.
        """
        taxonomy, words, statuses = self.project.taxonomy, self.words, checks.STATUS_LABELS[self.project.settings.language]
        questions, groups, aspects = taxonomy.guiding_questions, taxonomy.method_groups, {item.code: item.label for item in taxonomy.aspects}
        blocks = {block.id: place for place, block in enumerate(taxonomy.building_blocks)}
        placed: dict[int, dict[tuple[tuple[int, ...], int], list[_Row]]] = {}  # by question, then by the block's groups and the block
        for work in self.works:
            for item in work.implementations:
                path = f"implementations[{item.legacy_id}]"
                cells: dict[str, _Cell] = {
                    **self.identity(work),
                    "name": item.name,
                    "how": _marked(work, path, item.how.text, statuses),
                    "transfer": None if item.transfer is None else _marked(work, path, item.transfer.text, statuses),
                    "aspects": "; ".join(aspects[code] for code in item.aspects),
                    "transfer_aspects": "; ".join(aspects[code] for code in item.transfer_aspects),
                }
                row = _Row(f"work {work.key}, implementation {item.legacy_id}", cells, 2)
                for assigned in item.assignments or (None,):
                    asked = (entry.id == assigned.question if assigned else entry.name == item.question for entry in questions)
                    question = next((place for place, found in enumerate(asked) if found), len(questions))
                    held = tuple(place for place, group in enumerate(groups) if assigned and assigned.block in group.members)
                    place = (held or (len(groups),), blocks[assigned.block] if assigned else len(blocks))
                    placed.setdefault(question, {}).setdefault(place, []).append(row)
        rows, column, counted = [], "label", "implementation"
        for question, below in sorted(placed.items(), key=lambda item: item[0]):
            name = questions[question].name if question < len(questions) else words["other"]
            rows.append(self.heading(name, len({row.origin for found in below.values() for row in found}), column, 0, counted))
            for (held, block), found in sorted(below.items(), key=lambda item: item[0]):
                name = taxonomy.building_blocks[block].name if block < len(blocks) else words["no_block"]
                holding = "; ".join(groups[place].name for place in held if place < len(groups))
                rows.append(self.heading(" \N{MIDDLE DOT} ".join(filter(None, (name, holding))), len(found), column, 1, counted))
                rows += found
        return _Sheet(self.names["implementations"], self.about["implementations"], self.used(_IMPLEMENTATION_COLUMNS, rows), rows)

    def legend(self, built: list[_Sheet]) -> _Sheet:
        """Return the legend: the sheets, the tiers, the matrices' codes with meaning and tint, the links, order, marking and quotes' place."""
        rows = [
            _Row(f"sheet {sheet.title}", {"sheet": sheet.title, "about": sheet.about, "rows": len(sheet.rows), "omitted": sheet.omitted})
            for sheet in built
        ]
        for tier in self.project.settings.tiers:
            meaning = ": ".join(dict.fromkeys((tier.label, tier.description)))  # as the deck's legend
            rows.append(_Row(f"tier {tier.key}", {"symbol": tier.key, "about": f"{self.headers['tier']} \N{MIDDLE DOT} {meaning}"}))
        for sheet in built:
            for entry in sheet.codes:
                code = _Styled(entry.code, tint=entry.colour.light if entry.colour else None)
                rows.append(_Row(f"code {entry.code} of {sheet.title}", {"sheet": sheet.title, "symbol": code, "about": entry.meaning}))
        rows += [_Row(name, {"about": self.words[name]}) for name in ("links", "order", "marking", "evidence")]
        headers = self.used(_LEGEND_COLUMNS, rows)
        return _Sheet(self.names["legend"], "", headers, rows)


def _pale(colour: str) -> str:
    """Return the colour `#rrggbb` mixed with white (`_SHARE` of it) as `RRGGBB`, a fill black text reads on."""
    return "".join(f"{round(255 - (255 - int(colour[start : start + 2], 16)) * _SHARE):02X}" for start in (1, 3, 5))


def _write(cell: "Cell", value: _Cell, origin: str, sheet: str) -> None:
    """Write a value with its link, marking or fill, every text as a string; an empty text leaves the cell empty.

    Raises
    ------
    ValueError
        If the text is longer than an Excel cell holds; the message names the sheet, the cell and what its row shows.

    """
    styled = value if isinstance(value, _Styled) else None
    shown = value.text if isinstance(value, _Styled) else value
    if isinstance(shown, str):
        shown = _text(shown) or None
        if shown and (size := len(shown.encode("utf-16-le")) // 2) > _MAX_TEXT:
            msg = f"sheet {sheet!r}, cell {cell.coordinate} ({origin}): {size} UTF-16 code units exceed the {_MAX_TEXT} of an Excel cell"
            raise ValueError(msg)
    cell.value = shown
    if isinstance(shown, str):  # a text that starts with "=" or reads "#N/A" stays a string, no formula or error value
        cell.data_type = "s"
    if styled and styled.link:
        cell.hyperlink, cell.font = styled.link, _LINK
    elif styled and styled.tint:
        cell.fill = PatternFill("solid", fgColor=_pale(styled.tint))
        cell.font = Font(name=_FACE, size=11, italic=styled.marked, color="000000")
    elif styled and styled.marked:
        cell.font = _MARK


def _extent(text: str) -> float:
    """Return the digits the longest line of the text is wide in the sheet's font: `_WIDE` for a capital, `m` or `w`, one for any other character."""
    return max((sum(_WIDE if letter.isupper() or letter in "mw" else 1 for letter in line) for line in text.splitlines()), default=0)


def _width(header: str, button: int, needs: Iterable[float]) -> int:
    """Return the width of a column from its header, the room of the header's filter button and what its cells need (module notes)."""
    known = sorted([_BOLD * _extent(header) + button, *needs])
    usual = known[math.ceil(_USUAL * len(known)) - 1]
    longest = max(need for need in known if need <= _OUTLIER * usual)
    word = _BOLD * max(map(_extent, header.split()), default=0) + button
    return math.ceil(min(max(longest, word, _LEAST), _CAP)) + _MARGIN


def _fill(sheet: Worksheet, content: _Sheet) -> None:
    """Write the header and rows with widths, alignment, frozen panes and the autofilter or the collapsed outline with its row heights."""
    rows = content.rows
    groups = {number for number, (row, following) in enumerate(pairwise(rows), start=2) if following.level > row.level}
    lines = Counter[int]()  # of the highest cell by row
    for index, (column, header) in enumerate(content.headers.items(), start=1):
        texts: dict[int, tuple[str, float]] = {}  # by row what sets width and height: a cell's text and the room of its indent
        across = "center" if column.startswith(_CODE) else None
        head = cast("Cell", sheet.cell(1, index))  # a fresh sheet has no merged cells
        _write(head, header, "header", content.title)
        head.font, head.alignment = _HEADER, Alignment(horizontal=across, vertical="top", wrap_text=True)
        for number, row in enumerate(rows, start=2):
            cell, indent = cast("Cell", sheet.cell(number, index)), row.level if index == 1 else 0
            _write(cell, row.cells.get(column), row.origin, content.title)
            cell.alignment = Alignment(horizontal="left" if indent else across, vertical="top", indent=indent, wrap_text=number not in groups)
            if number in groups:
                cell.font = _HEADER
            elif cell.value is not None:
                texts[number] = (str(cell.value), _INDENT * indent)
        width = _width(header, _BUTTON if content.filtered else 0, (_extent(text) + room for text, room in texts.values()))
        sheet.column_dimensions[get_column_letter(index)].width = width
        for number, (text, room) in texts.items():
            wrapped = (textwrap.wrap(line, int(width - _MARGIN - room)) for line in text.splitlines())
            lines[number] = max(lines[number], sum(len(line) or 1 for line in wrapped))
    sheet.freeze_panes = f"{get_column_letter(content.frozen + 1)}2"
    if content.filtered:
        sheet.auto_filter.ref = f"A1:{get_column_letter(len(content.headers))}{len(rows) + 1}"
    if deepest := max((row.level for row in rows), default=0):
        sheet.sheet_properties.outlinePr = Outline(summaryBelow=False)
        sheet.sheet_format.outlineLevelRow = deepest  # Excel draws the outline margin by it
        for number, row in enumerate(rows, start=2):
            dimension = sheet.row_dimensions[number]
            dimension.outlineLevel, dimension.hidden, dimension.collapsed = row.level, row.level > 0, number in groups
            if row.level and lines[number] > 1:
                dimension.height = min(_LINE * lines[number], _MAX_HEIGHT)


def _serialize(workbook: Workbook) -> bytes:
    """Return the workbook as xlsx bytes with every zip member time fixed (`common.files.fix_zip_times`; the zip writer stamps the clock).

    The writer runs directly: `Workbook.save` would also stamp the document's modified time with the clock.
    """
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED, allowZip64=True) as archive:
        ExcelWriter(workbook, archive).save()
    return common.files.fix_zip_times(buffer.getvalue())


def build_xlsx(project: store.Project, pdf_paths: Mapping[str, str]) -> tuple[bytes, XlsxSummary]:
    """Build the workbook of a loaded project and return its xlsx bytes with the summary.

    Parameters
    ----------
    project : store.Project
        The loaded project.
    pdf_paths : Mapping[str, str]
        Each filed PDF's path below `pdfs/` by its name (`project_pdfs.pdf_files`); the PDF links
        `../pdfs/<path>`, the path percent-encoded with `/` kept, reach the PDFs from the project's `outputs/`.

    Returns
    -------
    tuple[bytes, XlsxSummary]
        The workbook's bytes; rows per sheet, the number of marked cells, the counts of the `unverified` and
        `missing` items behind the workbook's statements (`XlsxSummary`) and the works whose bibliography was not found.

    Raises
    ------
    ValueError
        If a text is longer than an Excel cell holds (the message names the sheet, the cell and what its row shows).
    common.locks.LockError
        If the process's temporary folder, where openpyxl stages each sheet, lies inside a project folder (checked
        first, before any sheet is built).

    """
    common.locks.temporary_folder()
    project = checks.shown_project(project)
    sheets = _View(project, pdf_paths).sheets()
    workbook = Workbook()
    if workbook.active is not None:
        workbook.remove(workbook.active)
    workbook.properties.created = workbook.properties.modified = _FIXED_TIME
    for sheet in sheets:
        _fill(workbook.create_sheet(sheet.title), sheet)
    shown = (row.cells.get(column) for sheet in sheets for row in sheet.rows for column in sheet.headers)
    marked = sum(isinstance(cell, _Styled) and cell.marked for cell in shown)
    works = project.works.values()
    statuses = Counter(checks.item_status(work, path) for work in works for path in dict.fromkeys(path for path, _ in _statements(work)))
    not_found = tuple(work.key for work in works if not checks.bibliography_found(work))
    rows = MappingProxyType({sheet.title: len(sheet.rows) for sheet in sheets})
    return _serialize(workbook), XlsxSummary(rows, marked, statuses["unverified"], statuses["missing"], not_found)
