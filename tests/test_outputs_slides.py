"""Tests of the slide deck of a literature project on a tiny synthetic project with a PDF built in the test.

Responsibilities:
  - Check the deck order: cover, contents (code, label and description of each tier, its works and first slide), the works
    by topic and tier, the legend of the strip's codes, then per tier its overview table and right after it its works'
    detail slides with their figure slides; the works without a tier last, a project without tiers as one chapter
    without contents
  - Check an overview table: a merged row per section in the sorting's order (a sub-theme after its cluster with the
    cluster's short name, «Ohne Cluster» last), the newest work first, every shown work once and in the workbook's order;
    a section that goes on repeated on the next slide, its row never the last of a slide
  - Check the works by topic and tier: their numbers and sums, a cluster with its sub-themes, and the slide each number
    links to; its rows spread evenly over several slides, a cluster never parted from its first sub-theme; none for a
    single chapter without clusters; without tiers one count column without a sum, the header lines up to the topics or
    nowhere, and the line on what the cells open under the topics, else under the first overview table
  - Check what PowerPoint repairs, on the built bytes with and without a template: plain text bodies of table cells, the
    core properties, the slide size, no slide linked to itself, nothing that lists a template's slides; and the link
    colours of the theme, the ink of the palette
  - Check the constant text sizes and that no box, table or picture of a slide overlaps another or the footer's line
  - Check the presentation choices: chosen columns with area, contribution and year (the mechanism column takes the rest of
    the width, empty values unmarked, the new cells unlinked) and columns without mechanism scaled to the content width; a
    chosen tier column dropped without tiers at the same total width
  - Check that an excluded work leaves the deck: no row, no slide, no count
  - Check that a work whose bibliography was not found has its overview citation and detail title italic grey with the
    label, and a found one its title plain
  - Check that a slide record without a statement text (a blank statement and a figure) gives no detail slide
  - Check a detail slide with all four fields: a verified one plain, an unverified one italic grey with its status
    word, a missing one as `missing`
  - Check the strip of the project's first matrix with columns: a cell with a code by its status as a field (a code without a locator
    marked `missing`, a code in no need of a quote plain), a cell without a code as its label alone in plain grey; its columns as
    wide as the texts of the slide's own work, the block ending at the content's right edge on detail and figure slides, and a
    too wide block smaller on every slide, then cut before the code
  - Check the short answers: the project's own as a lead, a row per answered question, each source once with its page and
    linked to its PDF, an unverified answer marked, a long one uncut at its size, the contents one slide later, the lead
    alone without a table; a piece of a text shortened by a cut loses its link
  - Check the diagrams of the connections: at the end of the deck, named in the contents and in the headers of the detail
    slides, their names and pages linked, an arrowhead on each arrow, and none in a project without their words
  - Check that a filed preprint is named in the header of the detail slide and nowhere else
  - Check the legend: a row per code with its name and explanation under a row naming the matrix and its place, without
    the explanation column when no meaning has a colon
  - Check the figure slides: a pair of very wide figures stacked, a landscape and a tall one side by side and starting on one
    line, each under its own caption, no footer and no master graphics, the figures down to the slide's bottom edge; a refused figure left out and
    named with its reason; a work whose PDF record has no filed file keeps its detail slide and has each figure refused as
    `no_pdf`; a stored region decides the picture
  - Check the caption: the first sentence of the whole caption, where that ends (labels, abbreviations, numbers), and the
    quoted beginning where the page gives no caption block
  - Check that a crop the area above a footer accepts stays though the taller figure area alone would refuse it, and
    grows into that area only up to `MAX_UPSCALE` times its pixels
  - Check each link kind once: footer title, a contents row's label and slide number, overview header, an overview row's
    citation to the PDF and its next filled cell to the detail slide (each none without one; the citation alone to the
    detail slide, else the PDF) with the line under the contents that says so, detail and figure header up a level,
    their citation to the PDF (none without a PDF), a picture nowhere
  - Check the text fit: a text shrinks to a smaller size, then is cut with an ellipsis that keeps its status word, and a
    cut text of the deck is named in the summary
  - Check the overview's method (coarse method and short name, the method alone when it holds the short name), its
    mechanism (the description's first sentence, empty without one), an empty cell without a method, a missing tier
    marked, and fewer rows per slide when they grow; every
    picture's rounded corners, the dark built-in design (master background, line above the footer, light ink, dark
    accent), a deck on a test-owned template (its slides, its category and its custom properties gone, the slide count as
    without, its master's background and shapes, its blank layout, its footer placeholders filled where the built-in
    design draws boxes, a long project title cut to them) and the refusal of a template of another slide size or without a
    blank layout
  - Check determinism: two builds give the same bytes

Design principles:
  - The project is written by `write_record` from small dictionaries and the PDF is built from text runs and filled
    rectangles in the test, so no fixture file is versioned
  - A slide is found by its title (`_slide`), so a test names what it reads and not where the deck happens to hold it

This module does NOT:
  - Test the figure crops, the quote rule, the sorting or the store's validators themselves (their own tests)
"""

import datetime as dt
import itertools
import re
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from lxml import etree
from openpyxl import load_workbook
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE, PP_PLACEHOLDER
from pptx.opc.constants import CONTENT_TYPE, RELATIONSHIP_TYPE
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Emu

from literature_evidence_map import evidence
from literature_evidence_map.common import common_paths as paths
from literature_evidence_map.outputs import outputs_checks as checks
from literature_evidence_map.outputs import outputs_slide_texts as texts
from literature_evidence_map.outputs import outputs_slides as slides
from literature_evidence_map.outputs import outputs_xlsx as xlsx
from literature_evidence_map.project import project_pdfs as pdfs
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

FIRST, SECOND, OTHER = "2020_Smith_Diffusion_flow", "2021_Lee_Graph_networks", "2019_Kim_Image_editing"
FILLERS = tuple(f"2001_Filler{index:02d}_Work" for index in range(10))
QUOTE = "The coupled networks predict the pixel noise field accurately."
FILLER = "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna "
WIDE, TALL = "q 0.3 0.3 0.3 rg 66 540 480 100 re f Q", "q 0.3 0.3 0.3 rg 250 440 100 200 re f Q"
LANDSCAPE = "q 0.3 0.3 0.3 rg 200 480 200 160 re f Q"
SMALL = "q 0.3 0.3 0.3 rg 200 480 176 84 re f Q"  # a 750 x 366 px crop: 12.5 cm show it at 1.94x, the 13.95 cm below a caption at 2.16x
CAPTIONS = tuple(
    f"Figure {number}: The {kind} drawing of the generated sample at rest."
    for number, kind in enumerate(("first wide", "second wide", "landscape", "tall", "small"), 1)
)
LONGER = (f"{CAPTIONS[0][:-1]}, as Eq. (2) gives it from an-", "other side. A second sentence.")  # the first figure's caption on its page
SETTINGS = {
    "schema_version": 3,
    "title": "Demo Literature",
    "language": "de",
    "search_allowed": False,
    "edge_type_weights": {"cites": 1, "compares": 2, "uses": 2, "extends": 3, "hierarchy": 3, "block": 2, "describes": 2, "refers": 1},
    "tiers": [
        {"key": "K1", "label": "Foundation", "description": "Direct predecessors", "core": True},
        {"key": "K2", "label": "Related", "description": "Related", "core": True},
        {"key": "V", "label": "Peripheral", "description": "Other works", "core": False},
    ],
    "matrices": [
        {"key": "open", "label": "Offen"},  # no columns yet
        {
            "key": "criteria",
            "label": "Kriterien",
            "columns": [{"key": "mass", "label": "Masse"}, {"key": "energy", "label": "Energie"}],
            "codes": [{"code": "R", "meaning": "representation: fixed by the model"}, {"code": "T", "meaning": "training"}],
        },
        {"key": "later", "label": "Weitere", "columns": [{"key": "volume", "label": "Volumen"}]},
    ],
}
TAXONOMY = ("guiding_questions", "method_groups", "building_blocks", "method_families", "aspects", "keywords")
UNVERIFIED = {"status": "unverified", "source": {"artifact": "agent", "ref": "a"}}
FOUND = {"artifact": "openalex", "ref": "W1"}  # a work's bibliography found, so its citation and title stay unmarked
NOT_FOUND = checks.BIBLIOGRAPHY_LABELS["de"]
CONTENTS, TOPICS, LEGEND = "Inhalt", "Themen und Stufen", "Legende"
K1, K2 = "K1 \N{MIDDLE DOT} Foundation", "K2 \N{MIDDLE DOT} Related"  # the chapters' titles
V = tuple(f"V \N{MIDDLE DOT} Peripheral ({page}/2)" for page in (1, 2))
FIGURES = tuple(f"Title flow \N{MIDDLE DOT} Abbildung {number}" for number in (1, 2))
CUSTOM = (  # a template's custom-properties part as the owner's template has one: a SharePoint content type id
    b'<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties"'
    b' xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
    b'<property fmtid="{D5CDD505-2E9C-101B-9397-08002B2CF9AE}" pid="2" name="ContentTypeId"><vt:lpwstr>0x0101</vt:lpwstr></property>'
    b"</Properties>"
)


def _page(content: str, caption: str | tuple[str, ...], top: float, extra: str = "") -> str:
    """Return a page stream: four body lines, the drawing, its 9 pt caption at `top` (a line each), four body lines below, an extra line."""
    lines = [(10, 60, 720 - 12 * row, FILLER[row : row + 80]) for row in range(4)]
    lines += [(9, 60, top - 11 * row, line) for row, line in enumerate((caption,) if isinstance(caption, str) else caption)]
    lines += [(10, 60, top - 40 - 12 * row, FILLER[row : row + 80]) for row in range(4)]
    lines += [(10, 60, 200, extra)] if extra else []
    return " ".join([content, *(f"BT /F1 {size} Tf 1 0 0 1 {x} {y} Tm ({text}) Tj ET" for size, x, y, text in lines)])


def _pdf() -> bytes:
    """Build a PDF of five pages, two very wide, a landscape, a tall and a small drawing above their captions, the quote on page 1."""
    streams = [
        _page(WIDE, LONGER, 520, QUOTE),
        _page(WIDE, CAPTIONS[1], 520),
        _page(LANDSCAPE, CAPTIONS[2], 460),
        _page(TALL, CAPTIONS[3], 420),
        _page(SMALL, CAPTIONS[4], 460),
    ]
    count = len(streams)
    kids = " ".join(f"{3 + i} 0 R" for i in range(count))
    font = "<< /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >>"
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", f"<< /Type /Pages /Kids [{kids}] /Count {count} >>".encode()]
    objects += [
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {3 + count + i} 0 R /Resources {font} >>".encode() for i in range(count)
    ]
    objects += [b"<< /Length %d >>\nstream\n" % len(stream) + stream.encode() + b"\nendstream" for stream in streams]
    body = b"%PDF-1.4\n"
    offsets = []
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(body))
        body += b"%d 0 obj\n" % number + obj + b"\nendobj\n"
    xref = len(body)
    body += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    body += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    return body + b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)


def _work(key: str, cluster: str, tier: str, *, core: bool, **extra: Any) -> schema.Work:  # noqa: ANN401 - record fields
    label = f"{key.split('_')[1]} ({key[:4]})"
    classification = {"tier": tier, "core": core, "cluster": cluster, "method": f"Method {key[-4:]}", "method_short": "A one-line mechanism"}
    metadata = {"title": key, "citation_label": label, "year": int(key[:4]), "identified_from": FOUND}
    data = {"key": key, "legacy_id": key, "metadata": metadata, "classification": classification}
    return schema.Work.model_validate(data | {"display": {"title": f"Title {key[-4:]}"}} | extra)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """Return a project of two clusters: c1 with a core work with slide texts and figures, a core work without and ten fillers, c2 with one work."""
    folder = tmp_path / "project"
    for name in ("records/taxonomy", "records/works", "records/resources", f"{folder.name}/pdfs"):
        (folder / name).mkdir(parents=True)
    (tmp_path / "cache" / "pages").mkdir(parents=True)
    store.write_record(folder / "records" / "project.yaml", schema.ProjectSettings.model_validate(SETTINGS))
    store.write_record(folder / "records" / "exclusions.yaml", [])
    for name in TAXONOMY:
        (folder / "records" / "taxonomy" / f"{name}.yaml").write_text("[]\n", encoding="utf-8")
    clusters = [schema.TopicCluster(key=key, label=label, short=label) for key, label in (("c1", "Rauschen"), ("c2", "Transport"))]
    store.write_record(folder / "records" / "taxonomy" / "topic_clusters.yaml", clusters)
    data = _pdf()
    (paths.pdfs(folder) / f"{FIRST}.pdf").write_bytes(data)
    pdf = {"artifact": "pdf", "ref": f"{FIRST}.pdf"}
    verified = {"page": 1, "place": "page 1", "quote": QUOTE, "status": "verified", "source": pdf}
    groups = [[{"page": 1, "caption": CAPTIONS[0][:-1]}, {"page": 2, "caption": CAPTIONS[1][:-1]}]]
    groups += [
        [{"page": 3, "caption": CAPTIONS[2][:-1]}, {"page": 4, "caption": CAPTIONS[3][:-1]}],
        [{"page": 2, "caption": "Figure 9: Not on this page"}],
    ]
    slide = {
        "problem": {"text": "Pixels exchange noise.", "locator": verified},
        "core": {"text": "Two coupled networks.", "locator": UNVERIFIED | {"quote": "a quote the PDF does not hold"}},
        "results": {"text": "Accurate temperature.", "locator": verified},
        "figures": groups,
    }
    metadata = {"title": FIRST, "citation_label": "Smith (2020)", "year": 2020, "pdf": {"name": f"{FIRST}.pdf"}, "identified_from": FOUND}
    matrix = {"cells": {"mass": "R", "energy": "T"}, "locators": {"energy": verified}}  # the mass cell has no locator
    works = [
        _work(FIRST, "c1", "K1", core=True, slide=slide, matrix=matrix, metadata=metadata),
        _work(SECOND, "c1", "K2", core=True),
        _work(OTHER, "c2", "K1", core=False, slide={"scope": {"text": "Image editing. " + "word " * 400, "locator": UNVERIFIED}}),
        *(_work(key, "c1", "V", core=False) for key in FILLERS),
    ]
    for work in works:
        store.write_record(folder / "records" / "works" / f"{work.key}.yaml", work)
    return folder


def _build(project: Path, name: str = "deck.pptx", *, dark: bool = False, template: Path | None = None) -> tuple[slides.SlidesSummary, Path]:
    """Build the deck as `build` does: the PDFs filed into their folders first, their paths below `pdfs/` passed on."""
    out = project.parent / name
    loaded = store.load_project(project)
    pdfs.file_pdfs(project, loaded)
    filed = {pdf: path.relative_to(paths.pdfs(project)).as_posix() for pdf, path in pdfs.pdf_files(project).items()}
    data, summary = slides.build_slides(loaded, project, project.parent / "cache", filed, date=dt.date(2026, 12, 10), dark=dark, template=template)
    out.write_bytes(data)
    return summary, out


def _deck(project: Path) -> Any:  # noqa: ANN401 - a python-pptx presentation
    return Presentation(str(_build(project)[1]))


def _titles(deck: Any) -> list[str]:  # noqa: ANN401 - a python-pptx presentation
    """Return the title of every slide in order, an empty one for the cover."""
    top = round(slides._TITLE[0], 2)
    return [
        "".join(shape.text_frame.text for shape in slide.shapes if shape.has_text_frame and round(shape.top.cm, 2) == top) for slide in deck.slides
    ]


def _number(deck: Any, title: str) -> int:  # noqa: ANN401 - a python-pptx presentation
    """Return the number of the one slide with the title."""
    assert _titles(deck).count(title) == 1
    return _titles(deck).index(title) + 1


def _slide(deck: Any, title: str) -> Any:  # noqa: ANN401 - a python-pptx presentation and slide
    return deck.slides[_number(deck, title) - 1]


def _table(deck: Any, title: str) -> Any:  # noqa: ANN401 - a python-pptx presentation and table
    (table,) = [shape.table for shape in _slide(deck, title).shapes if shape.has_table]
    return table


def _rows(deck: Any, title: str) -> list[list[str]]:  # noqa: ANN401 - a python-pptx presentation
    """Return the cell texts of the table on the slide with the title, a merged row as its one cell."""
    return [[cell.text for cell in row.cells if not cell.is_spanned] for row in _table(deck, title).rows]


def _listed(deck: Any, title: str) -> list[str]:  # noqa: ANN401 - a python-pptx presentation
    """Return the first cell of every row below the header on the slide with the title."""
    return [row[0] for row in _rows(deck, title)[1:]]


def _texts(slide: Any) -> dict[str, Any]:  # noqa: ANN401 - a python-pptx slide
    """Return the first run of every text box of the slide by its text."""
    return {shape.text_frame.text: shape.text_frame.paragraphs[0].runs[0] for shape in slide.shapes if shape.has_text_frame and shape.text_frame.text}


def _pictures(slide: Any) -> list[Any]:  # noqa: ANN401 - a python-pptx slide
    return [shape for shape in slide.shapes if shape.shape_type == MSO_SHAPE_TYPE.PICTURE]


def _shape(slide: Any, text: str) -> Any:  # noqa: ANN401 - a python-pptx shape
    """Return the text box of the slide holding the text."""
    (shape,) = [shape for shape in slide.shapes if shape.has_text_frame and shape.text_frame.text == text]
    return shape


def _run(table: Any, row: int, column: int) -> Any:  # noqa: ANN401 - a python-pptx table and text run
    return table.cell(row, column).text_frame.paragraphs[0].runs[0]


def _target(deck: Any, item: Any) -> int | str | None:  # noqa: ANN401 - a python-pptx deck and a shape or text run
    """Return where a shape's click or a text run links: the slide number of a jump, the address of a hyperlink, None without link."""
    if hasattr(item, "click_action"):
        action = item.click_action
        return deck.slides.index(action.target_slide) + 1 if action.target_slide is not None else action.hyperlink.address
    click = None if item._r.rPr is None else item._r.rPr.hlinkClick
    if click is None:
        return None
    relationship = item.part.rels[click.rId]
    if relationship.is_external:
        return relationship.target_ref
    assert click.action == "ppaction://hlinksldjump"
    return [slide.part for slide in deck.slides].index(relationship.target_part) + 1


def _present(project: Path, **choices: Any) -> None:  # noqa: ANN401 - presentation fields
    """Write the project's settings with these presentation choices."""
    settings = store.load_project(project).settings
    store.write_record(project / "records" / "project.yaml", settings.model_copy(update={"presentation": schema.Presentation(**choices)}))


def _classify(project: Path, key: str, **fields: Any) -> None:  # noqa: ANN401 - classification fields
    """Write the work back with these classification fields changed."""
    work = store.load_project(project).works[key]
    store.write_record(
        project / "records" / "works" / f"{key}.yaml", work.model_copy(update={"classification": work.classification.model_copy(update=fields)})
    )


def _figures(project: Path, figure: schema.SlideFigure) -> None:
    """Write the first work back with this one figure."""
    work = store.load_project(project).works[FIRST]
    assert work.slide is not None
    slide = work.slide.model_copy(update={"figures": [[figure]]})
    store.write_record(project / "records" / "works" / f"{FIRST}.yaml", work.model_copy(update={"slide": slide}))


def _relate(project: Path, key: str, *targets: str, gist: str | None = "Netz") -> None:
    """Write the work back as one that uses the targets, each with these words."""
    work = store.load_project(project).works[key]
    relations = [
        schema.Relation.model_validate(
            {"id": f"r{number}", "role": "uses", "target": target, "detail": "d", "gist": gist, "citing": UNVERIFIED | {"page": 2}}
        )
        for number, target in enumerate(targets, start=1)
    ]
    store.write_record(project / "records" / "works" / f"{key}.yaml", work.model_copy(update={"relations": relations}))


def _connect(project: Path) -> None:
    """Let 14 works use the first one, 13 new ones and that of the other cluster, six fillers the second, two those six and two a last one."""
    for index in range(13):
        key = f"2022_Extra{index:02d}_Work"
        store.write_record(project / "records" / "works" / f"{key}.yaml", _work(key, "c1", "K2", core=False))
        _classify(project, key, method_short="Net")
        _relate(project, key, FIRST)
    _classify(project, SECOND, method_short=None)
    for key in FILLERS[:6]:
        _relate(project, key, SECOND)
    for key in FILLERS[6:8]:
        _relate(project, key, *FILLERS[:6])
    _relate(project, FILLERS[8], FILLERS[9])
    _relate(project, OTHER, FIRST)
    _relate(project, FIRST, FILLERS[9])


def _answer(project: Path, own: dict[str, Any] | None, *answers: dict[str, Any] | None) -> None:
    """Write the project's own answer and a guiding question per further answer."""
    settings = store.load_project(project).settings
    given = None if own is None else schema.Answer.model_validate(own)
    store.write_record(project / "records" / "project.yaml", settings.model_copy(update={"answer": given}))
    entries = [{"id": f"Q{number}", "name": f"Question {number}?", "task": "t", "description": "d"} for number in range(1, len(answers) + 1)]
    questions = [schema.GuidingQuestion.model_validate(entry | {"answer": answer}) for entry, answer in zip(entries, answers, strict=True)]
    store.write_record(project / "records" / "taxonomy" / "guiding_questions.yaml", questions)


def _rests(text: str, *items: tuple[str, str]) -> dict[str, Any]:
    """Return an answer of the text resting on these items of works."""
    return {"text": text, "sources": [{"work": work, "item": item} for work, item in items]}


def _subtheme(project: Path) -> None:
    """Add a sub-theme of the first cluster, listed last and shown right after its cluster."""
    clusters = [*store.load_project(project).taxonomy.topic_clusters, schema.TopicCluster(key="c1a", label="Fluss", short="Fl", parent="c1")]
    store.write_record(project / "records" / "taxonomy" / "topic_clusters.yaml", clusters)


def test_each_tiers_table_is_followed_by_its_works_details_with_figures(project: Path) -> None:
    summary, out = _build(project)
    deck = Presentation(str(out))
    assert _titles(deck) == ["", CONTENTS, TOPICS, LEGEND, K1, "Title flow", *FIGURES, "Title ting", K2, *V]
    assert (summary.slides, summary.detailed) == (12, 2)
    assert _rows(deck, CONTENTS) == [
        ["Kürzel", "Kapitel", "Bedeutung", "Arbeiten", "Folie"],
        ["K1", "Foundation", "Direct predecessors", "2", "5"],
        ["K2", "Related", "", "1", "10"],  # a description that repeats the label is not shown
        ["V", "Peripheral", "Other works", "10", "11"],
    ]


def test_a_chapter_lists_its_sections_with_the_newest_work_first_and_every_work_once_as_the_workbook_does(project: Path) -> None:
    _subtheme(project)
    _classify(project, SECOND, tier="K1")
    _classify(project, FILLERS[0], tier="K1")
    _classify(project, FILLERS[1], tier="K1", cluster="c1a")
    _classify(project, FILLERS[2], tier="K1", cluster=None)
    _classify(project, FILLERS[3], tier=None)
    deck = _deck(project)
    sections = ("1 Rauschen", "1.1 Rauschen \N{MIDDLE DOT} Fluss", "2 Transport", "Ohne Cluster")
    works = (["Lee (2021)", "Smith (2020)", "Filler00 (2001)"], ["Filler01 (2001)"], ["Kim (2019)"], ["Filler02 (2001)"])
    assert _listed(deck, K1) == [text for section, listed in zip(sections, works, strict=True) for text in (section, *listed)]
    section = _table(deck, K1).cell(1, 0)
    assert (section.is_merge_origin, section.span_width, _run(_table(deck, K1), 1, 0).font.bold) == (True, 3, True)
    assert _listed(deck, "Ohne Stufe") == ["1 Rauschen", "Filler03 (2001)"]  # the last chapter
    chapters = [title for title in _titles(deck) if title.startswith(("K1", "V", "Ohne"))]
    shown = [text for title in chapters for text in _listed(deck, title) if text not in sections]
    loaded = store.load_project(project)
    sheet = load_workbook(BytesIO(xlsx.build_xlsx(loaded, {})[0]))["Arbeiten"]
    keys = [row[-1] for row in sheet.iter_rows(min_row=2, values_only=True)]  # the key is the last column
    assert shown == [loaded.works[key].metadata.citation_label for key in keys]
    assert sorted(keys) == sorted(loaded.works)


def test_a_section_that_goes_on_is_repeated_and_its_row_never_ends_a_slide(project: Path) -> None:
    labels = [f"Filler{index:02d} (2001)" for index in range(10)]
    deck = _deck(project)
    assert [_listed(deck, title) for title in V] == [["1 Rauschen", *labels[:9]], ["1 Rauschen", labels[9]]]
    for key in FILLERS[8:]:  # eight works leave room for the next section's row, not for its first work
        _classify(project, key, cluster="c2")
    deck = _deck(project)
    assert [_listed(deck, title) for title in V] == [["1 Rauschen", *labels[:8]], ["2 Transport", *labels[8:]]]


def test_the_works_by_topic_and_tier_link_to_the_slide_where_the_topic_starts(project: Path) -> None:
    _subtheme(project)
    for key in (FIRST, SECOND, *FILLERS[:8]):  # the cluster keeps no work of its own
        _classify(project, key, cluster="c1a")
    _classify(project, FILLERS[8], cluster="c2")
    _classify(project, FILLERS[9], cluster=None)
    deck = _deck(project)
    none = "\N{EN DASH}"
    assert _rows(deck, TOPICS) == [
        ["Thema", "K1", "K2", "V", "Summe"],
        ["1 Rauschen", "1", "1", "8", "10"],
        ["1.1 Fluss", "1", "1", "8", "10"],
        ["2 Transport", "1", none, "1", "2"],
        ["Ohne Cluster", none, none, "1", "1"],
    ]
    table = _table(deck, TOPICS)
    assert [_run(table, row, 0).font.bold for row in (1, 2, 3, 4)] == [True, False, True, True]
    first, second, third, fourth = (_number(deck, title) for title in (K1, K2, *V))
    links = [[_target(deck, _run(table, row, column)) for column in range(1, 5)] for row in (1, 2, 3, 4)]
    assert links == [[first, second, third, None], [first, second, third, None], [first, None, fourth, None], [None, None, fourth, None]]


def test_a_slide_record_without_statement_text_gives_no_detail_slide(project: Path) -> None:
    textless = {"problem": {"text": " ", "locator": UNVERIFIED}, "figures": [[{"page": 1, "caption": "A figure alone."}]]}
    store.write_record(project / "records" / "works" / f"{SECOND}.yaml", _work(SECOND, "c1", "K2", core=True, slide=textless))
    summary, _ = _build(project)
    assert (summary.slides, summary.detailed) == (12, 2)


def test_an_excluded_work_leaves_the_deck(project: Path) -> None:
    store.write_record(project / "records" / "exclusions.yaml", [schema.Exclusion(id=SECOND, reason="off topic")])
    deck = _deck(project)
    assert [row[0] for row in _rows(deck, CONTENTS)] == ["Kürzel", "K1", "V"]  # the only work of its chapter
    assert [row[-1] for row in _rows(deck, TOPICS)] == ["Summe", "11", "1"]


def test_a_detail_slide_shows_each_field_by_its_status(project: Path) -> None:
    texts = _texts(_slide(_deck(project), "Title flow"))
    plain, marked, missing = texts["Pixels exchange noise."], texts["Two coupled networks. [ungeprüft]"], texts["fehlt"]
    assert (plain.font.italic, marked.font.italic, missing.font.italic) == (False, True, True)
    assert str(marked.font.color.rgb) == str(missing.font.color.rgb) == "808080"
    assert {"Problem und Eingaben", "Methodischer Kern", "Zentrale Ergebnisse", "Geltungsbereich"} <= set(texts)
    assert "1 Rauschen \N{EN DASH} Smith (2020) \N{MIDDLE DOT} K1" in texts


def test_the_strip_shows_a_cell_with_a_code_by_its_status_and_one_without_as_its_grey_label(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    deck = _deck(project)
    first, other = _texts(_slide(deck, "Title flow")), _texts(_slide(deck, "Title ting"))
    marked, plain = first["Masse R"], first["Energie T"]  # a code keeps its cell: no status word
    empty = other["Masse"]
    assert (marked.font.italic, plain.font.italic, empty.font.italic) == (True, False, False)
    assert str(marked.font.color.rgb) == str(empty.font.color.rgb) == "808080"
    assert str(plain.font.color.rgb) == "191919"
    assert not [text for text in first if "Volumen" in text]  # only the first matrix with columns has its strip
    monkeypatch.setattr(checks, "item_status", lambda _owner, _path: None)  # an item that needs no quote
    assert not _texts(_slide(_deck(project), "Title flow"))["Masse R"].font.italic


def test_the_strip_ends_at_the_right_edge_with_columns_as_wide_as_the_texts_of_its_own_work_also_on_a_figure_slide(project: Path) -> None:
    columns = [{"key": key, "label": label} for key, label in (("mass", "Masse"), ("energy", "Energie"), ("flux", "Fluss"))]
    matrices = [{**SETTINGS["matrices"][1], "columns": columns}]
    store.write_record(project / "records" / "project.yaml", schema.ProjectSettings.model_validate(SETTINGS | {"matrices": matrices}))
    other = store.load_project(project).works[OTHER]
    labelled = other.model_copy(update={"matrix": schema.WorkMatrix(labels={"mass": "M" * 100})})
    store.write_record(project / "records" / "works" / f"{OTHER}.yaml", labelled)
    deck = _deck(project)
    point = 2.54 / 72  # cm; the texts in 1/1000 em of Arial: «Masse R» 3945, «Energie T» 4335, «Energie» 3446, an M 833
    for title, shown, ems in (
        ("Title flow", ("Masse R", "Energie T"), (3.945, 4.335)),
        (FIGURES[0], ("Masse R", "Energie T"), (3.945, 4.335)),
        ("Title ting", ("M" * 100, "Energie"), (83.3, 3.446)),
    ):
        first, last = (_shape(_slide(deck, title), text) for text in shown)
        sizes = [shape.text_frame.paragraphs[0].runs[0].font.size.pt for shape in (first, last)]
        assert sizes == [9.5, 9.5]  # one size in the deck, at which its longest block fits
        assert [first.width.cm, last.width.cm] == pytest.approx([em * 9.5 * point for em in ems], abs=0.001)
        assert (Emu(last.left + last.width).cm, Emu(last.left - first.left - first.width).cm) == pytest.approx((2.24 + 30.58, 0.6), abs=0.001)


@pytest.mark.parametrize(("letters", "size", "cut"), [(120, 8.5, False), (200, 7, True)], ids=["shrunk", "cut"])
def test_a_strip_wider_than_the_content_has_one_smaller_size_and_cuts_a_label_before_its_code(
    project: Path, letters: int, size: float, *, cut: bool
) -> None:
    first = store.load_project(project).works[FIRST]
    matrix = first.matrix.model_copy(update={"labels": {"mass": "M" * letters}})
    store.write_record(project / "records" / "works" / f"{FIRST}.yaml", first.model_copy(update={"matrix": matrix}))
    summary, out = _build(project)
    deck = Presentation(str(out))
    assert _texts(_slide(deck, "Title ting"))["Masse"].font.size.pt == size  # also where the long label is not
    (long,) = [text for text in _texts(_slide(deck, "Title flow")) if text.startswith("MMM")]
    assert (long.endswith("\N{HORIZONTAL ELLIPSIS} R"), f"{FIRST}: Kriterien" in summary.cut) == (cut, cut)


def test_a_work_whose_bibliography_was_not_found_has_its_citation_and_detail_title_marked(project: Path) -> None:
    other = store.load_project(project).works[OTHER]
    unidentified = other.metadata.model_copy(update={"identified_from": None})
    store.write_record(project / "records" / "works" / f"{OTHER}.yaml", other.model_copy(update={"metadata": unidentified}))
    deck = _deck(project)
    citation = _run(_table(deck, K1), 4, 0)  # the second section's one work
    marked = f"Title ting [{NOT_FOUND}]"
    title = _texts(_slide(deck, marked))[marked]
    assert (citation.text, citation.font.italic, title.font.italic) == (f"Kim (2019) [{NOT_FOUND}]", True, True)
    assert str(citation.font.color.rgb) == str(title.font.color.rgb) == "808080"
    first = _texts(_slide(deck, "Title flow"))["Title flow"]  # a found bibliography stays unmarked
    assert (first.font.italic, str(first.font.color.rgb)) == (False, "8C195F")


def test_a_pair_stands_as_it_shows_larger_each_under_its_own_caption_and_a_refused_figure_is_named(project: Path) -> None:
    summary, out = _build(project)
    deck = Presentation(str(out))
    assert summary.refused == (slides.RefusedFigure(FIRST, 2, "Figure 9: Not on this page", "caption_not_on_page"),)
    whole = f"{LONGER[0][:-1]}{LONGER[1].partition('.')[0]}."  # joined over the line end, up to its first sentence
    shown = []
    for title, captions in ((FIGURES[0], (whole, CAPTIONS[1])), (FIGURES[1], CAPTIONS[2:4])):
        slide, first_page = _slide(deck, title), 1 if title == FIGURES[0] else 3
        above = [_shape(slide, f"S. {page}: {caption}") for page, caption in enumerate(captions, start=first_page)]
        pictures = _pictures(slide)
        assert [caption.text_frame.paragraphs[0].runs[0].font.size.pt for caption in above] == [11, 11]
        for caption, picture in zip(above, pictures, strict=True):
            assert caption.top + caption.height <= picture.top + 1  # EMU, rounded
            assert caption.left <= picture.left <= picture.left + picture.width <= caption.left + caption.width + 1
        shown.append((above, pictures))
    (wide_captions, wide), (beside_captions, (landscape, tall)) = shown
    assert (wide[0].left, wide[0].top + wide[0].height <= wide_captions[1].top) == (wide[1].left, True)  # two very wide ones stacked
    assert (beside_captions[0].top, beside_captions[0].left + beside_captions[0].width <= beside_captions[1].left) == (beside_captions[1].top, True)
    assert landscape.top == tall.top == pytest.approx(beside_captions[0].top + beside_captions[0].height, abs=2)  # on one line under the captions
    assert landscape.width == pytest.approx(beside_captions[0].width, abs=2)  # each as large as its cell allows
    assert tall.top + tall.height == pytest.approx(Emu(6_858_000), abs=2)  # the slide's bottom edge


@pytest.mark.parametrize(
    ("caption", "shown"),
    [
        ("Fig. 3. Velocity profile. More text.", "Fig. 3. Velocity profile."),
        ("Abb. 2 Strömung in Schüttgut, z. B. Sand (vgl. Ref. [3]). Mehr.", "Abb. 2 Strömung in Schüttgut, z. B. Sand (vgl. Ref. [3])."),
        ("Figure 2.1: Data of Smith et al. (2020) up to 0.5. The rest.", "Figure 2.1: Data of Smith et al. (2020) up to 0.5."),
        ("Fig. 1 | Overview of the method. a, The encoder.", "Fig. 1 | Overview of the method."),
        ("Figure 4: No sentence end", "Figure 4: No sentence end"),
    ],
)
def test_a_caption_is_shown_up_to_the_end_of_its_first_sentence_after_the_label(caption: str, shown: str) -> None:
    assert slides._first_sentence(caption) == shown


def test_a_work_whose_pdf_record_has_no_filed_file_keeps_its_detail_slide_and_refuses_its_figures_as_no_pdf(project: Path) -> None:
    (paths.pdfs(project) / f"{FIRST}.pdf").unlink()  # the record stays, `pdf_paths` holds no file for it
    summary, out = _build(project)
    requests = [*((page, CAPTIONS[page - 1][:-1]) for page in (1, 2, 3, 4)), (2, "Figure 9: Not on this page")]
    assert summary.refused == tuple(slides.RefusedFigure(FIRST, page, caption, "no_pdf") for page, caption in requests)
    titles = _titles(Presentation(str(out)))
    assert titles[titles.index("Title flow") + 1] == "Title ting"  # its detail slide, no figure slide


def test_a_figure_slide_has_no_footer_and_no_master_graphics(project: Path) -> None:
    deck = _deck(project)
    title, date = "Demo Literature", "10. Dezember 2026"
    detail = _slide(deck, "Title flow")
    assert {title, date, str(_number(deck, "Title flow"))} <= set(_texts(detail))
    assert detail.element.get("showMasterSp") is None
    for name in FIGURES:
        figure = _slide(deck, name)
        assert not {title, date, str(_number(deck, name))} & set(_texts(figure))
        assert figure.element.get("showMasterSp") == "0"  # no line or logo of the master


def test_the_texts_keep_their_sizes_and_nothing_on_a_slide_overlaps(project: Path) -> None:
    _connect(project)
    _answer(project, _rests("In short.", (FIRST, "slide.problem")), _rests("An answer.", (FIRST, "slide.problem")))
    deck = _deck(project)
    sizes: dict[float, set[float]] = {}
    for slide in deck.slides:
        boxes = [(shape.left, shape.top, shape.left + shape.width, shape.top + shape.height) for shape in slide.shapes]
        for one, other in itertools.combinations(boxes, 2):
            assert min(one[2], other[2]) - max(one[0], other[0]) <= 2 or min(one[3], other[3]) - max(one[1], other[1]) <= 2  # EMU, rounded
        line = Emu(int(deck.slide_master.shapes[-1].top))
        assert slide.element.get("showMasterSp") == "0" or not [box for box in boxes if box[1] < line < box[3]]
        for shape in slide.shapes:
            if shape.has_text_frame and shape.text_frame.text:
                sizes.setdefault(round(shape.top.cm, 2), set()).add(shape.text_frame.paragraphs[0].runs[0].font.size.pt)
    assert (sizes[slides._HEADER_LINE[0]], sizes[slides._TITLE[0]]) == ({14}, {24})
    assert sizes[round(slides._FIELDS[0][2] + 1.0, 2)] == {14}
    cells = [[_run(_table(deck, title), row, 0).font.size.pt for row in (0, 1)] for title in (CONTENTS, TOPICS, K1)]
    assert (cells, _run(_table(deck, K1), 2, 1).font.size.pt) == ([[14, 12.5], [14, 12], [14, 12.5]], 12.5)


def test_the_deck_links_footer_contents_headers_overview_entries_and_pdfs(project: Path) -> None:
    deck = _deck(project)
    pdf = f"../pdfs/01_Rauschen/{FIRST}.pdf"  # filed by the build into its section folder
    detail, overview = _slide(deck, "Title flow"), _number(deck, K1)
    assert _target(deck, _shape(detail, "Demo Literature")) == 1  # the footer title
    contents = [[_target(deck, _run(_table(deck, CONTENTS), row, column)) for column in range(5)] for row in (1, 2, 3)]
    assert contents == [[None, start, None, None, start] for start in (_number(deck, title) for title in (K1, K2, V[0]))]
    assert [_target(deck, _shape(_slide(deck, title), "Literaturübersicht")) for title in (TOPICS, LEGEND, K1)] == [2, 2, 2]  # the contents
    header = _shape(detail, "1 Rauschen \N{EN DASH} Smith (2020) \N{MIDDLE DOT} K1")
    citation = header.text_frame.paragraphs[0].runs[1]
    assert (_target(deck, header), citation.text, _target(deck, citation)) == (overview, "Smith (2020)", pdf)  # up a level; the citation to the PDF
    figure = _slide(deck, FIGURES[0])
    figure_header = _shape(figure, header.text_frame.text)  # a figure slide's header line links as its detail slide's
    assert (_target(deck, figure_header), _target(deck, figure_header.text_frame.paragraphs[0].runs[1])) == (overview, pdf)
    assert [_target(deck, picture) for picture in _pictures(figure)] == [None, None]
    other = _shape(_slide(deck, "Title ting"), "2 Transport \N{EN DASH} Kim (2019) \N{MIDDLE DOT} K1")  # a work without PDF
    assert (_target(deck, other), _target(deck, other.text_frame.paragraphs[0].runs[1])) == (overview, None)


def test_the_answers_open_the_deck_with_their_sources_linked_and_an_unverified_one_marked(project: Path) -> None:
    result = schema.Statement.model_validate({"text": "r", "locator": UNVERIFIED | {"page": 3, "quote": "a quote"}})
    other = store.load_project(project).works[OTHER]
    store.write_record(
        project / "records" / "works" / f"{OTHER}.yaml", other.model_copy(update={"claims": other.claims.model_copy(update={"result": result})})
    )
    own = _rests("In one sentence.", (FIRST, "slide.problem"), (FIRST, "slide.results"))  # two items on one page
    long = "Both hold. " * 29  # 319 characters
    _answer(project, own, None, _rests(long.strip(), (FIRST, "slide.problem"), (OTHER, "claims.result")))
    summary, out = _build(project)
    deck = Presentation(str(out))
    answers, pdf = "Kurz beantwortet", f"../pdfs/01_Rauschen/{FIRST}.pdf"
    assert _titles(deck)[:4] == ["", answers, CONTENTS, TOPICS]
    lead = _shape(_slide(deck, answers), "In one sentence. \N{EN DASH} Smith (2020), S. 1").text_frame.paragraphs[0].runs
    assert [_target(deck, run) for run in lead] == [None, pdf]
    sources = "Smith (2020), S. 1 \N{MIDDLE DOT} Kim (2019), S. 3"
    assert _rows(deck, answers)[1:] == [["Question 2?", f"{long.strip()} [ungeprüft]", sources]]  # the first question has no answer
    table = _table(deck, answers)
    assert (_run(table, 1, 1).font.italic, _run(table, 1, 1).font.size.pt, "Question 2?: answer" in summary.cut) == (True, 12.5, False)
    assert [_target(deck, run) for run in table.cell(1, 2).text_frame.paragraphs[0].runs] == [pdf, None, None]  # the second work has no PDF
    up = [_target(deck, _shape(_slide(deck, title), "Literaturübersicht")) for title in (answers, TOPICS, LEGEND, K1)]
    assert up == [None, 3, 3, 3]  # the contents
    assert _rows(deck, CONTENTS)[1][-1] == str(_number(deck, K1)) == "6"
    _answer(project, own)
    alone = _slide(_deck(project), answers)
    assert not [shape for shape in alone.shapes if shape.has_table]  # the project's own answer needs no table


def test_a_piece_that_a_cut_shortened_loses_its_link_and_a_whole_one_keeps_it() -> None:
    text = texts.pieces([("Smith (2020), S. 1", "a"), (" \N{MIDDLE DOT} ", None), ("Kim (2019), S. 3", "b")], texts.Text(""))
    deck = Presentation()
    paragraph = deck.slides.add_slide(deck.slide_layouts[6]).shapes.add_textbox(*[Emu(1)] * 4).text_frame.paragraphs[0]
    runs = slides._style(paragraph, "Smith (2020), S. 1 \N{MIDDLE DOT} Kim (2019),\N{HORIZONTAL ELLIPSIS}", text, slides._LIGHT)
    assert [(run.text, link) for run, link in runs][::2] == [("Smith (2020), S. 1", "a"), ("Kim (2019),\N{HORIZONTAL ELLIPSIS}", None)]


def test_the_diagrams_end_the_deck_and_the_contents_and_the_detail_slides_lead_to_them(project: Path) -> None:
    _connect(project)
    deck = _deck(project)
    what, dot = "Verbindungen", " \N{MIDDLE DOT} "
    titles = [f"{what}: A one-line mechanism", f"{what}: Lee 2021"]  # the first by its short method name
    first = _titles(deck).index(titles[0]) + 1
    assert _titles(deck)[first - 1 : first + 1] == titles
    assert [title.partition(" (")[0] for title in _titles(deck)[first + 1 :]] == [titles[0]] * 2  # other works of the same method, not counted on
    last = len(_rows(deck, CONTENTS)) - 1
    assert (_rows(deck, CONTENTS)[last][1], _rows(deck, CONTENTS)[last][-1]) == (what, str(first))
    assert [_target(deck, _run(_table(deck, CONTENTS), last, column)) for column in (1, 4)] == [first, first]
    header = _shape(
        _slide(deck, "Title flow"), f"1 Rauschen \N{EN DASH} Smith (2020){dot}K1{dot}14 bauen darauf auf{dot}baut auf A one-line mechanism auf"
    ).text_frame.paragraphs[0]
    assert [_target(deck, run) for run in header.runs if run.text in ("14 bauen darauf auf", "A one-line mechanism")] == [first, first + 3]
    said = [_shape(deck.slides[first - 1], "nutzt Netz [fehlt] (S.\N{NO-BREAK SPACE}2)").text_frame.paragraphs[0]]
    assert _target(deck, said[0].runs[-1]) == f"../pdfs/01_Rauschen/{FIRST}.pdf"  # the page on the arrow to what it builds on
    other = _shape(
        _slide(deck, "Title ting"), f"2 Transport \N{EN DASH} Kim (2019){dot}K1{dot}baut auf A one-line mechanism auf"
    ).text_frame.paragraphs[0]
    assert (other.runs[-2].text, _target(deck, other.runs[-2])) == ("A one-line mechanism", first)
    single = deck.slides[first]  # the second foundation with its six followers
    bar = next(shape for shape in single.shapes if shape.has_text_frame and shape.text_frame.text.startswith("Lee 2021"))
    assert _target(deck, bar.text_frame.paragraphs[0].runs[0]) == _number(deck, K2 + " (2/2)")  # without a detail slide its overview slide
    arrows = [shape for shape in single.shapes if shape.shape_type == MSO_SHAPE_TYPE.LINE]
    assert (len(arrows), {etree.QName(arrow.line._ln[-1]).localname for arrow in arrows}) == (6, {"tailEnd"})
    said = [shape.text_frame.paragraphs[0] for shape in single.shapes if shape.has_text_frame and shape.text_frame.text.startswith("nutzt")]
    assert {"".join(run.text for run in line.runs) for line in said} == {"nutzt Netz [fehlt] (S.\N{NO-BREAK SPACE}2)"}
    assert {_target(deck, line.runs[-1]) for line in said} == {None}  # a work without a filed PDF


def test_a_project_without_the_words_of_the_diagrams_has_none(project: Path) -> None:
    _relate(project, OTHER, FIRST, gist=None)
    deck = _deck(project)
    assert not [title for title in _titles(deck) if "baut" in title]
    assert _shape(_slide(deck, "Title flow"), "1 Rauschen \N{EN DASH} Smith (2020) \N{MIDDLE DOT} K1")
    assert len(_rows(deck, CONTENTS)) == 1 + 3


def test_a_preprint_is_named_in_the_header_of_the_detail_slide_alone(project: Path) -> None:
    work = store.load_project(project).works[FIRST]
    filed = schema.PdfFile(name=f"{FIRST}.pdf", source="https://arxiv.org/pdf/2001.00001v1")
    metadata = work.metadata.model_copy(update={"doi": "10.1234/invented", "pdf": filed})
    store.write_record(project / "records" / "works" / f"{FIRST}.yaml", work.model_copy(update={"metadata": metadata}))
    deck = _deck(project)
    before, dot = "1 Rauschen \N{EN DASH} Smith (2020)", " \N{MIDDLE DOT} "
    header = _shape(_slide(deck, "Title flow"), f"{before}{dot}PDF: Preprint{dot}K1").text_frame.paragraphs[0].runs
    assert [(run.text, _target(deck, run) is not None) for run in header][1] == ("Smith (2020)", True)
    assert _shape(_slide(deck, FIGURES[0]), f"{before}{dot}K1")


@pytest.mark.parametrize(
    ("columns", "entry", "note"),
    [
        (["citation", "method"], 1, "In den Tabellen öffnet «Zitation» das PDF und «Methode» die Detailfolie."),
        (["area", "citation", "year"], 2, "In den Tabellen öffnet «Zitation» das PDF und «Jahr» die Detailfolie."),  # no work has an area
        (["citation"], None, "In den Tabellen öffnet «Zitation» das PDF."),
    ],
    ids=["method", "first-filled", "citation-alone"],
)
def test_an_overview_row_opens_the_pdf_by_its_citation_and_the_detail_slide_by_its_next_filled_cell(
    project: Path, columns: list[str], entry: int | None, note: str
) -> None:
    second = store.load_project(project).works[SECOND]  # a work with a PDF and no detail slide
    filed = second.metadata.model_copy(update={"pdf": schema.PdfFile(name=f"{SECOND}.pdf")})
    store.write_record(project / "records" / "works" / f"{SECOND}.yaml", second.model_copy(update={"metadata": filed}))
    (paths.pdfs(project) / f"{SECOND}.pdf").write_bytes(_pdf())
    _present(project, slide_columns=columns)
    deck = _deck(project)
    place = columns.index("citation")
    links = [
        {column: _target(deck, _run(_table(deck, title), row, column)) for column in {place, entry} if column is not None}
        for title, row in ((K1, 2), (K1, 4), (K2, 2))
    ]
    pdf = "../pdfs/01_Rauschen/{}.pdf".format
    slide = [{} if entry is None else {entry: target} for target in (_number(deck, "Title flow"), _number(deck, "Title ting"), None)]
    assert links == [{place: target} | jump for target, jump in zip((pdf(FIRST), None, pdf(SECOND)), slide, strict=True)]  # the second has no PDF
    assert note in _texts(_slide(deck, CONTENTS))


@pytest.mark.parametrize(
    ("rows", "sizes"),
    [("C" * 19, [9, 10]), ("C" + "s" * 8 + "C" + "s" * 10, [9, 11]), ("C" + "s" * 21, [11, 11])],
    ids=["no-leftover-row", "before-the-near-cluster", "inside-a-long-cluster"],
)
def test_the_topics_spread_evenly_and_a_cluster_is_never_parted_from_its_first_sub_theme(rows: str, sizes: list[int]) -> None:
    topics = [slides._Row(kind, [texts.Text(kind, slides._TOPIC, bold=kind == "C")], slides._TOPIC_ROW) for kind in rows]  # a slide holds 18
    assert [len(page) for page in slides._spread([("topic", "Thema", slides._WIDTH)], topics)] == sizes


@pytest.mark.parametrize(
    ("language", "title", "meanings", "rows"),
    [
        (
            "de",
            "Legende",
            ("representation: fixed by the model", "training"),
            [
                ["Kürzel", "Bedeutung", "Erklärung"],
                ["Kriterien \N{EN DASH} oben rechts auf den Folien einer Arbeit"],
                ["R", "representation", "Fixed by the model"],
                ["T", "training", ""],
            ],
        ),
        (
            "en",
            "Legend",
            ("representation", "training"),
            [["Code", "Meaning"], ["Kriterien \N{EN DASH} at the top right of a work's slides"], ["R", "representation"], ["T", "training"]],
        ),
    ],
    ids=["explained", "names-alone"],
)
def test_the_legend_explains_the_strips_codes_and_goes_with_the_last_detail_slide(
    project: Path, language: str, title: str, meanings: tuple[str, str], rows: list[list[str]]
) -> None:
    criteria = {**SETTINGS["matrices"][1], "codes": [{"code": code, "meaning": meaning} for code, meaning in zip("RT", meanings, strict=True)]}
    settings = SETTINGS | {"language": language, "matrices": [criteria]}
    store.write_record(project / "records" / "project.yaml", schema.ProjectSettings.model_validate(settings))
    assert _rows(_deck(project), title) == rows  # the first matrix with columns, a row per code
    for key in (FIRST, OTHER):  # no work keeps slide texts
        work = store.load_project(project).works[key]
        store.write_record(project / "records" / "works" / f"{key}.yaml", work.model_copy(update={"slide": None}))
    (paths.pdfs(project) / "01_Rauschen" / f"{FIRST}.pdf").unlink()  # filed there by the first build
    summary, out = _build(project)
    deck = Presentation(str(out))
    assert summary.detailed == 0
    assert _titles(deck)[3:] == [K1, K2, *V]
    assert not [text for text in _texts(deck.slides[1]) if text.startswith("In ")]  # no cell opens anything, so no line says so


def test_a_project_without_tiers_and_clusters_is_one_chapter_without_topics_and_without_the_tier_column(project: Path) -> None:
    _present(project, slide_columns=["citation", "method", "mechanism", "tier"])
    _classify(project, FILLERS[0], tier=None)
    deck = _deck(project)
    assert _rows(deck, "Ohne Stufe")[-1][-1] == "fehlt"  # in a project with tiers a missing tier stays marked
    tiered = _table(deck, K1)
    for key in store.load_project(project).works:
        _classify(project, key, tier=None, cluster=None)
    loaded = store.load_project(project)
    first = loaded.works[FIRST].model_copy(update={"matrix": schema.WorkMatrix()})  # its codes go with the matrix
    store.write_record(project / "records" / "works" / f"{FIRST}.yaml", first)
    store.write_record(project / "records" / "project.yaml", loaded.settings.model_copy(update={"tiers": [], "matrices": []}))
    deck = _deck(project)
    chapter = [f"Arbeiten ({page}/2)" for page in (1, 2)]
    assert _titles(deck)[:4] == ["", *chapter, "Title flow"]  # no contents, topics or legend
    assert [_target(deck, _shape(_slide(deck, title), "Literaturübersicht")) for title in chapter] == [None, None]
    notes = [[text for text in _texts(_slide(deck, title)) if text.startswith("In ")] for title in chapter]
    assert notes == [[], ["In den Tabellen öffnet «Zitation» das PDF und «Methode» die Detailfolie."]]  # under the first overview table
    assert _target(deck, _run(_table(deck, chapter[0]), 3, 1)) == _number(deck, "Title flow")
    assert _listed(deck, chapter[0])[:4] == ["Ohne Cluster", "Lee (2021)", "Smith (2020)", "Kim (2019)"]
    plain = _table(deck, chapter[0])
    heads = [[cell.text for cell in shown.rows[0].cells] for shown in (tiered, plain)]
    assert heads == [["Zitation", "Methode", "Beschreibung", "Stufe"], ["Zitation", "Methode", "Beschreibung"]]
    widths = [sum(column.width for column in shown.columns) for shown in (tiered, plain)]
    assert abs(widths[0] - widths[1]) <= len(tiered.columns)  # Cm() truncates each column to whole EMU


def test_a_project_with_clusters_and_without_tiers_opens_with_the_topics_which_carry_the_line_on_the_links(project: Path) -> None:
    for key in store.load_project(project).works:
        _classify(project, key, tier=None)
    settings = store.load_project(project).settings
    store.write_record(project / "records" / "project.yaml", settings.model_copy(update={"tiers": []}))
    deck = _deck(project)
    chapter = [f"Arbeiten ({page}/2)" for page in (1, 2)]
    assert _titles(deck) == ["", "Themen", LEGEND, *chapter, "Title flow", *FIGURES, "Title ting"]
    assert _rows(deck, "Themen") == [["Thema", "Arbeiten"], ["1 Rauschen", "12"], ["2 Transport", "1"]]
    assert [_target(deck, _run(_table(deck, "Themen"), row, 1)) for row in (1, 2)] == [4, 5]  # where each section starts
    headers = [_target(deck, _shape(_slide(deck, title), "Literaturübersicht")) for title in ("Themen", LEGEND, *chapter)]
    assert headers == [None, 2, 2, 2]  # up to the topics, which do not link to themselves
    assert [title for title in _titles(deck) if any(text.startswith("In ") for text in _texts(_slide(deck, title)))] == ["Themen"]
    detail = _slide(deck, "Title flow")
    assert _target(deck, _shape(detail, "1 Rauschen \N{EN DASH} Smith (2020)")) == 4
    assert _target(deck, _run(_table(deck, chapter[0]), 3, 1)) == _number(deck, "Title flow")


def test_a_crop_too_small_for_the_taller_area_stays_and_is_drawn_at_max_upscale(project: Path) -> None:
    _figures(project, schema.SlideFigure(page=5, caption=CAPTIONS[4][:-1]))
    summary, out = _build(project)
    assert summary.refused == ()  # checked against the area above a footer, as on a slide with one
    (picture,) = _pictures(_slide(Presentation(str(out)), "Title flow \N{MIDDLE DOT} Abbildung"))
    height = picture.image.size[1]
    room = slides._pixels((0, 0, 1, slides._FIGURES[3] - slides._CAPTION))[1]
    assert room > evidence.figures.MAX_UPSCALE * height  # the taller area alone would refuse it
    assert Emu(picture.height).cm == pytest.approx(evidence.figures.MAX_UPSCALE * height / slides._DISPLAY_DPI * 2.54)  # grown to the limit


def test_a_stored_region_decides_the_picture_and_a_quote_from_inside_a_caption_is_shown_as_quoted(project: Path) -> None:
    region = (0.08, 0.25, 0.7, 0.43)  # the small drawing with its caption, which the search leaves out
    inside = "small drawing of the generated sample at rest"  # no caption lead, so the page gives no caption block
    _figures(project, schema.SlideFigure(page=5, caption=inside, region=region))
    summary, out = _build(project)
    assert summary.refused == ()
    slide = _slide(Presentation(str(out)), "Title flow \N{MIDDLE DOT} Abbildung")
    assert f"S. 5: {inside}" in _texts(slide)
    (picture,) = _pictures(slide)
    pdf = pdfs.pdf_files(project)[f"{FIRST}.pdf"]
    requests = [evidence.figures.FigureRequest(5, CAPTIONS[4][:-1], stated) for stated in (region, None)]
    stated, searched = evidence.figures.resolve_figures(pdf, evidence.text.read_page_texts(pdf), requests, display=slides.DISPLAY_BOX)
    assert picture.image.blob == stated.image != searched.image


def test_chosen_slide_columns_show_area_contribution_and_year_and_the_mechanism_takes_the_rest(project: Path) -> None:
    _classify(project, FIRST, area="Diffusion models", contribution="procedure")
    _present(project, slide_columns=["citation", "area", "contribution", "year", "mechanism"])
    deck = _deck(project)
    assert _rows(deck, K1) == [
        ["Zitation", "Bereich", "Beitragsart", "Jahr", "Beschreibung"],
        ["1 Rauschen"],
        ["Smith (2020)", "Diffusion models", "Verfahren", "2020", ""],
        ["2 Transport"],
        ["Kim (2019)", "", "", "2019", ""],  # an empty value stays empty, unmarked
    ]
    table = _table(deck, K1)
    widths = [Emu(column.width).cm for column in table.columns]
    assert widths == pytest.approx([6.0, 4.5, 4.0, 2.0, 14.08], abs=0.001)


def test_slide_columns_without_mechanism_are_scaled_to_the_content_width(project: Path) -> None:
    _present(project, slide_columns=["citation", "method", "year"])
    widths = [Emu(column.width).cm for column in _table(_deck(project), K1).columns]
    assert widths == pytest.approx([6.0 * 30.58 / 14.5, 6.5 * 30.58 / 14.5, 2.0 * 30.58 / 14.5], abs=0.001)


def test_text_shrinks_to_its_floor_then_is_cut_keeping_its_status_word(project: Path) -> None:
    short = texts.Text("A short field.", 16, 10)
    longer = texts.Text("word " * 30, 16, 10)
    endless = texts.Text("word " * 300, 16, 10, suffix=" [ungeprüft]")
    assert texts.fit(short, 14, 3.5) == (16, "A short field.", False)
    size, shown, cut = texts.fit(longer, 14, 2)
    assert (10 <= size < 16, shown, cut) == (True, longer.text, False)
    size, shown, cut = texts.fit(endless, 14, 2)
    assert (size, cut) == (10, True)
    assert shown.endswith("\N{HORIZONTAL ELLIPSIS} [ungeprüft]")
    size, _, cut = texts.fit(slides._title("a long title of an applied paper " * 4), slides._WIDTH, slides._TITLE[1])
    assert (size, cut) == (24, False)  # two lines of a title keep its size
    summary, _ = _build(project)
    assert f"{OTHER}: scope" in summary.cut


def test_the_lines_of_a_drawing_text_break_after_spaces_and_hyphens_across_its_parts() -> None:
    width = texts.advance("nutzt Netz", 10) * 1.1  # room for these two words
    parts = [texts.Text("nutzt", 10, bold=True), texts.Text(" Netz", 10)]
    assert texts.line_count(parts, width) == 1
    assert texts.line_count([*parts, texts.Text(" "), texts.Text("(S. 2)", 10)], width) == 2
    assert texts.line_count([texts.Text("Navier-Stokes-Daten", 10)], width) == 3
    assert texts.line_count([texts.Text("W" * 30, 10)], width) > 3  # one word longer than a line


def test_the_overview_shows_method_with_short_name_or_nothing_and_the_first_sentence_of_the_description(project: Path) -> None:
    works = store.load_project(project).works
    described = works[FIRST].display.model_copy(update={"description": "Couples two graph networks. It then predicts noise! Fast?"})
    store.write_record(project / "records" / "works" / f"{FIRST}.yaml", works[FIRST].model_copy(update={"display": described}))
    _classify(project, SECOND, tier="K1", method_short="Method orks")  # equal to the method
    _classify(project, FILLERS[0], tier="K1", method_short="Work")  # inside it
    _classify(project, FILLERS[1], tier="K1", method=None, method_short=None)  # no method of its own, so nothing is missing
    rows = [row[1:] for row in _rows(_deck(project), K1)[2:6]]
    flow = ["Method flow \N{MIDDLE DOT} A one-line mechanism", "Couples two graph networks."]
    assert rows == [["Method orks", ""], flow, ["Method Work", ""], ["", ""]]


def test_a_slide_takes_fewer_rows_when_they_grow(project: Path) -> None:
    for work in store.load_project(project).works.values():  # a first sentence of several lines makes every row taller
        long = work.display.model_copy(update={"description": FILLER * 3 + "end."})
        store.write_record(project / "records" / "works" / f"{work.key}.yaml", work.model_copy(update={"display": long}))
    deck = _deck(project)
    chapter = [title for title in _titles(deck) if title.startswith("V")]
    assert [len(_listed(deck, title)) - 1 for title in chapter] == [4, 4, 2]  # works below each slide's section row


def test_a_dark_deck_without_template_has_a_dark_master_background_a_line_above_the_footer_and_light_ink(project: Path) -> None:
    deck = Presentation(str(_build(project, dark=True)[1]))
    assert str(deck.slide_master.background.fill.fore_color.rgb) == "303030"
    assert all(slide.follow_master_background for slide in deck.slides)
    (line,) = [shape for shape in deck.slide_master.shapes if not shape.is_placeholder]
    assert (str(line.line.color.rgb), round(line.width.cm, 2)) == ("595959", 30.58)
    texts = _texts(_slide(deck, "Title flow"))
    assert (str(texts["Pixels exchange noise."].font.color.rgb), str(texts["Title flow"].font.color.rgb)) == ("F2F2F2", "D72864")


def _template(path: Path, size: tuple[int, int] = (12_192_000, 6_858_000), *, blank: bool = True) -> Path:
    """Write a template of the slide size with a marked master background, two example slides in a section, a category and custom properties.

    Without `blank` it lacks python-pptx's one layout whose placeholders are only date, footer and slide number. Its path is returned.
    """
    template = Presentation()
    template.slide_width, template.slide_height = Emu(size[0]), Emu(size[1])
    fill = template.slide_master.background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(0x11, 0x22, 0x33)
    for _ in range(2):
        template.slides.add_slide(template.slide_layouts[0]).shapes.title.text = "Example of another project"
    listed = "".join(f'<p14:sldId id="{slide.slide_id}"/>' for slide in template.slides)
    section = f'<p14:section name="Example" id="{{11111111-2222-3333-4444-555555555555}}"><p14:sldIdLst>{listed}</p14:sldIdLst></p14:section>'
    sections = f'<p14:sectionLst xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main">{section}</p14:sectionLst>'
    extension = f'<p:ext uri="{{521415D9-36F7-43E2-AB2F-B90AF26B5E84}}">{sections}</p:ext>'
    template.element.append(parse_xml(f"<p:extLst {nsdecls('p')}>{extension}</p:extLst>"))
    if not blank:
        template.slide_layouts.remove(template.slide_layouts.get_by_name("Blank"))
    template.core_properties.category = "Template category"
    package = template.part.package
    custom = Part(PackURI("/docProps/custom.xml"), CONTENT_TYPE.OFC_CUSTOM_PROPERTIES, package, CUSTOM)
    package.relate_to(custom, RELATIONSHIP_TYPE.CUSTOM_PROPERTIES)
    template.part.relate_to(Part(PackURI("/customXml/item1.xml"), CONTENT_TYPE.XML, package, CUSTOM), RELATIONSHIP_TYPE.CUSTOM_XML)
    template.save(str(path))
    return path


@pytest.mark.parametrize("dark", [False, True], ids=["light-built-in", "dark-template"])
def test_the_file_holds_nothing_powerpoint_repairs_and_links_in_the_ink(project: Path, *, dark: bool) -> None:
    _, out = _build(project, dark=dark, template=_template(project.parent / "template.pptx") if dark else None)
    with zipfile.ZipFile(out) as archive:
        parts = {name: etree.fromstring(archive.read(name)) for name in archive.namelist() if name.endswith(".xml")}
    bodies = [body for name, part in parts.items() if name.startswith("ppt/slides/") for body in part.iterfind(".//{*}tc/{*}txBody/{*}bodyPr")]
    assert bodies
    assert not [body for body in bodies if body.attrib or len(body)]
    core = {etree.QName(element).localname: element.text for element in parts["docProps/core.xml"]}
    fixed = "2000-01-01T00:00:00Z"
    assert core == {"title": "Demo Literature", "created": fixed, "modified": fixed, "revision": "1"}
    presentation = parts["ppt/presentation.xml"]
    assert dict(presentation.find("{*}sldSz").attrib) == {"cx": "12192000", "cy": "6858000"}
    assert not list(presentation.iter("{*}sectionLst"))  # it would list the template's slides
    links = [colour.get("val") for name in ("hlink", "folHlink") for colour in parts["ppt/theme/theme1.xml"].iterfind(f".//{{*}}{name}/*")]
    assert links == ["F2F2F2" if dark else "191919"] * 2
    for slide in Presentation(str(out)).slides:
        assert slide.part not in [rel.target_part for rel in slide.part.rels.values() if not rel.is_external]


def test_a_deck_on_a_template_drops_its_slides_and_metadata_and_keeps_its_master(project: Path) -> None:
    template = _template(project.parent / "template.pptx")
    summary, out = _build(project, template=template, dark=True)
    deck = Presentation(str(out))
    assert summary.slides == len(deck.slides) == 12  # as without template
    assert str(deck.slide_master.background.fill.fore_color.rgb) == "112233"
    assert len(deck.slide_master.shapes) == len(Presentation(str(template)).slide_master.shapes)  # no line of the built-in design
    assert all(slide.follow_master_background and slide.slide_layout.name == "Blank" for slide in deck.slides)
    assert not any("Example" in shape.text_frame.text for slide in deck.slides for shape in slide.shapes if shape.has_text_frame)
    with zipfile.ZipFile(out) as archive:
        assert len([name for name in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)]) == 12
        assert not [name for name in archive.namelist() if name == "docProps/custom.xml" or name.startswith("customXml/")]


def test_a_deck_on_a_template_fills_its_footer_placeholders_where_the_built_in_design_draws_boxes(project: Path) -> None:
    deck = Presentation(str(_build(project, template=_template(project.parent / "template.pptx"))[1]))
    detail = _slide(deck, "Title flow")
    footers = {shape.placeholder_format.type: shape for shape in detail.placeholders}
    texts = {PP_PLACEHOLDER.DATE: "10. Dezember 2026", PP_PLACEHOLDER.FOOTER: "Demo Literature", PP_PLACEHOLDER.SLIDE_NUMBER: "6"}
    assert {kind: shape.text_frame.text for kind, shape in footers.items()} == texts
    assert footers[PP_PLACEHOLDER.SLIDE_NUMBER]._element.xpath(".//a:fld/@type") == ["slidenum"]  # a field, numbered by the viewer
    assert _target(deck, footers[PP_PLACEHOLDER.FOOTER]) == 1
    assert not [shape for shape in detail.shapes if not shape.is_placeholder and Emu(shape.top).cm > 17]  # no drawn footer box
    assert not list(_slide(deck, FIGURES[0]).placeholders)  # a figure slide has no footer
    plain = _slide(Presentation(str(_build(project, "plain.pptx")[1])), "Title flow")
    assert not list(plain.placeholders)
    assert {"Demo Literature", "10. Dezember 2026", "6"} <= {shape.text_frame.text for shape in plain.shapes if Emu(shape.top).cm > 17}


def test_a_long_project_title_shrinks_and_is_cut_to_the_footer_placeholder_of_a_template(project: Path) -> None:
    long = store.load_project(project).settings.model_copy(update={"title": " ".join(["Invented literature"] * 9)})
    store.write_record(project / "records" / "project.yaml", long)
    summary, out = _build(project, template=_template(project.parent / "template.pptx"))
    placeholders = _slide(Presentation(str(out)), "Title flow").placeholders
    (footer,) = [shape for shape in placeholders if shape.placeholder_format.type == PP_PLACEHOLDER.FOOTER]
    (run,) = footer.text_frame.paragraphs[0].runs
    assert (run.text.endswith("\N{HORIZONTAL ELLIPSIS}"), run.font.size.pt, "footer" in summary.cut) == (True, 9, True)


def test_a_template_of_another_slide_size_is_refused(project: Path) -> None:
    with pytest.raises(ValueError, match=r"slide template .* has slides of 25\.40 x 19\.05 cm"):
        _build(project, template=_template(project.parent / "four-three.pptx", (9_144_000, 6_858_000)))


def test_a_template_without_a_blank_layout_is_refused(project: Path) -> None:
    with pytest.raises(ValueError, match=r"slide template .* has no blank layout"):
        _build(project, template=_template(project.parent / "no-blank.pptx", blank=False))


def test_every_picture_has_rounded_corners_of_a_quarter_centimetre(project: Path) -> None:
    deck = _deck(project)
    pictures = [picture for title in FIGURES for picture in _pictures(_slide(deck, title))]
    assert len(pictures) == 4
    for picture in pictures:
        assert picture.auto_shape_type == MSO_SHAPE.ROUNDED_RECTANGLE
        (guide,) = picture._element.spPr.prstGeom.gd_lst
        radius = int(guide.fmla.removeprefix("val ")) / 100_000 * min(Emu(picture.width).cm, Emu(picture.height).cm)
        assert radius == pytest.approx(0.25, abs=0.001)


def test_the_same_project_gives_the_same_bytes(project: Path) -> None:
    _, first = _build(project, "first.pptx")
    _, second = _build(project, "second.pptx")
    assert first.read_bytes() == second.read_bytes()
