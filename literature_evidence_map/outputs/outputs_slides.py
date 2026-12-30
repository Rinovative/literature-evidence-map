"""Slide deck of a literature project from one template: per tier one overview table of all its works, then their detail and figure slides.

Responsibilities:
  - Lay out the deck of the shown works (`build_slides`, `outputs_checks.shown_project`: no excluded work): cover, the
    short answers (none without one; `_Deck.answers`), contents (a row per chapter; only for a project with tiers), the
    works counted by topic and tier (none for a project with a single chapter and no cluster; a single chapter has one
    count column and no sum), the legend of the matrix strip's codes (none without a strip; `_Deck.legend`), then chapter
    by chapter (`project_sorting.chapters`: a tier each, then the works without a tier) its overview table over as many
    slides as it needs and right after it the slides of its works, and at the end the diagrams of the connections
    (none before a connection has its words; `outputs_diagrams.layout`)
  - Show the short answers (`outputs_checks.shown_answers`): the project's own with its sources as a lead under the title,
    then a table with a row per answered question, its answer and its sources, each a citation and a page, the same one
    once; an answer that is not `verified` is marked as a field is
  - Draw the diagrams as `outputs_diagrams` lays them out, boxes, arrows and texts, with a line under each on what an arrow
    means (`_Deck.draw`)
  - Fill the overview tables with a row per work in the columns of `presentation.slide_columns` (citation, method and
    short name, the first sentence of its description as mechanism (`mechanism`), tier only for a project with tiers,
    area, contribution, year or cluster) in the sorting's one order, which the workbook shares; above the works of each
    section a row with its title (`project_sorting.Section.title`, «Ohne Cluster» / «No cluster» for the works without
    one), repeated where the section goes on on the next slide and never the last row of a slide (`_pages`)
  - Give each work with slide texts (a statement with a non-blank text in its `slide` record) its detail slide in table
    order, followed by its figure slides
  - Draw the deck light or dark (`_Palette`): in the built-in design on python-pptx's default template, with a line above
    the footer on the master, the dark one with a dark master background; or on a slide template, emptied of its slides,
    of everything that shows or names them and of its custom properties and data, every slide on its first blank layout and on its
    master's background
  - Give every slide but a figure slide its footer (number, project title, date): on a template in the blank layout's
    own placeholders, so the master's line and logo show; without one as text boxes
  - Link the deck (`texts.Link`): the footer title to slide 1; in the contents a chapter's label and slide number to its first
    table slide; a number of the topics by tier to the slide where the topic starts in that chapter; the header line of a
    table slide or a diagram up to the contents, in a project without tiers to the topics (none on the answers, none
    on the topics themselves and none without topics; `_Deck.up`), of a detail or figure slide to the table slide listing
    the work; every name in a diagram to the work's detail slide, else to that table slide, and the page of a connection to
    the PDF; the last row of the contents, without contents the line under the topics, to the first diagram, and in a detail
    slide's header the number of works that build on it and the works it builds on to theirs (`_Deck.standing`); in an overview row the
    citation to the work's PDF and the first other cell with a text (the method by default) to its detail slide, when it
    has one, the citation itself where no other cell holds a text (`_entry`); the citation in a detail or figure header
    and a source of an answer to the PDF. A picture has no link. A PDF is linked as `../pdfs/<path below pdfs/>` (the deck lies in the project's
    `outputs/`), never without a filed file. A line under the contents says what the overview cells open (`_Deck.guide`);
    without contents it stands under the topics, without both under the first overview table
  - Set the link colours of the deck's themes to the palette's ink (`_ink_links`), in which a viewer shows a linked run
  - Give the deck its own core properties: the project title, fixed times and revision 1, and no other one
  - Fill a detail slide from the work's `slide` record: header with section, citation, «PDF: Preprint» when the filed PDF
    is the preprint (`Metadata.holds_preprint`) and tier, title, the four fields in two columns, the strip of the
    project's first matrix with columns (none without one), which the work's figure slides show too, and the footer
  - Show a field whose item is `unverified` or `missing` (`outputs_checks.item_status`; an item that needs no quote is
    shown unmarked) in italic grey followed by its status word (`outputs_checks.STATUS_LABELS`), and such a matrix cell
    with a code in italic grey alone (the word would push the code out of its narrow cell); a missing field shows the
    `missing` word in italic grey, a cell without a code (not rated) its label alone in plain grey
  - Mark the overview citation and the detail title of a work whose bibliography was not found
    (`outputs_checks.bibliography_found`) the same way, followed by the label of `outputs_checks.BIBLIOGRAPHY_LABELS`
  - Resolve each figure group, a figure with its stated region, on the work's filed PDF and its page texts
    (`evidence_figures.resolve_figures`, `sources_identify.load_texts`) before the layout, so every slide number is
    known: a pair stands side by side or stacked, whichever shows the two larger together (`_beside`), each under its own
    caption and as large as its cell and `evidence_figures.MAX_UPSCALE` allow, with corners rounded by `_CORNER`; side by
    side both start right under their captions, any other picture stands in the middle of its cell; a refused
    figure is left out and named in the summary, each figure of a work without a filed PDF (none of its file in
    `pdf_paths`) as `no_pdf`
  - Caption a figure with its page and the first sentence of its caption on the page (`_first_sentence`), the quoted
    beginning where the page gave no caption block
  - Shrink a text that does not fit its box down to a floor size, then cut it with an ellipsis and name it in the summary
  - Return the deck's bytes with the slide count, the number of works with a detail slide (`has_texts`, the one test of
    slide texts), the refused figures and the cut texts

Design principles:
  - The same project, PDFs, page texts, date, theme and template give the same bytes: fixed document times and zip
    member times, shapes added in one order
  - The file holds nothing PowerPoint itself does not write there, since it repairs such a deck and drops content: a table
    cell's insets stand on the cell and never on its text body, the slide size carries no name of another format, no core
    property is empty and no slide links to itself
  - The sizes are constant: a slide title, a header line, a table's heads and cells and a field each have one, and a
    smaller one is the exception of a text its box cannot hold
  - The labels and the date format of a project language live in one mapping (`_LABELS`)
  - A text's fit is estimated from its character count (`texts.CHAR_WIDTH` of the em of Arial, whose metrics LibreOffice's
    Liberation Sans shares), so the fit needs no font file; only the strip, whose block ends at an exact edge, and the
    diagrams are measured by Arial's advance widths (`texts.advance`)
  - A crop is resolved against its cell in the area above a footer (`_CHECKED`, for a figure alone `DISPLAY_BOX`), so a
    figure slide, which has none, refuses no crop a slide with one would show; it is drawn into its taller cell at most
    `evidence_figures.MAX_UPSCALE` times its pixels, so the limit holds for the shown size
  - Links are shape clicks like those of the owner's earlier decks; only a table cell, a source of an answer, a text of a
    diagram and a part of a header line link by their text run, and a piece of a text that a cut has
    shortened by none (`_style`). A slide jump is set once every slide exists (`_Deck.resolve_jumps`)

This module does NOT:
  - Choose works or figures, verify statements, load the project, take its lock or write a file (`outputs_build` does)

Notes:
  Geometry in cm on the 16:9 slide of 33.867 x 19.05 cm: header line at 1.1, title at 1.85 with room for two lines,
  tables from 4.1 to 17.3 at most, fields from 4.4 with their texts to 9.55 in the upper and to 17.6 in the lower pair,
  the built-in line at 17.7 and the footer at 17.93 (neither on a figure slide); a figure slide hides the master's
  graphics and has its cells from 4.05 down to the slide's bottom edge over the content width, each with its caption of
  up to two 11 pt lines on top.
  The strip's two rows of 0.44 start at 0.15; its columns, 0.6 apart, are each as wide as the wider of its two texts on
  this slide and the last one ends at the content's right edge. The texts have one size in the whole deck, the largest
  from 10 pt down to 7 at which the block of every work with a detail slide fits the content; a block still wider at 7 pt
  shrinks its own columns in proportion and cuts a label before its code.
  The lead of the answers stands under a one-line title from 2.87 to 4.06, over the table's room when no question is
  answered, 14 pt down to 11; the columns of the answers are 8.0, 15.58 and 7.0 cm, a row up to 6.0 cm.
  A diagram stands between a one-line title and its line of 11 pt at 17.05 (`outputs_diagrams`, module notes).
  Text sizes: titles 24 pt, header lines and fields 14 pt, table heads 14 pt, cells 12.5 pt, topics by tier 12 pt. An
  overview row is as tall as its tallest cell needs, from 1.25 up to 2.5 cm, a section's row from 0.8 cm, a row of the
  legend from 1.0 cm, one of the topics by tier from 0.65 cm; a slide takes the rows that fit `_TABLE_HEIGHT` with the header row, the topics by tier
  spread evenly over the slides they need (`_spread`).
  Overview columns: citation 6.0, method 6.5, tier 3.0, area 4.5, contribution 4.0, year 2.0, cluster 5.0 cm; the
  mechanism column takes the rest of the 30.58 cm (at least 4.0), else every width is scaled to fill them. A missing
  tier shows the `missing` word, another missing value an empty cell (a work needs no method of its own). Works without
  a tier form the last chapter «Ohne Stufe» / «No tier», all works of a project without tiers the one chapter «Arbeiten»
  / «Works». In the topics by tier («Themen» / «Topics» without tiers) a cluster counts the works of its sub-themes too.
  A crop's display box in pixels is its cell in the 30.58 x 12.5 cm area above a footer at `_DISPLAY_DPI` (a 1920 x 1080
  projection).
  A slide template must have this slide size within `_SIZE_TOLERANCE` per side and a layout whose placeholders are only
  date, footer and slide number (python-pptx clones none of them onto a slide); the deck keeps `_FONT` on a template
  too, whose fit estimate assumes it.

"""

import dataclasses
import datetime as dt
import functools
import io
import itertools
import math
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, cast
from urllib.parse import quote

from pptx import Presentation, presentation
from pptx.action import ActionSetting
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.constants import CONTENT_TYPE, RELATIONSHIP_TYPE
from pptx.opc.oxml import serialize_part_xml
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.slide import Slide, SlideLayout
from pptx.util import Cm, Emu, Pt

from literature_evidence_map import common, evidence, sources
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_sorting as sorting
from literature_evidence_map.project import project_store as store

from . import outputs_checks as checks
from . import outputs_diagrams as diagrams
from . import outputs_foundations as foundations
from . import outputs_slide_texts as texts

if TYPE_CHECKING:
    from pptx.oxml.shapes.picture import CT_Picture
    from pptx.shapes.placeholder import LayoutPlaceholder, SlidePlaceholder
    from pptx.text.text import _Paragraph, _Run

_FIXED_TIME = dt.datetime(2000, 1, 1)  # noqa: DTZ001 - a fixed document time, not a clock reading
_SLIDE = (Emu(12_192_000), Emu(6_858_000))  # 16:9, 33.867 x 19.05 cm
_SIZE_TOLERANCE = Cm(0.1)  # how far a template's slide may differ from `_SLIDE` per side; the geometry is fixed
_FOOTERS = frozenset({PP_PLACEHOLDER.DATE, PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.SLIDE_NUMBER})  # what a blank layout may hold
# The relationship types (last URI segment) of the template parts a deck drops: its slides, the parts that show or name them
# and its custom document properties and data (`customXml`: what a document management system filed with it)
_TEMPLATE_PARTS = frozenset({"slide", "thumbnail", "extended-properties", "changesInfo", "revisionInfo", "custom-properties", "customXml"})
# What names a template's slides inside its presentation part: the slide list, custom shows and the sections PowerPoint groups them in
_TEMPLATE_LISTS = "p:sldIdLst | p:custShowLst | p:custDataLst | p:extLst/p:ext[@uri='{521415D9-36F7-43E2-AB2F-B90AF26B5E84}']"
_THEMES = frozenset({CONTENT_TYPE.OFC_THEME, CONTENT_TYPE.OFC_THEME_OVERRIDE})
_LEFT, _WIDTH = 2.24, 30.58  # cm, the content column
_FONT = "Arial"
_CORNER = 0.25  # cm, the corner radius of a picture
_SENTENCE_END = re.compile(r"[.!?](?=\s|$)")
_CAPTION_LABEL = re.compile(r"(?:Fig(?:ure)?|Abb(?:ildung)?)\.?\s*\d+(?:\.\d+)*[a-z]?\s*[.:|\N{EN DASH}\N{EM DASH}-]?", re.IGNORECASE)
# The end of a caption's sentence: a new one starts with neither a lower-case letter nor a digit, unless it names a panel («a, », «b) »)
_CAPTION_END = re.compile(r"[.!?](?=\s+(?:[^a-zäöüß\d]|[a-z][,)])|\s*$)")
# A word whose dot ends no sentence: single letters («e.g», «z. B») and what stands before a name or a number
_ABBREVIATION = re.compile(r"(?:[^\W\d_]\.)*[^\W\d_]|abb|al|approx|bzw|ca|cf|dr|eqs?|figs?|gl|incl|kap|nr|refs?|resp|sec|tab|vgl|vs", re.IGNORECASE)
_PREPRINT = "PDF: Preprint"  # in both languages, in the header line of a work whose filed PDF is its preprint
_DISPLAY_DPI = 144
_HEADER_LINE = (1.1, 0.65)  # top and height of the header line, below the matrix strip
_TITLE = (1.85, 2.1)  # top and height of the title, two lines of its size
_TITLE_LINE = 1.02  # the height of a title that is always one line, with the lead or the drawing below it
_LEAD = (2.87, 1.19)  # top and height of a lead between a one-line title and the table, two lines of its size
_FIGURE_TOP = 4.05
_FIGURES = (_LEFT, _FIGURE_TOP, _WIDTH, _SLIDE[1].cm - _FIGURE_TOP)  # the figures with their captions, down to the slide's bottom edge
_CHECKED = (*_FIGURES[:3], 12.5)  # the area a crop's pixels are checked against: as tall as a figure area above a footer
_CAPTION = 1.05  # cm at the top of a figure's cell for its caption
_GAP = 0.5  # cm between the two figures of a pair
_TABLE_TOP, _TABLE_HEIGHT = 4.1, 13.2
_HEADER_ROW, _SECTION_ROW, _ROW, _LEGEND_ROW, _TOPIC_ROW, _ROW_MAX = (
    0.9,
    0.8,
    1.25,
    1.0,
    0.65,
    2.5,
)  # cm: the header row, the least of the other rows, the most
_ANSWER_MAX = 6.0  # cm: the most of an answer's row, eleven lines of its cells
_NEAR = 3  # rows a break of the topics by tier may lie farther from the even one to stand before a cluster's row
_NOTE = 0.7  # cm under a table for the line on the links
_HEAD, _ENTRY, _TOPIC = 14, 12.5, 12  # points of a table's heads and cells, and of the cells of the topics by tier
_LINE_TOP, _FOOTER_TOP, _FOOTER_SIZE = 17.7, 17.93, 12
_FIELD_ID = "{4EAC321B-7500-4259-A00F-915439A35E15}"  # the slide number field's id, as the owner's template has it
# The width in cm of each overview column; the mechanism column takes the rest of `_WIDTH`, this being its least (module notes)
_COLUMN_WIDTHS: Mapping[str, float] = MappingProxyType(
    {"citation": 6.0, "method": 6.5, "tier": 3.0, "area": 4.5, "contribution": 4.0, "year": 2.0, "cluster": 5.0, "mechanism": 4.0}
)
_CONTENTS_COLUMNS = (("code", 2.5), ("chapter", 6.5), ("meaning", 16.28), ("works", 2.9), ("slide", 2.4))
_LEGEND_COLUMNS = (("code", 3.0), ("meaning", 8.0), ("explanation", 19.58))
_ANSWER_COLUMNS = (("question", 8.0), ("answer", 15.58), ("evidence", 7.0))
_BOX_MARGINS = (0.2, 0.12)  # cm at the sides and at the top and bottom of a box's text in a diagram
_BASES = 3  # works a detail slide's header line names of those it builds on
_DIAGRAM_NOTE = (17.05, 0.5)  # cm: the top and the height of the line under a diagram
_COUNT_WIDTH, _TOPIC_WIDTH = 2.0, 10.0  # cm: a count column of the topics by tier at least, their first column at least
_FIELDS = (  # a detail slide's fields: left, top, width and the height of the text, the lower pair's down to the built-in line
    ("problem", 2.24, 4.4, 14.07, 4.15),
    ("core", 2.24, 9.7, 14.07, 6.9),
    ("results", 17.58, 4.4, 15.24, 4.15),
    ("scope", 17.58, 9.7, 15.24, 6.9),
)
_STRIP_TOP, _STRIP_ROW, _STRIP_GAP = 0.15, 0.44, 0.6  # cm: the matrix strip's top, the height of its two rows and the gap between its columns
_STRIP_SIZE, _STRIP_FLOOR = 10, 7  # points of the strip's texts, and the least they shrink to
_LABELS: Mapping[str, Mapping[str, str]] = MappingProxyType(
    {
        "de": MappingProxyType(
            {
                "problem": "Problem und Eingaben",
                "core": "Methodischer Kern",
                "results": "Zentrale Ergebnisse",
                "scope": "Geltungsbereich",
                "overview": "Literaturübersicht",
                "origin": "Auswahl, gelesen von einem KI-Agenten · Zitate im PDF geprüft, ihre Deutung nicht",
                "contents": "Inhalt",
                "chapter": "Kapitel",
                "topics": "Themen und Stufen",
                "topics_untiered": "Themen",
                "topic": "Thema",
                "sum": "Summe",
                "legend": "Legende",
                "legend_place": "{matrix} \N{EN DASH} oben rechts auf den Folien einer Arbeit",
                "answers": "Kurz beantwortet",
                "question": "Leitfrage",
                "answer": "Antwort",
                "evidence": "Beleg (öffnet das PDF)",
                "foundations": "Verbindungen",
                "from_slide": "«{title}» beginnt auf Folie {number}.",
                "foundations_meaning": "Worauf eine Arbeit aufbaut, wer sie erweitert oder nutzt und wer sich damit vergleicht",
                "followers": "{count} bauen darauf auf",
                "one_follower": "1 baut darauf auf",
                "extends": "erweitert",
                "extend": "{count} erweitern sie",
                "one_extend": "1 erweitert sie",
                "adopts": "übernimmt",
                "uses": "nutzt",
                "use": "{count} nutzen etwas daraus",
                "one_use": "1 nutzt etwas daraus",
                "compare": "{count} vergleichen sich damit",
                "one_compare": "1 vergleicht sich damit",
                "group_extends": "Erweitern sie",
                "group_adopts": "Übernehmen etwas",
                "group_uses": "Nutzen etwas daraus",
                "compares": "vergleicht",
                "group_compares": "Vergleichen sich damit",
                "resource_uses": "nutzt",
                "resource_describes": "beschreibt",
                "resource_implements": "setzt sie um",
                "resource_method_reference": "Methodenbezug",
                "software": "Software",
                "dataset": "Datensatz",
                "benchmark": "Benchmark",
                "industrial": "Produkt",
                "own_code": "Code",
                "own_weights": "Gewichte",
                "own_data": "Daten",
                "more": "und {count} weitere",
                "based": "baut auf {names} auf",
                "based_more": "und {count} weiteren",
                "arrow": "Ein Pfeil zeigt auf das, worauf aufgebaut oder womit verglichen wird. "
                "Die Seitenzahl gehört zum PDF der Arbeit, bei der der Pfeil beginnt.",
                "code": "Kürzel",
                "meaning": "Bedeutung",
                "explanation": "Erklärung",
                "cluster": "Cluster",
                "works": "Arbeiten",
                "slide": "Folie",
                "citation": "Zitation",
                "method": "Methode",
                "mechanism": "Beschreibung",
                "tier": "Stufe",
                "area": "Bereich",
                "contribution": "Beitragsart",
                "year": "Jahr",
                "figure": "Abbildung",
                "page": "S.",
                "opens_both": "In den Tabellen öffnet «{citation}» das PDF und «{entry}» die Detailfolie.",
                "opens_pdf": "In den Tabellen öffnet «{citation}» das PDF.",
                "opens_detail": "In den Tabellen öffnet «{entry}» die Detailfolie.",
                "without": "Ohne {element}",
                "date": "{day}. {month} {year}",
                "months": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
            },
        ),
        "en": MappingProxyType(
            {
                "problem": "Problem and inputs",
                "core": "How it works",
                "results": "Key results",
                "scope": "Scope",
                "overview": "Literature overview",
                "origin": "A selection, read by an AI agent · quotes checked in the PDF, their interpretation not",
                "contents": "Contents",
                "chapter": "Chapter",
                "topics": "Topics and tiers",
                "topics_untiered": "Topics",
                "topic": "Topic",
                "sum": "Total",
                "legend": "Legend",
                "legend_place": "{matrix} \N{EN DASH} at the top right of a work's slides",
                "answers": "In short",
                "question": "Guiding question",
                "answer": "Answer",
                "evidence": "Source (opens the PDF)",
                "foundations": "Connections",
                "from_slide": "“{title}” starts on slide {number}.",
                "foundations_meaning": "What a work builds on, which works extend or use it and which compare with it",
                "followers": "{count} build on it",
                "one_follower": "1 builds on it",
                "extends": "extends",
                "extend": "{count} extend it",
                "one_extend": "1 extends it",
                "adopts": "adopts",
                "uses": "uses",
                "use": "{count} use something of it",
                "one_use": "1 uses something of it",
                "compare": "{count} compare with it",
                "one_compare": "1 compares with it",
                "group_extends": "Extend it",
                "group_adopts": "Adopt something",
                "group_uses": "Use something of it",
                "compares": "compares",
                "group_compares": "Compare with it",
                "resource_uses": "uses",
                "resource_describes": "describes",
                "resource_implements": "implements it",
                "resource_method_reference": "method reference",
                "software": "Software",
                "dataset": "Dataset",
                "benchmark": "Benchmark",
                "industrial": "Product",
                "own_code": "Code",
                "own_weights": "Weights",
                "own_data": "Data",
                "more": "and {count} more",
                "based": "builds on {names}",
                "based_more": "and {count} more",
                "arrow": "An arrow points to what is built on or compared with. The page is that of the PDF of the work the arrow starts from.",
                "code": "Code",
                "meaning": "Meaning",
                "explanation": "Explanation",
                "cluster": "Cluster",
                "works": "Works",
                "slide": "Slide",
                "citation": "Citation",
                "method": "Method",
                "mechanism": "Description",
                "tier": "Tier",
                "area": "Area",
                "contribution": "Contribution",
                "year": "Year",
                "figure": "Figure",
                "page": "p.",
                "opens_both": "In the tables “{citation}” opens the PDF and “{entry}” the detail slide.",
                "opens_pdf": "In the tables “{citation}” opens the PDF.",
                "opens_detail": "In the tables “{entry}” opens the detail slide.",
                "without": "No {lower}",
                "date": "{day} {month} {year}",
                "months": "January February March April May June July August September October November December",
            },
        ),
    },
)

type _Box = tuple[float, float, float, float]  # left, top, width, height in cm
type _Column = tuple[str, str, float]  # the name a cut shows it by, the head and the width in cm


@dataclass(frozen=True, slots=True)
class _Palette:
    """The colours of a theme: the background, the text roles (`texts.Role`), the rules, the rows of a table and the boxes of a diagram.

    `looks` holds per kind of box its fill and its outline. `background` fills the built-in design's master (None: its
    white); a template keeps its master's own.
    """

    background: RGBColor | None
    ink: RGBColor
    accent: RGBColor
    second: RGBColor
    third: RGBColor
    grey: RGBColor
    header: RGBColor
    rule: RGBColor
    band: RGBColor
    row: RGBColor
    looks: Mapping[diagrams.Look, tuple[RGBColor, RGBColor]]


def _palette(background: str | None, colours: str, looks: Mapping[diagrams.Look, tuple[str, str]]) -> _Palette:
    """Return the palette of hex colours, those from the ink to the rows in the order of its fields."""
    ink, accent, second, third, grey, header, rule, band, row = map(RGBColor.from_string, colours.split())
    boxes: dict[diagrams.Look, tuple[RGBColor, RGBColor]] = {
        look: (RGBColor.from_string(fill), RGBColor.from_string(edge)) for look, (fill, edge) in looks.items()
    }
    ground = None if background is None else RGBColor.from_string(background)
    return _Palette(ground, ink, accent, second, third, grey, header, rule, band, row, boxes)


_LIGHT = _palette(
    None,
    "191919 8C195F 2A5B8C 2F6B45 808080 FFFFFF C9D2DA F2F2F2 FFFFFF",
    {
        "foundation": ("F6E8EF", "8C195F"),
        "work": ("EDF2F6", "2A5B8C"),
        "compared": ("F2F2F2", "7F8A93"),
        "list": ("F2F2F2", "C9D2DA"),
        "resource": ("E9F3EC", "2F6B45"),
    },
)
# The dark grey is the background of the owner's dark template's master, the accent its link colour
_DARK = _palette(
    "303030",
    "F2F2F2 D72864 7FB2E5 86C79A A6A6A6 FFFFFF 595959 3D3D3D 303030",
    {
        "foundation": ("4A2C38", "D72864"),
        "work": ("333F4A", "7FB2E5"),
        "compared": ("3D3D3D", "A0A0A0"),
        "list": ("3D3D3D", "595959"),
        "resource": ("30423A", "86C79A"),
    },
)


@dataclass(frozen=True, slots=True)
class RefusedFigure:
    """A figure left out of the deck: its work, page, caption quote and the refusal reason."""

    work: str
    page: int
    caption: str
    reason: str


@dataclass(frozen=True, slots=True)
class SlidesSummary:
    """Result of a build: slide count, number of works with a detail slide, refused figures and cut texts, one cut on several slides named once."""

    slides: int
    detailed: int
    refused: tuple[RefusedFigure, ...]
    cut: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class _Row:
    """A table row: the name a cut shows it by (a work's key), its cells and its least and most height.

    A `section` row has one cell over the whole width. `entry` is the index of the cell that jumps to the work's detail slide, None without one.
    """

    name: str
    cells: Sequence[texts.Text]
    least: float = _ROW
    most: float = _ROW_MAX
    section: bool = False
    entry: int | None = None

    def height(self, columns: Sequence[_Column]) -> float:
        """Return the row's height: its tallest cell's text at its start size with the cell margins, from `least` up to `most`."""
        widths = [_WIDTH] if self.section else [width for *_, width in columns]
        needed = (
            max(texts.wrapped_height(text.text + text.suffix, width - 0.3, text.size) for width, text in zip(widths, self.cells, strict=True)) + 0.1
        )
        return min(max(needed, self.least), self.most)


@dataclass(frozen=True, slots=True)
class _Table:
    """A table over as many slides as its rows need (`_pages`; none without rows), with the title, the header line and the last slide's note.

    `lead` is a text between the title and the table of the first slide; a page without rows holds the lead alone.
    """

    title: str
    crumb: texts.Text
    columns: Sequence[_Column]
    pages: Sequence[Sequence[_Row]]
    note: texts.Text | None = None
    lead: texts.Text | None = None


@dataclass(frozen=True, slots=True)
class _Shown:
    """A figure crop to place, in its cell with its caption; `beside` one of a pair side by side, which starts right under its caption."""

    crop: evidence.figures.FigureCrop
    cell: _Box
    beside: bool = False


def _style(paragraph: "_Paragraph", shown: str, text: texts.Text, palette: _Palette) -> list[tuple["_Run", texts.Link]]:
    """Add the shown text to the paragraph in the text's size and look and the palette's colour; return its runs, each with the link of its piece.

    The text is one run, or one per piece of its `runs` with what follows them; the pieces a cut has shortened or dropped
    become part of the last run, which has no link of its own.
    """
    whole = [(end, link) for end, link in text.runs if shown.startswith(text.text[:end])]
    runs: list[tuple[_Run, texts.Link]] = []
    start = 0
    for end, link in [*whole, (len(shown), None)]:
        if start < end or not shown:
            run = paragraph.add_run()
            run.text = shown[start:end]
            run.font.name, run.font.size, run.font.bold, run.font.italic = _FONT, Pt(text.size), text.bold, text.marked
            run.font.color.rgb = getattr(palette, "grey" if text.marked else text.color)
            runs.append((run, link))
        start = end
    return runs


def _crumb(pieces: Sequence[tuple[str, texts.Link]], up: int | None = None) -> texts.Text:
    """Return a header line of its pieces, each its own run with its link, jumping to slide `up` when given."""
    return texts.pieces(pieces, texts.Text("", 14, 12, bold=True, link=up))


def _numbered(title: str, index: int, count: int) -> str:
    """Return the title of one of `count` slides, with its number when there are several."""
    return title if count == 1 else f"{title} ({index}/{count})"


def _title(text: str) -> texts.Text:
    """Return a slide title; two lines of its size fit the title's box, three at its floor."""
    return texts.Text(text, 24, 16, bold=True, color="accent")


def _first_sentence(caption: str) -> str:
    """Return a figure caption up to the end of its first sentence after the label («Fig. 3.»), all of it without one."""
    label = _CAPTION_LABEL.match(caption)
    for end in _CAPTION_END.finditer(caption, label.end() if label else 0):
        word = caption[: end.start()].rsplit(" ", 1)[-1].lstrip("([\"'")
        if end[0] != "." or not _ABBREVIATION.fullmatch(word):
            return caption[: end.end()]
    return caption


def _pages(columns: Sequence[_Column], rows: Sequence[_Row], room: float = _TABLE_HEIGHT) -> list[list[_Row]]:
    """Split table rows into slides, each the rows that fit the room in cm at their heights, none without rows.

    A section's row stays with the row after it, and a slide on which a section goes on starts with it again.
    """
    pages: list[list[_Row]] = []
    section: _Row | None = None
    used = 0.0
    for row, after in itertools.zip_longest(rows, rows[1:]):
        height = row.height(columns)
        needed = height + (after.height(columns) if row.section and after is not None else 0)
        if not pages or used + needed > room + 1e-6:  # the tolerance absorbs the float sum of equal rows
            pages.append([] if section is None or row.section else [section])
            used = _HEADER_ROW + sum(repeated.height(columns) for repeated in pages[-1])
        pages[-1].append(row)
        used += height
        section = row if row.section else section
    return pages


def _room(note: texts.Text | None) -> float:
    """Return the room in cm of a table's slides, less `_NOTE` for a table with a note."""
    return _TABLE_HEIGHT - _NOTE if note else _TABLE_HEIGHT


def _spread(columns: Sequence[_Column], rows: Sequence[_Row], room: float = _TABLE_HEIGHT) -> list[Sequence[_Row]]:
    """Split the rows of the topics by tier evenly over the slides they need (`_pages`), best before a cluster's row, whose first cell is bold.

    Such a row is never the last of a slide while its sub-themes follow. The first break leaves the rest on as few slides
    as possible and lies nearest to the even one, a break before another row counting `_NEAR` rows farther.
    """
    if not rows:
        return []
    even = len(rows) / len(_pages(columns, rows, room))
    heads = [*(row.cells[0].bold for row in rows), True]  # the end is a break before a new cluster
    places = [place for place in range(1, len(heads)) if len(_pages(columns, rows[:place], room)) == 1 and (heads[place] or not heads[place - 1])]
    best = min(places, key=lambda place: (len(_pages(columns, rows[place:], room)), abs(place - even) + (0 if heads[place] else _NEAR)))
    return [rows[:best], *_spread(columns, rows[best:], room)]


def _entry(names: Sequence[str], cells: Sequence[texts.Text]) -> int | None:
    """Return the index of the overview cell that opens the detail slide: the first one with a text beside the citation, which opens the PDF."""
    return next((index for index, cell in enumerate(cells) if cell.text and names[index] != "citation"), None)


def _pixels(cell: _Box) -> tuple[int, int]:
    """Return the display box of a cell in pixels at `_DISPLAY_DPI`."""
    return round(cell[2] / 2.54 * _DISPLAY_DPI), round(cell[3] / 2.54 * _DISPLAY_DPI)


DISPLAY_BOX = _pixels(_CHECKED)  # the display box a figure alone on its slide is resolved against, also by the preview (`outputs_figures`)


def _pair_cells(area: _Box, *, beside: bool) -> tuple[_Box, _Box]:
    """Return the cells of a pair in an area, side by side or stacked."""
    left, top, width, height = area
    if beside:
        half = (width - _GAP) / 2
        return (left, top, half, height), (left + half + _GAP, top, half, height)
    half = (height - _GAP) / 2
    return (left, top, width, half), (left, top + half + _GAP, width, half)


def _beside(crops: Sequence[evidence.figures.FigureCrop]) -> bool:
    """Whether the found crops of a pair, fitted into the figures' cells below their captions, cover at least as much side by side as stacked."""
    areas = {}
    for beside in (True, False):
        areas[beside] = 0.0
        for crop, (_, _, width, height) in zip(crops, _pair_cells(_FIGURES, beside=beside), strict=True):
            assert crop.box is not None  # noqa: S101 - only found crops form a pair
            ratio = (crop.box[2] - crop.box[0]) / (crop.box[3] - crop.box[1])
            areas[beside] += min(width, (height - _CAPTION) * ratio) ** 2 / ratio
    return areas[True] >= areas[False]


def _serialize(deck: presentation.Presentation) -> bytes:
    """Return the deck's pptx bytes with every zip member time fixed (`common.files.fix_zip_times`; python-pptx stamps the clock)."""
    raw = io.BytesIO()
    deck.save(raw)
    return common.files.fix_zip_times(raw.getvalue())


def _empty(deck: presentation.Presentation) -> None:
    """Remove a template's slides, what shows or names them (`_TEMPLATE_PARTS`, `_TEMPLATE_LISTS`), its custom properties and data from the deck."""
    for listed in deck.element.xpath(_TEMPLATE_LISTS):  # first, as python-pptx keeps a relationship that two places still name
        listed.getparent().remove(listed)  # python-pptx adds an empty slide list with the first slide
    package = deck.part.package
    package_rels = package._rels  # noqa: SLF001 - python-pptx has no public reader of the package's own relationships
    for rels, drop in ((package_rels, package.drop_rel), (deck.part.rels, deck.part.drop_rel)):
        for rid in [rid for rid, rel in rels.items() if rel.reltype.rsplit("/", 1)[-1] in _TEMPLATE_PARTS]:
            drop(rid)


def _ink_links(deck: presentation.Presentation, ink: RGBColor) -> None:
    """Set the link colours of every theme of the deck to the ink: a viewer shows a linked run in them, whatever colour the run has."""
    for part in deck.part.package.iter_parts():
        if part.content_type in _THEMES:
            theme = parse_xml(part.blob)
            for colour in list(theme.iter(qn("a:hlink"), qn("a:folHlink"))):
                for child in list(colour):
                    colour.remove(child)
                colour.append(parse_xml(f'<a:srgbClr {nsdecls("a")} val="{ink}"/>'))
            part.blob = serialize_part_xml(theme)


def _rule_master(deck: presentation.Presentation, colour: RGBColor) -> None:
    """Draw the thin line above the footer over the content width on the deck's master."""
    master = deck.slide_master
    number = 1 + max(shape.shape_id for shape in master.shapes)
    names = f'<p:nvCxnSpPr><p:cNvPr id="{number}" name="Footer line"/><p:cNvCxnSpPr/><p:nvPr userDrawn="1"/></p:nvCxnSpPr>'
    place = f'<a:xfrm><a:off x="{Cm(_LEFT)}" y="{Cm(_LINE_TOP)}"/><a:ext cx="{Cm(_WIDTH)}" cy="0"/></a:xfrm>'
    look = f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="9525"><a:solidFill><a:srgbClr val="{colour}"/></a:solidFill></a:ln>'
    master.element.cSld.spTree.append(parse_xml(f"<p:cxnSp {nsdecls('p', 'a')}>{names}<p:spPr>{place}{look}</p:spPr></p:cxnSp>"))


def _base(template: Path | None, palette: _Palette) -> tuple[presentation.Presentation, SlideLayout]:
    """Return the empty deck and its blank layout: the template without its slides, or python-pptx's default in the built-in design.

    Raises
    ------
    ValueError
        If the template's slide differs from `_SLIDE` by more than `_SIZE_TOLERANCE` or it has no layout whose
        placeholders are only date, footer and slide number.

    """
    if template is None:
        deck = Presentation()
        deck.slide_width, deck.slide_height = _SLIDE
        _rule_master(deck, palette.rule)
        if palette.background is not None:
            fill = deck.slide_master.background.fill
            fill.solid()
            fill.fore_color.rgb = palette.background
    else:
        deck = Presentation(str(template))
        size = (Emu(deck.slide_width or 0), Emu(deck.slide_height or 0))
        if any(abs(have - want) > _SIZE_TOLERANCE for have, want in zip(size, _SLIDE, strict=True)):
            msg = f"slide template {template} has slides of {size[0].cm:.2f} x {size[1].cm:.2f} cm, not the deck's 33.87 x 19.05 cm"
            raise ValueError(msg)
        _empty(deck)
    deck.element.get_or_add_sldSz().attrib.pop("type", None)  # python-pptx's default names itself 4:3
    _ink_links(deck, palette.ink)
    layouts = [
        layout for layout in deck.slide_layouts if {shape.placeholder_format.type for shape in layout.shapes if shape.is_placeholder} <= _FOOTERS
    ]
    if not layouts:
        msg = f"slide template {template} has no blank layout: none whose placeholders are only date, footer and slide number"
        raise ValueError(msg)
    return deck, layouts[0]


class _Deck:
    """The deck of one project while it is laid out, with what the summary reports."""

    def __init__(  # noqa: PLR0913 - the arguments of `build_slides`
        self, project: store.Project, folder: Path, cache: Path, pdf_paths: Mapping[str, str], date: dt.date, *, dark: bool, template: Path | None
    ) -> None:
        self.project, self.folder, self.cache, self.pdf_paths = project, folder, cache, pdf_paths
        language = project.settings.language
        self.words, self.statuses = _LABELS[language], checks.STATUS_LABELS[language]
        months = self.words["months"].split()
        self.date = self.words["date"].format(day=date.day, month=months[date.month - 1], year=date.year)
        self.palette = _DARK if dark else _LIGHT
        self.deck, self.layout = _base(template, self.palette)
        self.template = template is not None
        self.names = foundations.names([*project.works.values()])
        self.foundations = {item.work.key: item for item in foundations.foundations(project.works)}
        self.jumps: list[tuple[ActionSetting | _Run, int]] = []  # slide jumps set once every slide exists
        properties = self.deck.core_properties
        known = properties._element  # noqa: SLF001 - python-pptx sets a property but removes none
        for element in list(known):  # none of a template's own metadata (author, editor, notes, category) travels into a deck built on it
            known.remove(element)
        properties.title, properties.revision = project.settings.title[:255], 1  # what python-pptx takes
        properties.created = properties.modified = _FIXED_TIME
        self.cut: list[str] = []
        self.refused: list[RefusedFigure] = []

    def pdf(self, work: schema.Work) -> str | None:
        """Return the link to the work's filed PDF from the deck in the project's `outputs/`, None without a filed file."""
        path = self.pdf_paths.get(work.metadata.pdf.name) if work.metadata.pdf is not None else None
        return None if path is None else f"../{common.paths.PDFS.as_posix()}/{quote(path)}"

    def slide(self, *, footer: bool = True) -> Slide:
        """Add a blank slide with the footer (number, project title linked to slide 1, date).

        The cover, which shows title and date itself, has none, a figure slide neither footer nor master graphics.
        """
        slide = self.deck.slides.add_slide(self.layout)
        number, title = len(self.deck.slides), self.project.settings.title
        if number == 1:
            return slide
        if not footer:
            slide.element.set("showMasterSp", "0")  # no line or logo of the master peeks out under a narrower picture
        elif not self.template:
            for left, width, text, link in ((0.75, 1.49, str(number), None), (2.24, 14.9, title, 1), (18.04, 9.38, self.date, None)):
                self.text(slide, (left, _FOOTER_TOP, width, 0.6), texts.Text(text, _FOOTER_SIZE, color="grey", link=link), "footer")
        else:  # the layout's own placeholders, in the template's look; python-pptx clones none of them
            for layout_shape in self.layout.shapes:  # `_base` chose a layout whose placeholders are footer ones
                if layout_shape.is_placeholder:
                    slide.shapes.clone_placeholder(cast("LayoutPlaceholder", layout_shape))
            for shape in cast("list[SlidePlaceholder]", list(slide.placeholders)):
                kind, paragraph = shape.placeholder_format.type, shape.text_frame.paragraphs[0]
                if kind == PP_PLACEHOLDER.SLIDE_NUMBER:
                    field = f'<a:fld {nsdecls("a")} id="{_FIELD_ID}" type="slidenum"><a:rPr sz="{_FOOTER_SIZE * 100}"><a:latin typeface="{_FONT}"/>'
                    paragraph._p.append(parse_xml(f"{field}</a:rPr><a:t>{number}</a:t></a:fld>"))  # noqa: SLF001 - python-pptx adds no field
                    continue
                # The placeholder's width less the usual insets; one without a size on the layout and the master takes a line of the content
                room = (Emu(shape.width or Cm(_WIDTH)).cm - 0.5, max(Emu(shape.height or 0).cm, _FOOTER_SIZE * texts.PT_CM * texts.LINE))
                sized, shown = self.fitted(texts.Text(title if kind == PP_PLACEHOLDER.FOOTER else self.date, _FOOTER_SIZE), *room, "footer")
                run = paragraph.add_run()
                run.text, run.font.name, run.font.size = shown, _FONT, Pt(sized.size)
                if kind == PP_PLACEHOLDER.FOOTER:
                    self.link(shape.click_action, 1)
        return slide

    def link(self, target: "ActionSetting | _Run", link: texts.Link) -> None:
        """Link a shape's click action or a text run: to a relative path at once, to a slide once all exist (`resolve_jumps`), never to its own."""
        if isinstance(link, str):
            target.hyperlink.address = link
        elif link is not None and link != len(self.deck.slides):
            self.jumps.append((target, link))

    def resolve_jumps(self) -> None:
        """Set every slide jump of the laid-out deck."""
        for target, number in self.jumps:
            slide = self.deck.slides[number - 1]
            if isinstance(target, ActionSetting):
                target.target_slide = slide
            else:
                click = target._r.get_or_add_rPr().add_hlinkClick(target.part.relate_to(slide.part, RELATIONSHIP_TYPE.SLIDE))  # noqa: SLF001 - python-pptx jumps from shapes only
                click.action = "ppaction://hlinksldjump"

    def write(self, paragraph: "_Paragraph", text: texts.Text, shown: str) -> None:
        """Add the shown text to the paragraph in the text's size and look, each piece linked by its run (`_style`)."""
        for run, link in _style(paragraph, shown, text, self.palette):
            self.link(run, link)

    def fitted(self, text: texts.Text, width: float, height: float, what: str) -> tuple[texts.Text, str]:
        """Return the text at the size that fits and what of it is shown (`_fit`), a cut named in the summary as `what`."""
        size, shown, cut = texts.fit(text, width, height)
        if cut:
            self.cut.append(what)
        return dataclasses.replace(text, size=size), shown

    def text(self, slide: Slide, box: _Box, text: texts.Text, what: str) -> None:
        """Add a text box linked by a click on it, the text fitted (`fitted`)."""
        self.textbox(slide, box, *self.fitted(text, box[2], box[3], what))

    def textbox(self, slide: Slide, box: _Box, text: texts.Text, shown: str, *, wrap: bool = True) -> None:
        """Add a text box linked by a click on it with the shown text in the text's size and look."""
        shape = slide.shapes.add_textbox(Cm(box[0]), Cm(box[1]), Cm(box[2]), Cm(box[3]))
        self.link(shape.click_action, text.link)
        frame = shape.text_frame
        frame.word_wrap = wrap
        frame.auto_size = MSO_AUTO_SIZE.NONE
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = Emu(0)
        self.write(frame.paragraphs[0], text, shown)

    def head(self, slide: Slide, crumb: texts.Text, title: texts.Text, what: str, height: float = _TITLE[1]) -> None:
        """Add the header line (`_crumb`) and the title of a slide, its box of the height."""
        self.text(slide, (_LEFT, _HEADER_LINE[0], _WIDTH, _HEADER_LINE[1]), crumb, f"{what}: header")
        self.text(slide, (_LEFT, _TITLE[0], _WIDTH, height), title, f"{what}: title")

    def bibliographic(self, work: schema.Work, text: texts.Text) -> texts.Text:
        """Return a citation or title of the work as given when its bibliography was found, else marked with the label (`outputs_checks`)."""
        if checks.bibliography_found(work):
            return text
        return dataclasses.replace(text, marked=True, suffix=f" [{checks.BIBLIOGRAPHY_LABELS[self.project.settings.language]}]")

    def table(self, slide: Slide, columns: Sequence[_Column], rows: Sequence[_Row]) -> float:
        """Add a table with a header row and the rows at their heights (`_Row.height`), each cell fitted and linked by its runs; return its end in cm.

        The cells' text bodies keep python-pptx's plain properties (module principles). The works are banded anew under each
        section's row. A cut names the row and column in the summary.
        """
        header = _Row("header", [texts.Text(head, _HEAD, bold=True, color="header") for _, head, _ in columns])
        heights = [_HEADER_ROW, *(row.height(columns) for row in rows)]
        frame = slide.shapes.add_table(len(heights), len(columns), Cm(_LEFT), Cm(_TABLE_TOP), Cm(_WIDTH), Cm(sum(heights)))
        table, palette, banded = frame.table, self.palette, False
        table.horz_banding = False
        for index, (*_, width) in enumerate(columns):
            table.columns[index].width = Cm(width)
        for number, (row, height) in enumerate(zip([header, *rows], heights, strict=True)):
            table.rows[number].height = Cm(height)
            if row.section and len(columns) > 1:
                table.cell(number, 0).merge(table.cell(number, len(columns) - 1))
            if number == 0 or row.section:
                fill, banded = palette.rule if row.section else palette.accent, False
            else:
                fill, banded = palette.band if banded else palette.row, not banded
            for index, (name, _, own_width) in enumerate(columns):
                cell = table.cell(number, index)
                cell.margin_left = cell.margin_right = Cm(0.15)
                cell.margin_top = cell.margin_bottom = Cm(0.05)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.solid()
                cell.fill.fore_color.rgb = fill
                if cell.is_spanned:
                    continue
                text, width = row.cells[index], _WIDTH if row.section else own_width
                fitted, shown = self.fitted(text, width - 0.3, height - 0.1, f"{row.name}: {'section' if row.section else name}")
                for run, link in _style(cell.text_frame.paragraphs[0], shown, fitted, palette):
                    self.link(run, link if text.link is None else text.link)
        return _TABLE_TOP + sum(heights)

    def tables(self, table: _Table, detail: Mapping[str, int]) -> None:
        """Add the slides of a table, numbered in their titles (`_numbered`); a work's `entry` cell jumps to its slide in `detail`.

        A lead stands on the first slide, between the title and the table or, without rows, over the table's room.
        """
        for index, page in enumerate(table.pages, start=1):
            slide = self.slide()
            title = _title(_numbered(table.title, index, len(table.pages)))
            if table.lead is None or index > 1:
                self.head(slide, table.crumb, title, table.title)
            else:
                self.head(slide, table.crumb, title, table.title, _TITLE_LINE)
                room = _LEAD[1] if page else _TABLE_TOP + _TABLE_HEIGHT - _LEAD[0]
                self.text(slide, (_LEFT, _LEAD[0], _WIDTH, room), table.lead, f"{table.title}: lead")
            if not page:
                continue
            rows = []
            for row in page:
                cells = [dataclasses.replace(cell, link=detail[row.name]) if place == row.entry else cell for place, cell in enumerate(row.cells)]
                rows.append(dataclasses.replace(row, cells=cells))
            end = self.table(slide, table.columns, rows)
            if table.note and index == len(table.pages):
                self.text(slide, (_LEFT, end + _NOTE - 0.5, _WIDTH, 0.5), table.note, f"{table.title}: note")

    def columns(self, widths: Sequence[tuple[str, float]]) -> list[_Column]:
        """Return the columns of these names and widths under the language's heads."""
        return [(name, self.words[name], width) for name, width in widths]

    def without(self, element: str) -> str:
        """Return the label of the works without the element: «Ohne Cluster» / «No cluster», «Ohne Stufe» / «No tier»."""
        word = self.words[element]
        return self.words["without"].format(element=word, lower=word.lower())

    def section(self, section: sorting.Section | None) -> str:
        """Return the title of a section, of the works without cluster for None."""
        return self.without("cluster") if section is None else section.title

    def tier(self, chapter: sorting.Chapter) -> tuple[str, str, str]:
        """Return a chapter's code, label and description (empty when it repeats the label): its tier's, else only a label (module notes)."""
        if chapter.tier is None:
            return "", self.without("tier") if self.project.settings.tiers else self.words["works"], ""
        tier = chapter.tier
        return tier.key, tier.label, "" if tier.description == tier.label else tier.description

    def up(self, chapters: Sequence[sorting.Chapter]) -> int | None:
        """Return the slide the header line of a table links up to, None without one.

        The first slide after the cover and the answers holds the contents of a project with tiers, else the topics when
        there are any (`_has_topics`). A project without tiers has one chapter at most, so its own chapter alone tells.
        """
        return 2 + len(self.answers.pages) if self.project.settings.tiers or _has_topics(chapters) else None

    @functools.cached_property
    def answers(self) -> _Table:
        """Return the short answers: the project's own as the lead and a row per answered question; no slide without any."""
        lead, rows = None, []
        for answer in checks.shown_answers(self.project):
            places = dict.fromkeys((work.key, locator.page) for work, _, locator in answer.sources)
            sources: list[tuple[str, texts.Link]] = []
            for key, page in places:
                work = self.project.works[key]
                sources.append((work.metadata.citation_label + (f", {self.words['page']} {page}" if page else ""), self.pdf(work)))
            if answer.question is None:
                lead = self.by_status(texts.pieces(texts.joined(sources), texts.Text(f"{answer.text} \N{EN DASH} ", 14, 11)), answer.status)
            else:
                name = answer.question.name
                cells = [
                    texts.Text(name, _ENTRY),
                    self.by_status(texts.Text(answer.text, _ENTRY), answer.status),
                    texts.pieces(texts.joined(sources), texts.Text("", _ENTRY)),
                ]
                rows.append(_Row(name, cells, most=_ANSWER_MAX))
        columns = self.columns(_ANSWER_COLUMNS)
        pages = _pages(columns, rows) if rows or lead is None else [[]]
        return _Table(self.words["answers"], _crumb([(self.words["overview"], None)]), columns, pages, lead=lead)

    def note(self, line: str, places: Mapping[str, int]) -> texts.Text | None:
        """Return the line under a table: the one on the links and, with diagrams, the slide they start on; None without both."""
        pieces: list[tuple[str, texts.Link]] = [(line, None)] if line else []
        if places:
            start = min(places.values())
            pointer = self.words["from_slide"].format(title=self.words["foundations"], number=start)
            pieces += [(" ", None), (pointer, start)] if line else [(pointer, start)]
        return texts.pieces(pieces, texts.Text("", 11, color="grey")) if pieces else None

    def chapter(self, chapter: sorting.Chapter, note: texts.Text | None = None) -> _Table:
        """Return the overview table of a chapter: a row per section with works, followed by a row per work of it, and the note under it."""
        code, label, _ = self.tier(chapter)
        columns = self.columns(_work_columns(self.project))
        names = [name for name, *_ in columns]
        rows = []
        for section, works in chapter.groups:
            title = self.section(section)
            rows.append(_Row(title, [texts.Text(title, _ENTRY, bold=True)], _SECTION_ROW, section=True))
            for work in works:
                cells = self.row(work, names)
                rows.append(_Row(work.key, cells, entry=_entry(names, cells) if has_texts(work) else None))
        title = texts.DOT.join(dict.fromkeys(part for part in (code, label) if part))
        return _Table(title, _crumb([(self.words["overview"], None)], self.up((chapter,))), columns, _pages(columns, rows, _room(note)), note)

    def guide(self, tables: Sequence[_Table]) -> str:
        """Return the line on what the citation and the entry cell (`_Row.entry`) open in the overview tables, empty when no cell opens anything."""
        rows = [(row, table.columns) for table in tables for page in table.pages for row in page]
        entry = next((columns[row.entry][1] for row, columns in rows if row.entry is not None), None)
        kinds = {(True, True): "opens_both", (True, False): "opens_pdf", (False, True): "opens_detail"}
        kind = kinds.get((any(cell.link is not None for row, _ in rows for cell in row.cells), entry is not None))
        return self.words[kind].format(citation=self.words["citation"], entry=entry) if kind else ""

    def opening(
        self, chapters: Sequence[sorting.Chapter], tables: Sequence[_Table], starts: Mapping[str, int], places: Mapping[str, int], *, strip: bool
    ) -> list[_Table]:
        """Return the tables before the first chapter: the answers, the contents, the works by topic and tier and, last, the `legend`.

        Only a project with tiers has contents; without them the topics carry the line on the links (`guide`) and do not
        link up to themselves. `tables` are the chapters' own, `starts` names each work's slide in them, for the links and
        the slide numbers.
        """
        tiered = bool(self.project.settings.tiers)
        guide = self.guide(tables)
        up = _crumb([(self.words["overview"], None)], self.up(chapters))
        opening = [self.answers]
        if tiered:
            contents = []
            for chapter in chapters:
                start = starts[chapter.works[0].key]
                code, label, meaning = self.tier(chapter)
                cells = [
                    texts.Text(code, _ENTRY),
                    texts.Text(label, _ENTRY, link=start),
                    texts.Text(meaning, _ENTRY),
                    texts.Text(str(len(chapter.works)), _ENTRY),
                ]
                contents.append(_Row(code or label, [*cells, texts.Text(str(start), _ENTRY, link=start)]))
            if places:
                name, start = self.words["foundations"], min(places.values())
                row = ("", name, self.words["foundations_meaning"], str(len(places)), str(start))
                contents.append(_Row(name, [texts.Text(cell, _ENTRY, link=start if place in (1, 4) else None) for place, cell in enumerate(row)]))
            columns = self.columns(_CONTENTS_COLUMNS)
            pages = _pages(columns, contents, _TABLE_HEIGHT - _NOTE)
            opening.append(_Table(self.words["contents"], _crumb([(self.project.settings.title, None)]), columns, pages, self.note(guide, {})))
        if _has_topics(chapters):
            codes = [code or label for code, label, _ in map(self.tier, chapters)]
            heads = [*codes, self.words["sum"]] if len(chapters) > 1 else [self.words["works"]]
            needed = (max(map(len, heads)) + 1) * _HEAD * texts.PT_CM * texts.CHAR_WIDTH + 0.3  # one line of the longest head
            width = min(max(needed, _COUNT_WIDTH), (_WIDTH - _TOPIC_WIDTH) / len(heads))
            columns = [("topic", self.words["topic"], _WIDTH - width * len(heads)), *((head, head, width) for head in heads)]
            title = self.words["topics" if tiered else "topics_untiered"]
            crumb, note = (up, None) if tiered else (_crumb([(self.words["overview"], None)]), self.note(guide, places))
            opening.append(_Table(title, crumb, columns, _spread(columns, self.topics(chapters, starts), _room(note)), note))
        return [*opening, self.legend(up, strip=strip)]

    def legend(self, crumb: texts.Text, *, strip: bool) -> _Table:
        """Return the legend of the strip's codes: a row per code under a row naming the matrix and its place; no slide without strip or codes.

        A code's meaning up to its first colon is its name, the rest with a capital first letter its explanation, whose
        column goes when no code has one.
        """
        matrix = _strip_matrix(self.project) if strip else None
        codes = []
        for entry in matrix.codes if matrix else []:
            name, _, rest = entry.meaning.partition(":")
            rest = rest.strip()
            codes.append((entry.code, name.strip(), rest[:1].upper() + rest[1:]))
        code = _LEGEND_COLUMNS[0]
        widths = _LEGEND_COLUMNS if any(explanation for *_, explanation in codes) else (code, ("meaning", _WIDTH - code[1]))
        rows = []
        if matrix and codes:
            place = self.words["legend_place"].format(matrix=matrix.label)
            rows.append(_Row(place, [texts.Text(place, _ENTRY, bold=True)], _SECTION_ROW, section=True))
            rows += [_Row(cells[0], [texts.Text(cell, _ENTRY) for cell in cells[: len(widths)]], _LEGEND_ROW) for cells in codes]
        columns = self.columns(widths)
        return _Table(self.words["legend"], crumb, columns, _pages(columns, rows))

    def topics(self, chapters: Sequence[sorting.Chapter], starts: Mapping[str, int]) -> list[_Row]:
        """Return a row per section with works, then one for the works without cluster: their number in each chapter and, of several, the sum.

        A cluster counts the works of its sub-themes too. Each number jumps to the slide where the section starts in the chapter.
        """
        rows = []
        for section in (*sorting.sections(self.project.taxonomy), None):
            counted = [_members(chapter, section) for chapter in chapters]
            if any(counted):
                name = self.without("cluster") if section is None else section.name
                cells = [texts.Text(name, _TOPIC, bold=section is None or section.key == section.root)]
                cells += [
                    texts.Text(str(len(works)), _TOPIC, link=starts[works[0].key]) if works else texts.Text("\N{EN DASH}", _TOPIC, color="grey")
                    for works in counted
                ]
                if len(chapters) > 1:
                    cells.append(texts.Text(str(sum(map(len, counted))), _TOPIC))
                rows.append(_Row(name, cells, _TOPIC_ROW))
        return rows

    def row(self, work: schema.Work, names: Sequence[str]) -> list[texts.Text]:
        """Return a work's overview cells in the named columns (`_cell`).

        A missing tier is marked, another missing value stays empty (a mechanism is the first sentence of the work's description), the
        citation is marked by its bibliography and links to the work's PDF.
        """
        cells = []
        for name in names:
            text = _cell(self.project, work, name)
            if name == "citation":
                cells.append(self.bibliographic(work, texts.Text(text or "", _ENTRY, link=self.pdf(work))))
            else:
                cells.append(
                    texts.Text(self.statuses["missing"], _ENTRY, marked=True) if not text and name == "tier" else texts.Text(text or "", _ENTRY)
                )
        return cells

    def by_status(self, text: texts.Text, status: checks.Status | None) -> texts.Text:
        """Return an item's text as given when it is `verified` or in no need of a quote, else marked with its status word."""
        if status is None or status == "verified":
            return text
        return dataclasses.replace(text, marked=True, suffix=f" [{self.statuses[status]}]")

    def statement(self, work: schema.Work, name: str) -> texts.Text:
        """Return a slide field by its status (`by_status`), the `missing` word when absent."""
        statement = getattr(work.slide, name)
        if statement is None:
            return texts.Text(self.statuses["missing"], 14, 11, marked=True)
        return self.by_status(texts.Text(statement.text, 14, 11), checks.item_status(work, f"slide.{name}"))

    def strip_cells(self, matrix: schema.MatrixSpec, work: schema.Work) -> list[tuple[str, str, bool, texts.Role]]:
        """Return the work's cell per matrix column: its label, a space with its code or nothing, whether it is marked and its colour.

        A code is marked when `unverified` or `missing`, by its look alone (a status word would push it out of its narrow
        cell). A column without a code is not rated: its label alone in plain grey, since a dash is the code of what does not apply.
        """
        cells: list[tuple[str, str, bool, texts.Role]] = []
        for column in matrix.columns:
            code = work.matrix.cells.get(column.key)
            label = work.matrix.labels.get(column.key, column.label)
            marked = bool(code) and checks.item_status(work, f"matrix.cells.{column.key}") not in (None, "verified")
            cells.append((label, f" {code}" if code else "", marked, "ink" if code else "grey"))
        return cells

    def strip_widths(self, matrix: schema.MatrixSpec, work: schema.Work, size: float) -> list[float]:
        """Return the widths in cm of the columns of the work's strip at the size, each as wide as the wider of its two texts."""
        cells = [label + value for label, value, *_ in self.strip_cells(matrix, work)]
        per_row = math.ceil(len(cells) / 2)
        return [max(texts.advance(text, size) for text in cells[place::per_row]) for place in range(per_row)]

    @functools.cached_property
    def strip_size(self) -> float:
        """Return the one size of the strip's texts: the largest at which the block of every work with a detail slide fits, else the floor."""
        matrix = _strip_matrix(self.project)
        assert matrix is not None  # noqa: S101 - read only for a deck with a strip
        works = [work for work in self.project.works.values() if has_texts(work)]
        sizes = [_STRIP_SIZE - step * texts.STEP for step in range(int((_STRIP_SIZE - _STRIP_FLOOR) / texts.STEP) + 1)]
        room = _WIDTH - _STRIP_GAP * (math.ceil(len(matrix.columns) / 2) - 1)
        return next((size for size in sizes if all(sum(self.strip_widths(matrix, work, size)) <= room for work in works)), _STRIP_FLOOR)

    def strip(self, slide: Slide, work: schema.Work) -> None:
        """Add the strip of the project's first matrix with columns in two rows, its block ending at the content's right edge (module notes)."""
        matrix = _strip_matrix(self.project)
        if matrix is None:
            return
        size = self.strip_size
        widths = self.strip_widths(matrix, work, size)
        room = _WIDTH - _STRIP_GAP * (len(widths) - 1)
        if sum(widths) > room:
            widths = [width * room / sum(widths) for width in widths]
        first = _LEFT + _WIDTH - sum(widths) - _STRIP_GAP * (len(widths) - 1)
        lefts = list(itertools.accumulate((width + _STRIP_GAP for width in widths[:-1]), initial=first))
        for index, (label, value, marked, color) in enumerate(self.strip_cells(matrix, work)):
            row, place = divmod(index, len(widths))
            shown, cut = texts.one_line("", label, value, widths[place], size)
            if cut:  # only in a block too wide at the floor size: the label gives way, the code stays
                self.cut.append(f"{work.key}: {matrix.label}")
            box = (lefts[place], _STRIP_TOP + row * _STRIP_ROW, widths[place], _STRIP_ROW)
            self.textbox(slide, box, texts.Text(shown, size, color=color, marked=marked), shown, wrap=False)

    def detail(self, work: schema.Work, crumb: texts.Text) -> None:
        """Add the detail slide of a work with slide texts (module notes); its title marked when its bibliography was not found."""
        slide = self.slide()
        self.strip(slide, work)
        self.head(slide, crumb, self.bibliographic(work, _title(work.display.title)), work.key)
        for name, left, top, width, height in _FIELDS:
            self.text(slide, (left, top, width, 0.8), texts.Text(self.words[name], 18, 14, bold=True, color="accent"), f"{work.key}: label")
            rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(left), Cm(top + 0.86), Cm(width), Cm(0.03))
            rule.fill.solid()
            rule.fill.fore_color.rgb = self.palette.rule
            rule.line.fill.background()
            self.text(slide, (left, top + 1.0, width, height), self.statement(work, name), f"{work.key}: {name}")

    def resolve(self, work: schema.Work) -> list[list[_Shown]]:
        """Return the shown figures of each group of the work's slide that keeps one, naming every refused figure.

        A work without a filed PDF (no PDF record, or none of its file in `pdf_paths`) refuses each figure as `no_pdf`.
        """
        assert work.slide is not None  # noqa: S101 - figures belong to a work with slide texts
        groups = [[evidence.figures.FigureRequest(item.page, item.caption, item.region) for item in group] for group in work.slide.figures]
        pdf = work.metadata.pdf
        filed = None if pdf is None else self.pdf_paths.get(pdf.name)  # `pdf_paths` alone locates a PDF, as for the links
        if filed is None:
            self.refused += [RefusedFigure(work.key, request.page, request.caption, "no_pdf") for group in groups for request in group]
            return []
        path = common.paths.pdfs(self.folder) / filed
        page_texts = sources.identify.load_texts(path, self.cache) if groups else None
        shown: list[list[_Shown]] = []
        for group in groups:
            assert page_texts is not None  # noqa: S101 - read above for any group
            first = [evidence.figures.resolve_figures(path, page_texts, [request], display=DISPLAY_BOX)[0] for request in group]
            boxed = [crop for crop in first if crop.box is not None]  # the crops found, also those too small for the whole area
            if len(boxed) == len(group) == 2:  # noqa: PLR2004 - a pair, each resolved again against its own cell
                beside = _beside(boxed)
                # The cell a crop is checked against and the one it is drawn into
                cells = zip(_pair_cells(_CHECKED, beside=beside), _pair_cells(_FIGURES, beside=beside), strict=True)
                final = [
                    _Shown(evidence.figures.resolve_figures(path, page_texts, [c.request], display=_pixels(checked))[0], cell, beside)
                    for c, (checked, cell) in zip(boxed, cells, strict=True)
                ]
            else:
                final = [_Shown(crop, _FIGURES) for crop in boxed]
            for crop in [*(crop for crop in first if crop.box is None), *(item.crop for item in final)]:
                if crop.refusal is not None:
                    self.refused.append(RefusedFigure(work.key, crop.request.page, crop.request.caption, crop.refusal))
            if kept := [item for item in final if item.crop.image is not None]:
                shown.append(kept)
        return shown

    def figure(self, work: schema.Work, crumb: texts.Text, title: str, items: Sequence[_Shown]) -> None:
        """Add a figure slide with the work's strip and without footer: each crop under its caption, fitted into its cell up to `MAX_UPSCALE`."""
        slide = self.slide(footer=False)
        self.strip(slide, work)
        self.head(slide, crumb, _title(title), work.key)
        for item in items:
            image, pixels, page = item.crop.image, item.crop.pixels, item.crop.request.page
            assert image is not None  # noqa: S101 - only rendered crops are shown
            assert pixels is not None  # noqa: S101
            left, top, width, height = item.cell
            caption = item.crop.request.caption if item.crop.text is None else _first_sentence(item.crop.text)
            caption = f"{self.words['page']} {page}: {caption}"
            self.text(slide, (left, top, width, _CAPTION), texts.Text(caption, 11, 9, color="grey"), f"{work.key}: caption on page {page}")
            top, height = top + _CAPTION, height - _CAPTION
            scale = min(width / pixels[0], height / pixels[1], evidence.figures.MAX_UPSCALE * 2.54 / _DISPLAY_DPI)  # cm per pixel
            shown = (pixels[0] * scale, pixels[1] * scale)
            position = (Cm(left + (width - shown[0]) / 2), Cm(top if item.beside else top + (height - shown[1]) / 2))
            picture = slide.shapes.add_picture(io.BytesIO(image), *position, Cm(shown[0]), Cm(shown[1]))
            picture.auto_shape_type = MSO_SHAPE.ROUNDED_RECTANGLE  # a mask of rounded corners, `_CORNER` in radius
            geometry = cast("CT_Picture", picture.element).spPr.prstGeom
            assert geometry is not None  # noqa: S101 - the mask just set is a preset geometry
            geometry.rewrite_guides([("adj", min(50_000, round(_CORNER / min(shown) * 100_000)))])  # the radius in 1/100000 of the shorter side

    def standing(self, work: schema.Work, cited: Sequence[tuple[str, texts.Link]], places: Mapping[str, int], up: int) -> texts.Text:
        """Return a detail slide's header line: `cited`, how many works build on it and compare with it and what it builds on, each with its link.

        It names as many of the latter as the line holds, else their number, and leaves out what it does not hold either.
        """
        parts: list[tuple[str, texts.Link]] = [*cited]
        lines = [_crumb(parts, up)]
        if (found := self.foundations.get(work.key)) and work.key in places:
            for number, one, more in (
                (len(found.builders), "one_follower", "followers"),
                (len(found.followers) - len(found.builders), "one_compare", "compare"),
            ):
                if number:
                    parts += [(texts.DOT, None), (self.words[one] if number == 1 else self.words[more].format(count=number), places[work.key])]
                    lines.append(_crumb(parts, up))
        if (bases := foundations.bases(work)) and work.key in places:
            before, after = self.words["based"].split("{names}")
            for count in range(min(_BASES, len(bases)) + 1):
                rest = self.words["based_more"].format(count=len(bases) - count) if count else str(len(bases))
                shown: list[tuple[str, texts.Link]] = [(self.names[base].term, places[base]) for base in bases[:count]]
                named = [part for index, piece in enumerate(shown) for part in (((", ", None), piece) if index else (piece,))]
                further = [(" " if count else "", None), (rest, places[work.key])] if count < len(bases) else []
                lines.append(_crumb([*parts, (texts.DOT + before, None), *named, *further, (after, None)], up))
        return next((line for line in reversed(lines) if texts.fits(line.text, _WIDTH, _HEADER_LINE[1], line.size)), lines[0])

    def draw(self, pages: Sequence[diagrams.Page], crumb: texts.Text) -> None:
        """Add the slides of the diagrams (`outputs_diagrams.layout`), each with a line on what an arrow means."""
        words = self.words
        about = [tuple(key for box in page.boxes if box.look == "foundation" for key in box.keys) for page in pages]
        totals, numbers = Counter(about), Counter[tuple[str, ...]]()  # two works may have one term, so the slides are counted by work
        for page, keys in zip(pages, about, strict=True):
            slide = self.slide()
            numbers[keys] += 1
            title = _numbered(f"{words['foundations']}: {page.title}", numbers[keys], totals[keys])
            self.head(slide, crumb, _title(title), words["foundations"], _TITLE_LINE)
            for arrow in page.arrows:
                for start, end in itertools.pairwise(arrow.points):
                    self.line(slide, start, end, arrow.role, head=arrow.head and end == arrow.points[-1])
            for box in page.boxes:
                self.box(slide, box)
            for label in page.labels:
                self.label(slide, label)
            self.text(
                slide,
                (_LEFT, _DIAGRAM_NOTE[0], _WIDTH, _DIAGRAM_NOTE[1]),
                texts.Text(words["arrow"], 11, color="grey"),
                f"{words['foundations']}: note",
            )

    def inline(self, paragraph: "_Paragraph", line: Sequence[texts.Text]) -> None:
        """Add the texts one after the other to the paragraph, each a run with its own link."""
        for text in line:
            self.write(paragraph, dataclasses.replace(text, runs=((len(text.text), text.link),)), text.text)

    def label(self, slide: Slide, label: diagrams.Label) -> None:
        """Add the texts of an arrow in the room they have beside or above it."""
        frame = slide.shapes.add_textbox(*map(Cm, label.area)).text_frame
        frame.word_wrap, frame.vertical_anchor, frame.auto_size = True, MSO_ANCHOR.MIDDLE, MSO_AUTO_SIZE.NONE
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = Emu(0)
        frame.paragraphs[0].alignment = PP_ALIGN.CENTER if label.centred else PP_ALIGN.LEFT
        self.inline(frame.paragraphs[0], label.texts)

    def box(self, slide: Slide, box: diagrams.Box) -> None:
        """Add a box of a diagram with its paragraphs, its colours those of what it shows (`_Palette.looks`)."""
        fill, edge = self.palette.looks[box.look]
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *map(Cm, box.area))
        shape.shadow.inherit = False
        shape.fill.solid()
        shape.fill.fore_color.rgb, shape.line.color.rgb, shape.line.width = fill, edge, Pt(0.75 if box.look == "list" else 1.5)
        frame = shape.text_frame
        frame.word_wrap, frame.vertical_anchor = True, MSO_ANCHOR.TOP if box.look == "list" else MSO_ANCHOR.MIDDLE
        frame.margin_left = frame.margin_right = Cm(_BOX_MARGINS[0])
        frame.margin_top = frame.margin_bottom = Cm(_BOX_MARGINS[1])
        for index, line in enumerate(box.paragraphs):
            paragraph = frame.add_paragraph() if index else frame.paragraphs[0]
            paragraph.alignment = PP_ALIGN.LEFT if box.look == "list" else PP_ALIGN.CENTER
            self.inline(paragraph, line)

    def line(self, slide: Slide, start: tuple[float, float], end: tuple[float, float], role: texts.Role, *, head: bool) -> None:
        """Add a straight line of a diagram between two points in cm in the colour of the role, with an arrowhead at its end or none."""
        connector = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *map(Cm, (*start, *end)))
        connector.line.color.rgb, connector.line.width = getattr(self.palette, role), Pt(1.75)
        if head:
            connector.line._get_or_add_ln().append(parse_xml(f'<a:tailEnd {nsdecls("a")} type="triangle" w="lg" len="med"/>'))  # noqa: SLF001 - python-pptx has no arrowhead


def has_texts(work: schema.Work) -> bool:
    """Return whether the work's slide record holds a statement with a non-blank text, which gives it a detail slide (`status` counts by it too)."""
    statements = [getattr(work.slide, name) for name, *_ in _FIELDS] if work.slide is not None else []
    return any(statement is not None and statement.text.strip() for statement in statements)


def _work_columns(project: store.Project) -> tuple[tuple[str, float], ...]:
    """Return the overview columns of `slide_columns` with their widths (`_COLUMN_WIDTHS`), the tier column only when the project defines tiers.

    The mechanism column takes the rest of `_WIDTH` when it is at least the column's least width; otherwise, or
    without a mechanism column, every width is scaled to fill `_WIDTH`.
    """
    settings = project.settings
    widths = {name: _COLUMN_WIDTHS[name] for name in settings.presentation.slide_columns if name != "tier" or settings.tiers}
    rest = _WIDTH - sum(width for name, width in widths.items() if name != "mechanism")
    if "mechanism" in widths and rest >= widths["mechanism"]:
        return tuple((name, rest if name == "mechanism" else width) for name, width in widths.items())
    scale = _WIDTH / sum(widths.values())
    return tuple((name, width * scale) for name, width in widths.items())


def mechanism(work: schema.Work) -> str:
    """Return the work's description up to its first `.`, `!` or `?` before a space or the end, all of it without one; empty without one."""
    text = (work.display.description or "").strip()
    end = _SENTENCE_END.search(text)
    return text[: end.end()] if end else text


def _cell(project: store.Project, work: schema.Work, name: str) -> str | None:
    """Return the text of a work's overview cell in the named column, None or empty without a value.

    The method is the coarse method and the short name, as far as present, joined by a middle dot, the method alone when
    it holds the short name; the mechanism the first sentence of the work's description (`mechanism`); a cluster by its
    section's text (`project_sorting.Section.text`), a contribution by its label, a tier by its key and the other values
    as given.
    """
    classification = work.classification
    match name:
        case "citation":
            return work.metadata.citation_label
        case "method":
            method, short = classification.method, classification.method_short
            return method if method and short and short in method else texts.DOT.join(part for part in (method, short) if part)
        case "mechanism":
            return mechanism(work)
        case "year":
            return None if work.metadata.year is None else str(work.metadata.year)
        case "cluster":
            section = sorting.section_of(project.taxonomy, work)
            return None if section is None else section.text
        case "contribution":
            value = classification.contribution
            return schema.CONTRIBUTION_LABELS[project.settings.language][value] if value else None
    return getattr(classification, name)  # tier and area


def _members(chapter: sorting.Chapter, section: sorting.Section | None) -> list[schema.Work]:
    """Return the chapter's works of a section in order, a cluster's with those of its sub-themes; the works without cluster for None."""
    key = None if section is None else section.key
    return [work for place, works in chapter.groups if key in ((None,) if place is None else (place.key, place.root)) for work in works]


def _has_topics(chapters: Sequence[sorting.Chapter]) -> bool:
    """Whether the deck has the topics slide: with more than one chapter or any cluster."""
    return len(chapters) > 1 or any(section is not None for chapter in chapters for section, _ in chapter.groups)


def _strip_matrix(project: store.Project) -> schema.MatrixSpec | None:
    """Return the matrix a detail slide shows as its strip: the project's first one with columns, None without one."""
    return next((matrix for matrix in project.settings.matrices if matrix.columns), None)


def _places(
    chapters: Sequence[sorting.Chapter], tables: Sequence[_Table], shown: Mapping[str, Sequence[Sequence[_Shown]]], number: int
) -> tuple[dict[str, int], dict[str, int]]:
    """Return the overview slide of every work and the detail slide of every work in `shown`, the first chapter starting at slide `number`."""
    overview: dict[str, int] = {}
    detail: dict[str, int] = {}
    for chapter, table in zip(chapters, tables, strict=True):
        overview |= {row.name: number + index for index, page in enumerate(table.pages) for row in page if not row.section}
        number += len(table.pages)
        for work in chapter.works:
            if work.key in shown:
                detail[work.key], number = number, number + 1 + len(shown[work.key])
    return overview, detail


def build_slides(  # noqa: PLR0913 - the project, its folder, the cache, and the date, theme and template the deck shows
    project: store.Project, folder: Path, cache: Path, pdf_paths: Mapping[str, str], *, date: dt.date, dark: bool, template: Path | None
) -> tuple[bytes, SlidesSummary]:
    """Lay out the deck of a loaded project and return its pptx bytes with the summary.

    Parameters
    ----------
    project : store.Project
        The loaded project.
    folder : Path
        Its folder, whose `pdfs/` holds the filed PDFs of the figures.
    cache : Path
        Existing cache folder outside every project, whose `pages/` serves the page texts (`sources_identify.load_texts`).
    pdf_paths : Mapping[str, str]
        Each filed PDF's path below `pdfs/` by its name (`project_pdfs.pdf_files`), for the links and the figures; a
        work whose PDF is not in it gets no PDF link and each of its figures is refused as `no_pdf`.
    date : datetime.date
        The date the cover and the footers show, an input so the same input gives the same bytes.
    dark : bool
        Whether the deck's texts and tables take the dark palette, and the built-in design a dark background.
    template : Path | None
        A pptx of the deck's slide size to build on (module notes); None for the built-in design.

    Returns
    -------
    tuple[bytes, SlidesSummary]
        The deck's bytes; slide count, number of works with a detail slide, the refused figures and the cut texts.

    Raises
    ------
    ValueError
        If a work's PDF filed in `pdf_paths` cannot be read or its page texts are refused (`sources_identify.load_texts`),
        or the template's slide size or layouts do not fit the deck (`_base`).

    """
    project = checks.shown_project(project)
    deck = _Deck(project, folder, cache, pdf_paths, date, dark=dark, template=template)
    words = deck.words
    chapters = sorting.chapters(project)
    shown = {work.key: deck.resolve(work) for chapter in chapters for work in chapter.works if has_texts(work)}  # the figures fix the slide numbers
    tables = [deck.chapter(chapter) for chapter in chapters]
    pages = diagrams.layout(project, words, diagrams.Jumps(), deck.pdf)
    draft = diagrams.places(pages, 1)  # no slide number changes the height of a row or a box
    bare = bool(tables) and not project.settings.tiers and not _has_topics(chapters)  # neither contents nor topics carry the note
    if bare:
        tables[0] = deck.chapter(chapters[0], deck.note(deck.guide(tables), draft))
    unplaced, _ = _places(chapters, tables, shown, 0)
    first = 2 + sum(len(table.pages) for table in deck.opening(chapters, tables, unplaced, draft, strip=bool(shown)))
    overview, detail = _places(chapters, tables, shown, first)
    end = first + sum(len(table.pages) for table in tables) + sum(1 + len(groups) for groups in shown.values())
    places = diagrams.places(pages, end)
    if bare:
        tables[0] = deck.chapter(chapters[0], deck.note(deck.guide(tables), places))
    cover = deck.slide()
    deck.text(cover, (_LEFT, 4.8, _WIDTH, 1.0), texts.Text(words["overview"], 20, 14, bold=True), "cover")
    deck.text(cover, (_LEFT, 6.0, _WIDTH, 3.2), texts.Text(project.settings.title, 36, 24, bold=True, color="accent"), "cover: title")
    deck.text(cover, (_LEFT, 9.6, _WIDTH, 1.0), texts.Text(deck.date, 18, 14), "cover: date")
    deck.text(cover, (_LEFT, 10.8, _WIDTH, 1.0), texts.Text(words["origin"], 14, 12), "cover: origin")
    opening = deck.opening(chapters, tables, overview, places, strip=bool(shown))
    for table in opening:
        deck.tables(table, {})
    for chapter, table in zip(chapters, tables, strict=True):
        deck.tables(table, detail)
        for section, works in chapter.groups:
            for work in (work for work in works if work.key in shown):
                tier = work.classification.tier
                cited: list[tuple[str, texts.Link]] = [
                    (f"{deck.section(section)} \N{EN DASH} ", None),
                    (work.metadata.citation_label, deck.pdf(work)),
                ]
                rest = f"{texts.DOT}{tier}" if tier else ""
                preprint = f"{texts.DOT}{_PREPRINT}" if work.metadata.holds_preprint else ""
                crumb = _crumb([*cited, (rest, None)], overview[work.key])
                deck.detail(work, deck.standing(work, [*cited, (preprint + rest, None)], places, overview[work.key]))
                for index, items in enumerate(shown[work.key], start=1):
                    title = f"{work.display.title}{texts.DOT}{words['figure']}" + (f" {index}" if len(shown[work.key]) > 1 else "")
                    deck.figure(work, crumb, title, items)
    deck.draw(diagrams.layout(project, words, diagrams.Jumps(overview | detail, places), deck.pdf), opening[-1].crumb)
    deck.resolve_jumps()
    return _serialize(deck.deck), SlidesSummary(len(deck.deck.slides), len(detail), tuple(deck.refused), tuple(dict.fromkeys(deck.cut)))
