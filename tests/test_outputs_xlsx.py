"""Tests of the workbook output: what each sheet holds and in which order, the outline, the matrix tints, the marking and the writing.

Responsibilities:
  - Build one small synthetic project (two works, three implementations, a block in two method groups, a group without a guiding
    question, Alpha identified from OpenAlex with its implementation I1 verified) and read the built workbook back with
    openpyxl; single tests first edit one work or taxonomy file of their own copy, and `_enrich` adds a third work,
    method families, a matrix and relations
  - Check the works sheet: its columns by default and by the chosen `xlsx_columns`, a column without a value left out, its
    links and counts, the numbered theme and sub-theme columns, a PDF link through its folder below `pdfs/`, the key's
    address without a DOI and the PDF version column of a preprint
  - Walk every link of a workbook: every sheet's citation of a filed PDF reaches the file (the label alone for a record
    without its file) and its key with a DOI carries it, a web link is a percent-encoded http(s) address
  - Check the matrix sheets: the works that show something, the pale fill of a coloured code and of joined codes, the
    columns kept in view and the sheet names under Excel's rules (a label beyond 31 characters cut back to its last
    whole word, a long single word at 31, a repeated name numbered)
  - Check the outlines by method and builds on: groups by size, a work under each of its families, a work once per target
    in its strongest role, the levels, hidden rows and collapsed group rows, a project without families or without methods
  - Check the outline of the implementations: questions and blocks in taxonomy order with every group of a block, an
    implementation under each of its blocks and counted once per question, one without a block under the last heading
  - Check the column widths (short, explaining and outlying texts, a header longer than its cells) and the stored height
    of a hidden row
  - Check the legend, also that it names no tier in a project without tiers, that a sheet without rows is left
    out, that an excluded work leaves every sheet, the aspects' name in the headers and the headers in German, and that
    the legend ends with the origin sentence only after a search
  - Check the marking of what is not verified, no mark on the title of a work not found, the summary's counts, no fill but the tints,
    texts that look like a formula or an error value staying strings, XML-invalid characters dropped from texts and link
    targets, the refusal of a text beyond the cell limit, and equal bytes and fixed document times from two builds a day
    apart
  - Check that a process temporary folder (TMPDIR) inside another project refuses the build before anything is written
    there

Design principles:
  - The project folder is written by `write_record` from validated dictionaries, so the build reads what the store loads
  - A sheet is read by its headers (`_table`), so a test names the columns it checks

This module does NOT:
  - Test the project store, the record schema, the order of the works (test_project_sorting) or the lock and publication
    of a build (test_outputs_build)
"""

import hashlib
import tempfile
import time
from collections.abc import Callable
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import pytest
from openpyxl import load_workbook
from openpyxl.cell.cell import Cell
from openpyxl.workbook.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet
from pydantic import BaseModel

from literature_evidence_map.common import common_locks as locks
from literature_evidence_map.common import common_paths as paths
from literature_evidence_map.outputs import outputs_xlsx as xlsx
from literature_evidence_map.project import project_pdfs as pdfs
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

ALPHA, BETA, GAMMA = "2020_Alpha_Network", "2021_Beta_Method", "2022_Gamma_Study"
SOURCE = {"artifact": "pdf", "ref": "p4"}
VERIFIED = {"page": 4, "place": "Section 3", "quote": "The model conserves mass.", "status": "verified", "source": SOURCE}
NEEDS_REVIEW = {"quote": "A quote that is similar.", "status": "needs_review", "source": SOURCE}
UNVERIFIED = {"status": "unverified", "source": {"artifact": "agent", "ref": "store"}}
SETTINGS: dict[str, Any] = {
    "schema_version": 3,
    "title": "Demo project",
    "language": "en",
    "outputs": ["xlsx"],
    "search_allowed": False,
    "edge_type_weights": {"cites": 1, "compares": 2, "uses": 2, "extends": 3, "hierarchy": 3, "block": 2, "describes": 2, "refers": 1},
    "tiers": [{"key": "core", "label": "Core", "description": "Core works", "core": True}],
}
TAXONOMY: dict[str, tuple[type[BaseModel], list[dict[str, Any]]]] = {
    "guiding_questions": (
        schema.GuidingQuestion,
        [
            {"id": "T1", "name": "Question one", "task": "t", "description": "d"},
            {"id": "T2", "name": "Question two", "task": "t2", "description": "d"},
        ],
    ),
    "topic_clusters": (schema.TopicCluster, [{"key": "c1", "label": "Cluster 1", "short": "C1"}]),
    "method_groups": (
        schema.MethodGroup,
        [
            {"id": "M1", "name": "G1", "description": "d", "guides": ["T1"], "members": ["A1", "A2"], "children": []},
            {"id": "M2", "name": "G2", "description": "d", "guides": ["T1", "T2"], "members": ["A2"], "children": []},
            {"id": "M3", "name": "G3", "description": "d", "guides": [], "members": ["A1"], "children": []},
        ],
    ),
    "building_blocks": (
        schema.BuildingBlock,
        [
            {"id": "A1", "name": "Block one", "description": "d", "hierarchy": []},
            {"id": "A2", "name": "Block two", "description": "d", "hierarchy": []},
        ],
    ),
    "methods": (schema.MethodEntry, []),
    "method_families": (schema.CodeLabel, [{"code": "F1", "label": "Family"}]),
    "aspects": (schema.CodeLabel, [{"code": "P1", "label": "Mass"}, {"code": "P2", "label": "Energy"}]),
    "keywords": (schema.KeywordGroup, [{"group": "Data", "terms": ["grid"]}]),
}
PALE = {"R": "B8BDC2", "B": "FAF8DC"}  # 30 % of the codes' colours, the rest white
MATRIX: dict[str, Any] = {
    "key": "quantities",
    "label": "Quantities",
    # "year" is also the key of a fixed column
    "columns": [{"key": "mass", "label": "Mass"}, {"key": "year", "label": "Energy"}, {"key": "water", "label": "Water"}],
    "codes": [
        {"code": "R", "meaning": "Represented", "colour": {"light": "#112233", "dark": "#ffffff"}},
        {"code": "B", "meaning": "Balanced", "colour": {"light": "#f0e68c", "dark": "#ffffff"}},
        {"code": "?", "meaning": "Open"},
    ],
}


def _pdf(page_texts: tuple[str, ...]) -> bytes:
    """Build a PDF with one Helvetica line per page (the builder of test_evidence_text)."""
    count = len(page_texts)
    kids = " ".join(f"{3 + i} 0 R" for i in range(count))
    font = "<< /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >>"
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", f"<< /Type /Pages /Kids [{kids}] /Count {count} >>".encode()]
    objects.extend(
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 600 300] /Contents {3 + count + i} 0 R /Resources {font} >>".encode() for i in range(count)
    )
    for content in page_texts:
        stream = f"BT /F1 10 Tf 20 150 Td ({content}) Tj ET".encode()
        objects.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
    body = b"%PDF-1.4\n"
    offsets = []
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(body))
        body += b"%d 0 obj\n" % number + obj + b"\nendobj\n"
    xref = len(body)
    body += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    body += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    return body + b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)


_PDF = _pdf(("Alpha",))


def _implementation(legacy_id: str, name: str, question: str, how: dict[str, Any], blocks: list[str], **fields: object) -> dict[str, Any]:
    return {
        "legacy_id": legacy_id,
        "name": name,
        "question": question,
        "task": "Discretise",
        "how": {"text": f"How {legacy_id}.", "locator": how},
        "assignments": [{"block": block, "question": {"A1": "T1", "A2": "T2"}[block]} for block in blocks],
        **fields,
    }


def _work(key: str, label: str, implementations: list[dict[str, Any]], **fields: object) -> dict[str, Any]:
    return {
        "key": key,
        "legacy_id": key[:4],
        "metadata": {"title": f"Title {label}", "citation_label": label, "year": int(key[:4])},
        "classification": {"tier": "core", "core": True, "cluster": "c1", "method": "grid"},
        "display": {"title": f"Title {label}"},
        "implementations": implementations,
        **fields,
    }


def _write_taxonomy(folder: Path, name: str, entries: list[dict[str, Any]]) -> None:
    """Write a taxonomy file of the project folder from entries validated by its model."""
    store.write_record(folder / "records" / "taxonomy" / f"{name}.yaml", [TAXONOMY[name][0].model_validate(entry) for entry in entries])


def _write_settings(folder: Path, **fields: object) -> None:
    """Write the project settings, the given fields over the synthetic ones."""
    store.write_record(folder / "records" / "project.yaml", schema.ProjectSettings.model_validate({**SETTINGS, **fields}))


def _write_project(folder: Path, language: str = "en", second_name: str = "Impl two") -> Path:
    """Write the project folder and file Alpha's PDF."""
    for name in ("records/taxonomy", "records/works", "records/resources", f"{folder.name}/pdfs"):
        (folder / name).mkdir(parents=True)
    (paths.pdfs(folder) / f"{ALPHA}.pdf").write_bytes(_PDF)
    _write_settings(folder, language=language)
    _exclude(folder)
    for name, (_, entries) in TAXONOMY.items():
        _write_taxonomy(folder, name, entries)
    alpha = _work(
        ALPHA,
        "Alpha 2020",
        [
            _implementation("I1", "Impl one", "Question one", VERIFIED, ["A1", "A2"], aspects=["P1"]),
            _implementation("I2", second_name, "Free text", UNVERIFIED, ["A1"], transfer={"text": "Transfers.", "locator": UNVERIFIED}),
        ],
        claims={"result": {"text": "It works.", "locator": UNVERIFIED}},
        links={
            "code": [{"label": "Repo", "url": "https://example.org/code"}, {"label": "Training", "url": "https://example.org/train"}],
            "weights": [{"label": "Weights", "url": "https://example.org/weights"}],
        },
    )
    alpha["metadata"].update(doi="10.1000/x", pdf={"name": f"{ALPHA}.pdf", "sha256": hashlib.sha256(_PDF).hexdigest()})
    alpha["metadata"]["identified_from"] = {"artifact": "openalex", "ref": "W1"}
    beta = _work(BETA, "Beta 2021", [_implementation("I3", "Impl three", "Question two", NEEDS_REVIEW, ["A2"], aspects=["P1", "P2"])])
    for key, data in ((ALPHA, alpha), (BETA, beta)):
        store.write_record(folder / "records" / "works" / f"{key}.yaml", schema.Work.model_validate(data))
    return folder


def _edit_work(folder: Path, key: str, edit: Callable[[dict[str, Any]], object]) -> None:
    """Apply an edit to the stored data of a work and write the work back through validation."""
    path = folder / "records" / "works" / f"{key}.yaml"
    data = schema.Work.model_validate(store.read_yaml(path)).model_dump(mode="json")  # with the sections the file leaves out
    edit(data)
    store.write_record(path, schema.Work.model_validate(data))


def _exclude(folder: Path, *keys: str) -> None:
    """Record the exclusions of a project as `store` does, none without a key."""
    store.write_record(folder / "records" / "exclusions.yaml", [schema.Exclusion(id=key, reason="off topic") for key in keys])


def _relation(number: int, role: str, target: str, locator: dict[str, Any] = VERIFIED) -> dict[str, Any]:
    return {"id": f"r{number}", "role": role, "target": target, "detail": f"Detail {role}.", "citing": locator}


def _enrich(folder: Path, **settings: object) -> Path:
    """Add a second tier and family, a matrix, relations and Gamma, a work without method, families and implementations.

    Alpha has the family F1 from its tags, Beta F2 from its tags and F1 from its method. Beta uses and extends Alpha,
    Gamma uses Alpha and adopts from Beta.
    """
    tiers = [*SETTINGS["tiers"], {"key": "side", "label": "Side", "description": "Side works", "core": False}]
    _write_settings(folder, **{"tiers": tiers, "matrices": [MATRIX], **settings})
    _write_taxonomy(folder, "method_families", [{"code": "F1", "label": "Family"}, {"code": "F2", "label": "Other"}])
    _write_taxonomy(folder, "methods", [{"name": "grid", "description": "d", "family": "F1"}])
    gamma = _work(GAMMA, "Gamma 2022", [], relations=[_relation(1, "uses", ALPHA), _relation(2, "adopts", BETA, UNVERIFIED)])
    gamma |= {"classification": {"tier": "side", "core": False}, "matrix": {"cells": {"mass": "?"}}}
    store.write_record(folder / "records" / "works" / f"{GAMMA}.yaml", schema.Work.model_validate(gamma))

    def alpha(work: dict[str, Any]) -> None:
        work["classification"].update(method_tags=["F1"], method_short="GridNet")
        work["display"].update(description="Couples two networks. Then more.")
        work["matrix"].update(cells={"mass": "R", "year": "B+R"}, locators={"mass": VERIFIED, "year": VERIFIED})
        work["matrix"].update(scope={"text": "Closed domain.", "locator": NEEDS_REVIEW})
        work["relations"] = [_relation(1, "compares", BETA)]

    def beta(work: dict[str, Any]) -> None:
        work["classification"].update(method_tags=["F2"])
        work["matrix"].update(cells={"mass": "B", "year": "?"})  # a code without a locator
        work["relations"] = [_relation(1, "uses", ALPHA), _relation(2, "extends", ALPHA)]

    _edit_work(folder, ALPHA, alpha)
    _edit_work(folder, BETA, beta)
    return folder


def _pdf_paths(folder: Path) -> dict[str, str]:
    """Return each file's path below the project's `pdfs/` by its name, as `build` passes it."""
    return {name: path.relative_to(paths.pdfs(folder)).as_posix() for name, path in pdfs.pdf_files(folder).items()}


def _built(folder: Path) -> tuple[xlsx.XlsxSummary, Workbook]:
    """Build the workbook of a project folder and return its summary and the workbook reopened from its bytes."""
    data, summary = xlsx.build_xlsx(store.load_project(folder), _pdf_paths(folder))
    return summary, load_workbook(BytesIO(data))


def _build(folder: Path) -> Workbook:
    """Build the workbook of a project folder and return it reopened."""
    return _built(folder)[1]


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> tuple[xlsx.XlsxSummary, Workbook]:
    """Return the summary and the reopened workbook of the English project."""
    return _built(_write_project(tmp_path_factory.mktemp("built") / "project"))


@pytest.fixture(scope="module")
def rich(tmp_path_factory: pytest.TempPathFactory) -> tuple[xlsx.XlsxSummary, Workbook]:
    """Return the summary and the reopened workbook of the enriched English project."""
    return _built(_enrich(_write_project(tmp_path_factory.mktemp("rich") / "project")))


def _headers(sheet: Worksheet) -> list[Any]:
    return [cell.value for cell in sheet[1]]


def _table(sheet: Worksheet, *headers: str) -> list[tuple[Any, ...]]:
    """Return the rows below the header restricted to the named columns."""
    places = [_headers(sheet).index(header) for header in headers]
    return [tuple(row[place] for place in places) for row in sheet.iter_rows(min_row=2, values_only=True)]


def _cell(sheet: Worksheet, header: str, row: int) -> Cell:
    """Return the cell of the named column in a sheet row (2 is the first below the header)."""
    cell = sheet.cell(row, _headers(sheet).index(header) + 1)
    assert isinstance(cell, Cell)
    return cell


def _marked(cell: Cell) -> bool:
    """Return whether a cell carries the marking, italic grey text."""
    return bool(cell.font.italic) and str(cell.font.color.rgb).endswith("808080")


def _filled(sheet: Worksheet) -> dict[str, str]:
    """Return the fill colour of every filled cell by its coordinate."""
    return {cell.coordinate: str(cell.fill.fgColor.rgb)[-6:] for row in sheet.iter_rows() for cell in row if cell.fill.fill_type is not None}


def test_works_have_a_row_each_with_linked_words_and_counts(built: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    summary, workbook = built
    sheet = workbook["Works"]
    chosen = ["Citation", "Year", "Tier", "Theme", "Method"]  # no sub-themes; area, contribution and limit hold no value
    links = ["Code", "Weights"]
    assert _headers(sheet) == [*chosen, "Result", "Title", *links, "Implementations", "Unchecked statements", "Key"]
    assert summary.rows["Works"] == 2
    assert _table(sheet, *chosen, "Implementations", "Unchecked statements", "Key") == [
        ("Beta 2021", 2021, "core", "1 Cluster 1", "grid", 1, 1, BETA),
        ("Alpha 2020", 2020, "core", "1 Cluster 1", "grid", 2, 3, ALPHA),
    ]
    assert _table(sheet, *links) == [(None, None), ("Code", "Weights")]
    targets = [_cell(sheet, header, 3).hyperlink.target for header in ("Citation", "Key", *links)]
    assert targets == [f"../pdfs/{ALPHA}.pdf", "https://doi.org/10.1000/x", "https://example.org/code", "https://example.org/weights"]
    assert (sheet.auto_filter.ref, sheet.freeze_panes) == ("A1:L3", "B2")


def test_works_name_theme_and_sub_theme_apart_and_link_a_pdf_through_its_folder(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _write_taxonomy(folder, "topic_clusters", [*TAXONOMY["topic_clusters"][1], {"key": "c1a", "label": "Sub one", "short": "S1", "parent": "c1"}])
    _edit_work(folder, ALPHA, lambda work: work["classification"].update(cluster="c1a"))
    pdfs.file_pdfs(folder, store.load_project(folder))
    sheet = _build(folder)["Works"]  # Beta's cluster comes before Alpha's sub-theme
    assert _table(sheet, "Key", "Theme", "Sub-theme") == [(BETA, "1 Cluster 1", None), (ALPHA, "1 Cluster 1", "1.1 Sub one")]
    assert _cell(sheet, "Citation", 3).hyperlink.target == f"../pdfs/01_C1/01.01_S1/{ALPHA}.pdf"


def test_a_key_without_a_doi_opens_the_open_access_address_else_the_openalex_record(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _edit_work(folder, ALPHA, lambda work: work["metadata"].update(doi=None, openalex_id="W1"))
    opened = {"is_oa": True, "url": "https://example.org/open"}
    _edit_work(folder, BETA, lambda work: work["metadata"].update(openalex_id="W2", open_access=opened))
    sheet = _build(folder)["Works"]
    assert [_cell(sheet, "Key", row).hyperlink.target for row in (2, 3)] == ["https://example.org/open", "https://openalex.org/W1"]


def test_the_pdf_version_column_names_the_preprint_of_a_published_work_before_the_unchecked_statements(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _edit_work(folder, ALPHA, lambda work: work["metadata"]["pdf"].update(source="https://arxiv.org/abs/2101.00001v2"))
    sheet = _build(folder)["Works"]  # Alpha's DOI is the published one
    assert _headers(sheet)[-3:] == ["PDF version", "Unchecked statements", "Key"]
    assert _table(sheet, "Key", "PDF version") == [(BETA, None), (ALPHA, "Preprint")]


def test_every_link_reaches_a_filed_pdf_or_is_a_web_address(tmp_path: Path) -> None:
    folder = _enrich(_write_project(tmp_path / "project"))
    filed = paths.pdfs(folder) / "Topic #1" / f"{ALPHA}.pdf"  # a path that needs encoding
    filed.parent.mkdir()
    (paths.pdfs(folder) / f"{ALPHA}.pdf").rename(filed)
    code = [{"label": "Disk", "url": "C:/code"}, {"label": "Repo", "url": "https://example.org/a b?c=1#d%20e"}]
    _edit_work(folder, ALPHA, lambda work: work["links"].update(code=code, weights=[{"label": "Old", "url": "ftp://example.org/w"}]))
    _edit_work(folder, ALPHA, lambda work: work["metadata"].update(doi="10.1000/(a)1<b>#c"))
    _edit_work(folder, BETA, lambda work: work["metadata"].update(pdf={"name": f"{BETA}.pdf"}))  # a record without its file
    workbook = _build(folder)
    cells = [(sheet.title, cell) for sheet in workbook for row in sheet.iter_rows() for cell in row]
    linked = [(title, cell.value, str(cell.hyperlink.target)) for title, cell in cells if cell.hyperlink]
    local = [link for link in linked if link[2].startswith("../")]
    shown = {"Works", "Quantities", "By method", "Implementations"}  # the sheets with a row of Alpha
    assert {link[:2] for link in local} == {(title, "Alpha 2020") for title in shown}
    assert {title for title, value, _ in linked if value == ALPHA} == shown
    assert {(paths.outputs(folder) / unquote(target)).resolve() for _, _, target in local} == {filed.resolve()}
    web = {"https://doi.org/10.1000/%28a%291%3Cb%3E%23c", "https://example.org/a%20b?c=1#d%20e"}
    assert {target for _, _, target in linked if not target.startswith("../")} == web
    assert _table(workbook["Works"], "Weights")[1] == ("Weights",)  # the word stays without a link


def test_works_follow_the_chosen_columns(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _edit_work(folder, ALPHA, lambda work: work["classification"].update(contribution="procedure"))
    _edit_work(folder, ALPHA, lambda work: work["display"].update(description="Couples two networks. Then more."))
    _write_settings(folder, presentation={"xlsx_columns": ["contribution", "cluster", "citation", "mechanism"]})
    sheet = _build(folder)["Works"]
    assert _headers(sheet)[:6] == ["Contribution", "Theme", "Citation", "Description", "Result", "Title"]
    assert _table(sheet, "Contribution", "Description") == [(None, None), ("Procedure", "Couples two networks.")]


@pytest.mark.parametrize(("locator", "count"), [(NEEDS_REVIEW, 4), (VERIFIED, 3)])
def test_works_count_a_matrix_scope_unless_it_is_verified(tmp_path: Path, locator: dict[str, Any], count: int) -> None:
    folder = _write_project(tmp_path / "project")
    _edit_work(folder, ALPHA, lambda work: work["matrix"].update(scope={"text": "Scope.", "locator": locator}))
    assert _table(_build(folder)["Works"], "Unchecked statements")[1] == (count,)  # I2 how and transfer, the claim and a scope not verified


def test_a_matrix_lists_the_works_that_show_something_in_it(rich: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    summary, workbook = rich
    sheet = workbook["Quantities"]
    assert _headers(sheet) == ["Citation", "Year", "Tier", "Method", "Mass", "Energy", "Scope", "Key"]  # no value for water
    assert _table(sheet, "Key", "Year", "Mass", "Energy", "Scope") == [  # Gamma's lone "?" shows nothing
        (BETA, 2021, "B", "?", None),
        (ALPHA, 2020, "R", "B+R", "Closed domain."),
    ]
    assert summary.rows["Quantities"] == 2
    assert (sheet.auto_filter.ref, sheet.freeze_panes) == ("A1:H3", "E2")
    assert _marked(_cell(sheet, "Scope", 3))


def test_a_matrix_cell_has_a_pale_tone_of_its_first_coloured_code(rich: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    sheet = rich[1]["Quantities"]
    confirmed, unconfirmed, joined = _cell(sheet, "Mass", 3), _cell(sheet, "Mass", 2), _cell(sheet, "Energy", 3)  # R, B and B+R
    tones = {confirmed.coordinate: PALE["R"], unconfirmed.coordinate: PALE["B"], joined.coordinate: PALE["B"]}
    assert _filled(sheet) == tones  # not the colourless code
    assert [str(cell.font.color.rgb)[-6:] for cell in (confirmed, unconfirmed)] == ["000000", "000000"]
    assert [bool(cell.font.italic) for cell in (confirmed, unconfirmed)] == [False, True]
    assert confirmed.alignment.horizontal == "center"


def test_matrix_sheets_are_named_by_their_label_under_excels_rules(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    labels = ["Legend", "mass: a/b", "Mass a b", "'" + "x" * 40, "x" * 40, "?"]
    codes = [{"code": "R", "meaning": "Represented"}]
    columns = [{"key": f"c{number}", "label": "Column"} for number in range(len(labels))]
    specs = [{"key": f"m{n}", "label": label, "columns": [columns[n]], "codes": codes} for n, label in enumerate(labels)]
    _write_settings(folder, matrices=[*specs, {"key": "none", "label": "Empty", "columns": [{"key": "never", "label": "Never"}]}])
    _edit_work(folder, ALPHA, lambda work: work["matrix"].update(cells={column["key"]: "R" for column in columns}))
    expected = ["Legend (2)", "mass a b", "Mass a b (2)", "x" * 31, "x" * 27 + " (2)", "Matrix"]
    assert _build(folder).sheetnames == ["Works", *expected, "By method", "Implementations", "Legend"]  # none for the empty matrix


def test_a_long_sheet_name_is_cut_back_to_its_last_whole_word_and_a_long_word_at_the_limit() -> None:
    taken: set[str] = set()
    label = "Alpha beta gamma delta epsilonic zeta"  # the 31st character falls inside "epsilonic"
    assert xlsx._sheet_name(label, taken) == "Alpha beta gamma delta"
    assert xlsx._sheet_name(label, taken) == "Alpha beta gamma delta (2)"  # a repeated name gets its number, still cut to 31
    assert xlsx._sheet_name("y" * 40, taken) == "y" * 31  # a single word has no word to go back to
    assert xlsx._sheet_name("Alpha beta gamma delta epsilons zeta", taken) == "Alpha beta gamma delta epsilons"  # a cut at a word end stays


def _outline(sheet: Worksheet) -> list[tuple[Any, int, bool, bool]]:
    """Return per row its first cell, its outline level, whether it is hidden and whether its group is collapsed."""
    dimensions = sheet.row_dimensions
    return [
        (sheet.cell(row, 1).value, dimensions[row].outlineLevel, bool(dimensions[row].hidden), bool(dimensions[row].collapsed))
        for row in range(2, sheet.max_row + 1)
    ]


def test_by_method_groups_the_works_by_family_and_method_and_opens_collapsed(rich: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    summary, workbook = rich
    sheet = workbook["By method"]
    assert _headers(sheet) == ["Citation", "Year", "Tier", "Term", "Description", "Result", "Key"]
    assert _outline(sheet) == [
        ("F1 \N{MIDDLE DOT} Family \N{MIDDLE DOT} 2 works", 0, False, True),
        ("grid \N{MIDDLE DOT} 2 works", 1, True, True),
        ("Beta 2021", 2, True, False),  # the newest first
        ("Alpha 2020", 2, True, False),
        ("(no family) \N{MIDDLE DOT} 1 work", 0, False, True),
        ("(no method) \N{MIDDLE DOT} 1 work", 1, True, True),
        ("Gamma 2022", 2, True, False),
        ("F2 \N{MIDDLE DOT} Other \N{MIDDLE DOT} 1 work", 0, False, True),
        ("grid \N{MIDDLE DOT} 1 work", 1, True, True),
        ("Beta 2021", 2, True, False),  # again under its second family
    ]
    assert _table(sheet, "Tier", "Term", "Description", "Result", "Key")[3] == ("core", "GridNet", "Couples two networks.", "It works.", ALPHA)
    assert (sheet.sheet_format.outlineLevelRow, sheet.sheet_properties.outlinePr.summaryBelow) == (2, False)
    assert (sheet.auto_filter.ref, sheet.freeze_panes, summary.rows["By method"]) == (None, "A2", 10)


def test_by_method_starts_at_the_method_without_families_and_goes_without_both(tmp_path: Path, built: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    groups = [("grid \N{MIDDLE DOT} 2 works", 0, False, True), ("Beta 2021", 1, True, False), ("Alpha 2020", 1, True, False)]
    assert _outline(built[1]["By method"]) == groups
    folder = _write_project(tmp_path / "project")
    for key in (ALPHA, BETA):
        _edit_work(folder, key, lambda work: work["classification"].update(method=None))
    assert "By method" not in _build(folder).sheetnames


def test_builds_on_counts_a_work_once_per_target_in_its_strongest_role(rich: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    sheet = rich[1]["Builds on"]
    assert _headers(sheet) == ["Relation", "Citation", "Year", "Tier", "What is taken up", "Page", "Key"]
    assert _outline(sheet) == [
        ("Alpha 2020 \N{MIDDLE DOT} GridNet \N{MIDDLE DOT} 2 works", 0, False, True),
        ("extends", 1, True, False),  # Beta, which also uses it
        ("uses", 1, True, False),
        ("Beta 2021 \N{MIDDLE DOT} 1 work", 0, False, True),
        ("adopts from", 1, True, False),
    ]
    rows = _table(sheet, "Citation", "What is taken up", "Page", "Key")
    assert [rows[1], rows[4]] == [("Beta 2021", "Detail extends.", 4, BETA), ("Gamma 2022", "Detail adopts.", None, GAMMA)]
    assert [_marked(_cell(sheet, "What is taken up", row)) for row in (3, 6)] == [False, True]


def test_implementations_stand_under_each_of_their_blocks_in_the_order_of_the_works(built: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    summary, workbook = built
    sheet = workbook["Implementations"]
    assert _headers(sheet) == ["Citation", "Tier", "Implementation", "How", "Transfer", "Aspects", "Key"]  # no aspects in transfer
    assert _outline(sheet) == [
        ("Question one \N{MIDDLE DOT} 2 implementations", 0, False, True),
        ("Block one \N{MIDDLE DOT} G1; G3 \N{MIDDLE DOT} 2 implementations", 1, True, True),
        ("Alpha 2020", 2, True, False),
        ("Alpha 2020", 2, True, False),
        ("Question two \N{MIDDLE DOT} 2 implementations", 0, False, True),
        ("Block two \N{MIDDLE DOT} G1; G2 \N{MIDDLE DOT} 2 implementations", 1, True, True),
        ("Beta 2021", 2, True, False),  # the newest first, as in the works sheet
        ("Alpha 2020", 2, True, False),
    ]
    rows = _table(sheet, "Tier", "Implementation", "How", "Transfer", "Aspects", "Key")
    first = ("core", "Impl one", "How I1.", None, "Mass", ALPHA)
    second = ("core", "Impl two", "How I2. [missing]", "Transfers. [missing]", None, ALPHA)
    assert (rows[2:4], rows[6:]) == ([first, second], [("core", "Impl three", "How I3. [unverified]", None, "Mass; Energy", BETA), first])
    assert (summary.rows["Implementations"], sheet.auto_filter.ref, sheet.freeze_panes) == (8, None, "A2")


def test_an_implementation_without_a_block_stands_under_the_last_heading_of_the_question_it_names_else_of_other(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _write_taxonomy(folder, "guiding_questions", TAXONOMY["guiding_questions"][1][::-1])  # question two comes first
    both = [{"block": block, "question": "T2"} for block in ("A1", "A2")]
    _edit_work(folder, ALPHA, lambda work: work["implementations"][0].update(assignments=both))
    _edit_work(folder, ALPHA, lambda work: work["implementations"][1].update(question="Question two", assignments=[]))
    _edit_work(folder, BETA, lambda work: work["implementations"][0].update(question="Free text", assignments=[]))
    assert [row[0] for row in _outline(_build(folder)["Implementations"])] == [
        "Question two \N{MIDDLE DOT} 2 implementations",  # I1 counts once
        *("Block two \N{MIDDLE DOT} G1; G2 \N{MIDDLE DOT} 1 implementation", "Alpha 2020"),
        *("Block one \N{MIDDLE DOT} G1; G3 \N{MIDDLE DOT} 1 implementation", "Alpha 2020"),
        *("(no block) \N{MIDDLE DOT} 1 implementation", "Alpha 2020"),
        "(other) \N{MIDDLE DOT} 1 implementation",
        *("(no block) \N{MIDDLE DOT} 1 implementation", "Beta 2021"),
    ]


def test_a_column_is_as_wide_as_its_texts_need_and_explanations_and_outliers_wrap() -> None:
    headers = {"name": "Name", "count": "Unchecked statements", "about": "About", "note": "Note"}
    explained = " ".join(["word"] * 40)
    rows = [xlsx._Row("work", {"name": "n" * 10, "count": 1, "about": explained}, 1) for _ in range(11)]
    rows += [xlsx._Row("outlier", {"name": "n" * 50, "count": 1, "note": "n" * 50}, 1)]  # one name of twelve, but the only note
    sheet = Workbook().create_sheet()
    xlsx._fill(sheet, xlsx._Sheet("Sheet", "", headers, [xlsx._Row("group", {"name": "g" * 90}), *rows]))
    name, number, about, note = (sheet.column_dimensions[letter].width for letter in "ABCD")
    assert 12 <= name < 20  # neither the outlier nor the group's heading widens it
    assert len("statements") < number < len("Unchecked statements")  # the header wraps between its words
    assert (about, 50 < note < 60) == (62, True)  # the cap of 60 with the margins, and as wide as the longest cell
    assert [bool(sheet.cell(row, 1).alignment.wrap_text) for row in (2, 14)] == [False, True]  # the heading runs on, the outlier wraps
    heights = [sheet.row_dimensions[row].height for row in (2, 3, 14)]  # 40 words take 4 lines of 60, the outlier 5 of its column
    assert heights == [None, 60, 75]


def test_the_legend_names_every_sheet_the_tiers_the_codes_with_their_tints_and_the_order(rich: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    summary, workbook = rich
    assert workbook.sheetnames == list(summary.rows) == ["Works", "Quantities", "By method", "Builds on", "Implementations", "Legend"]
    sheet = workbook["Legend"]
    rows = _table(sheet, "Sheet", "Rows", "Works left out")
    assert rows[:5] == [("Works", 3, None), ("Quantities", 2, 1), ("By method", 10, None), ("Builds on", 5, None), ("Implementations", 8, None)]
    tiers = [(None, "core", "Tier \N{MIDDLE DOT} Core: Core works"), (None, "side", "Tier \N{MIDDLE DOT} Side: Side works")]
    codes = [("Quantities", "R", "Represented"), ("Quantities", "B", "Balanced"), ("Quantities", "?", "Open")]
    assert _table(sheet, "Sheet", "Code", "Contents")[5:10] == [*tiers, *codes]
    assert _filled(sheet) == {"B9": PALE["R"], "B10": PALE["B"]}
    links, order, marking, evidence = _table(sheet, "Contents")[10:]
    assert "opens the filed PDF" in links[0]
    assert "by tier, theme and sub-theme, the newest first" in order[0]
    assert "not confirmed in the PDF text" in marking[0]
    assert "quote and page" in evidence[0]
    assert (sheet.auto_filter.ref, sheet.freeze_panes) == (None, "A2")


def test_the_legend_ends_with_where_the_works_come_from_only_after_a_search(tmp_path: Path) -> None:
    project = store.load_project(_write_project(tmp_path / "project"))
    hit = schema.Candidate.model_validate({"id": "W1", "title": "T", "discoveries": [{"run": "r1", "route": "query", "query": "q"}]})
    books = (load_workbook(BytesIO(xlsx.build_xlsx(project, {}, found)[0])) for found in ([hit], []))
    searched, unsearched = (_table(book["Legend"], "Contents")[-1][0] for book in books)
    assert searched.startswith("2 works: 0 among the hits of the OpenAlex search (1 search phrase, 1 hit)")
    assert "quote and page" in unsearched


def test_the_order_in_the_legend_names_no_tier_in_a_project_without_tiers(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _write_settings(folder, tiers=[])
    for key in (ALPHA, BETA):
        _edit_work(folder, key, lambda work: work["classification"].pop("tier"))
    texts = [text for (text,) in _table(_built(folder)[1]["Legend"], "Contents") if text]
    assert [text for text in texts if "tier" in text.lower()] == []
    assert any("by theme and sub-theme, the newest first" in text for text in texts)


def test_a_sheet_without_rows_is_left_out_and_the_works_and_the_legend_stay(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _exclude(folder, ALPHA, BETA)
    summary, workbook = _built(folder)
    assert (workbook.sheetnames, dict(summary.rows)) == (["Works", "Legend"], {"Works": 0, "Legend": 6})
    assert "Citation" in _headers(workbook["Works"])


def test_an_excluded_work_leaves_every_sheet(tmp_path: Path) -> None:
    folder = _enrich(_write_project(tmp_path / "project"))
    _exclude(folder, BETA)
    summary, workbook = _built(folder)
    assert [row[0] for row in _table(workbook["Works"], "Key")] == [ALPHA, GAMMA]
    texts = {value for sheet in workbook for row in sheet.iter_rows(values_only=True) for value in row if isinstance(value, str)}
    assert not [text for text in texts if "Beta" in text]
    assert summary.rows["Builds on"] == 2


def test_the_aspects_take_the_projects_name_as_a_string_header(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _write_settings(folder, aspects_label="=Criteria")
    _edit_work(folder, BETA, lambda work: work["implementations"][0].update(transfer_aspects=["P1"]))
    sheet = _build(folder)["Implementations"]
    assert _table(sheet, "=Criteria", "=Criteria in transfer")[-2] == ("Mass; Energy", "Mass")
    assert _cell(sheet, "=Criteria", 1).data_type == "s"


def test_statements_that_are_not_verified_are_marked(built: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    summary, workbook = built
    sheet = workbook["Implementations"]
    assert [_marked(_cell(sheet, "How", row)) for row in (4, 5, 8, 9)] == [False, True, True, False]  # I1, I2, I3, I1
    assert _marked(_cell(sheet, "Transfer", 5))
    assert [_marked(_cell(workbook["Works"], "Result", row)) for row in (2, 3)] == [False, True]  # Beta has none, nothing to mark
    assert summary.marked_cells == 5  # Alpha's result on two sheets, three texts of implementations
    assert (summary.unverified, summary.missing) == (1, 2)  # I3; Alpha's claim and I2, each item once


def test_the_title_of_a_work_not_found_is_not_marked(built: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    sheet = built[1]["Works"]
    assert _table(sheet, "Title") == [("Title Beta 2021",), ("Title Alpha 2020",)]  # Beta is not identified
    assert [_marked(_cell(sheet, "Title", row)) for row in (2, 3)] == [False, False]


def test_the_look_is_plain(built: tuple[xlsx.XlsxSummary, Workbook]) -> None:
    workbook = built[1]
    assert [_filled(sheet) for sheet in workbook] == [{}] * 4
    sheet = workbook["Works"]
    plain, link = _cell(sheet, "Citation", 2), _cell(sheet, "Key", 3)
    assert _cell(sheet, "Title", 1).font.bold
    assert plain.font.color.type == "theme"  # Excel's own text colour, no fixed one
    assert (link.font.underline, str(link.font.color.rgb)[-6:]) == ("single", "0563C1")
    assert plain.alignment.vertical == "top"


@pytest.mark.parametrize("name", ["=1+1", "#N/A"])
def test_a_text_like_a_formula_or_an_error_value_stays_a_string(tmp_path: Path, name: str) -> None:
    cell = _cell(_build(_write_project(tmp_path / "project", second_name=name))["Implementations"], "Implementation", 5)
    assert (cell.value, cell.data_type) == (name, "s")


def test_characters_outside_xml_are_dropped_from_texts_and_link_targets(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _edit_work(folder, ALPHA, lambda work: work["metadata"].update(title="Title\U0000fffe one\x01", doi="10.1000/\U0000ffffx"))
    sheet = _build(folder)["Works"]
    assert _table(sheet, "Title")[1] == ("Title one",)
    assert _cell(sheet, "Key", 3).hyperlink.target == "https://doi.org/10.1000/x"


@pytest.mark.parametrize("text", ["x" * 32_768, "\U0001f600" * 16_384], ids=["ascii", "astral"])  # 32,768 UTF-16 code units each
def test_a_text_beyond_the_cell_limit_refuses_the_build(tmp_path: Path, text: str) -> None:
    folder = _write_project(tmp_path / "project")
    _edit_work(folder, ALPHA, lambda work: work["implementations"][0]["how"].update(text=text))  # I1
    with pytest.raises(ValueError, match=rf"sheet 'Implementations', cell D4 \(work {ALPHA}, implementation I1\)"):
        _build(folder)


def test_sheets_headers_and_words_follow_the_project_language(tmp_path: Path) -> None:
    workbook = _build(_enrich(_write_project(tmp_path / "project"), language="de"))
    assert workbook.sheetnames == ["Arbeiten", "Quantities", "Nach Methode", "Baut auf", "Umsetzungen", "Legende"]
    assert _headers(workbook["Arbeiten"])[5:9] == ["Ergebnis", "Titel", "Code", "Gewichte"]
    assert _table(workbook["Umsetzungen"], "Zitation", "Wie", "Aspekte")[0:4:3] == [
        ("Question one \N{MIDDLE DOT} 2 Umsetzungen", None, None),
        ("Alpha 2020", "How I2. [fehlt]", None),
    ]
    groups = [row[0] for row in _table(workbook["Nach Methode"], "Zitation")]
    assert [groups[0], groups[4]] == ["F1 \N{MIDDLE DOT} Family \N{MIDDLE DOT} 2 Arbeiten", "(ohne Familie) \N{MIDDLE DOT} 1 Arbeit"]
    assert [row[0] for row in _table(workbook["Baut auf"], "Beziehung")][1:3] == ["erweitert", "verwendet"]


def test_two_builds_a_day_apart_have_equal_bytes_and_fixed_document_times(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    project = store.load_project(_enrich(_write_project(tmp_path / "project")))
    first = xlsx.build_xlsx(project, {})[0]
    clock = time.localtime  # the zip writer's source of every member time, the clock's and a staged file's
    monkeypatch.setattr(time, "localtime", lambda seconds=None: clock((time.time() if seconds is None else seconds) + 86_400))
    assert xlsx.build_xlsx(project, {})[0] == first
    workbook = load_workbook(BytesIO(first))
    assert workbook.properties.created == workbook.properties.modified == datetime(2000, 1, 1)  # noqa: DTZ001 - the fixed document time


def _other(tmp_path: Path) -> Path:
    """Return another project folder with an empty `works/` and `reports/`, whose lock no build of the test holds."""
    other = tmp_path / "other"
    for name in ("works", "reports"):
        (other / "records" / name).mkdir(parents=True)
    (other / paths.PROJECT_FILE).write_text("name: other\n", encoding="utf-8")
    return other


def test_a_process_temporary_folder_inside_a_project_refuses_the_build_before_anything_is_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = store.load_project(_write_project(tmp_path / "project"))
    other = _other(tmp_path)
    monkeypatch.setattr(tempfile, "tempdir", str(other / "records" / "works"))  # TMPDIR: openpyxl stages each sheet there
    with pytest.raises(locks.LockError, match="inside the project folder"):
        xlsx.build_xlsx(project, {})
    assert list((other / "records" / "works").iterdir()) == []
