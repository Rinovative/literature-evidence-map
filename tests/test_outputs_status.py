"""Tests of `status`: the check of a project, the counts of what is filled and what is open, and the hints at what is lacking.

Responsibilities:
  - Check that an invalid project prints every error of the load on stderr and exits with status 1
  - Check the exact counts of a small valid project (the two-work project of test_outputs_xlsx with one admitted
    classification, a candidate ledger with a held and a free candidate, and an inbox with a filed and a new PDF), the
    same state from a project the caller loaded, and the works line `status` prints
  - Check the works per tier, cluster, sub-theme and guiding question and the relations per role, each line only for a
    project that has them, and the number of files in an import folder that are no PDF
  - Check that a work's stored slide texts and a resource's item count among the evidence items, each by its status,
    and that a rating that needs no quote counts neither here nor on the page nor as a marked cell of the workbook
  - Check that an excluded work leaves every count, key list and hint and that `status` prints the number of excluded
    works, that an excluded resource leaves the counts, and that an excluded OpenAlex id without candidate refuses
  - Check that the works with a detail slide are counted only when the outputs name `pptx`
  - Check each hint on an in-memory project: works without a building block (only with blocks), blocks without a work,
    method groups whose blocks no work uses, guiding questions without an implementation, short answers (the project's
    own by its title) that rest on an excluded work, clusters and sub-themes
    without a work, keywords no work carries, methods, areas, families, matrix codes and aspects no work uses (a family
    through a method, a joined code, a code without letter or digit never), methods in use without a family (only with
    families), blocks and leaf clusters of more than 30 works (30 is none; a root is no leaf), clusters with works but
    none of the first tier (only with tiers), a tier that repeats the area (from 20 works, at 90 percent, with two
    areas and two tiers), works without a link (core works first, either direction, `uses_block` none), a project
    without code or weights links (from 20 works) and claims naming a number no quote holds
  - Check that a project without gaps prints no hint line and that `status` shows at most ten names per list, then
    `and N more (all in the check report)`, a refused classification with its problems

Design principles:
  - The counts come from the workbook test's builder, so the evidence statuses are those the workbook marks; a hint rule
    is checked on a small project built in memory, whose records the schema validates but the store does not

This module does NOT:
  - Test the rules the counts apply (the store, checks, graph data and slides tests do) or the numbers rule itself
    (test_evidence_numbers)
"""

from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType
from typing import Any

import pytest
from test_outputs_xlsx import (
    ALPHA,
    BETA,
    MATRIX,
    NEEDS_REVIEW,
    SETTINGS,
    SOURCE,
    TAXONOMY,
    UNVERIFIED,
    VERIFIED,
    _edit_work,
    _exclude,
    _pdf,
    _write_project,
    _write_taxonomy,
)

from literature_evidence_map import cli
from literature_evidence_map.common import common_paths as paths
from literature_evidence_map.outputs import outputs_graph_data as graph_data
from literature_evidence_map.outputs import outputs_graph_layout as graph_layout
from literature_evidence_map.outputs import outputs_graph_page as graph_page
from literature_evidence_map.outputs import outputs_status as status
from literature_evidence_map.outputs import outputs_xlsx as xlsx
from literature_evidence_map.project import project_candidates as candidates
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

LARGE = status.LARGE_GROUP
LINK = {"label": "Repo", "url": "https://example.org/code"}


def test_an_invalid_project_prints_every_error_and_exits_1(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _write_project(tmp_path / "project")
    (folder / "records" / "taxonomy" / "aspects.yaml").unlink()
    (folder / "records" / "works" / "stray.txt").write_text("", encoding="utf-8")
    assert cli.main(["status", "--project", str(folder)]) == 1
    captured = capsys.readouterr()
    assert "taxonomy/aspects.yaml: file is missing" in captured.err
    assert "works/stray.txt: not a record file" in captured.err
    assert captured.out == ""


def _add_candidates_and_inbox(folder: Path) -> None:
    """Add a candidate ledger with a candidate Alpha holds by its DOI and a free one, and an inbox with Alpha's PDF and a new one."""
    ledger = candidates.load(folder, ())
    for openalex, doi in (("W1", "10.1000/x"), ("W2", None)):  # W1 is Alpha by its DOI
        candidate = schema.Candidate(id=openalex, doi=doi, title=openalex, discoveries=[schema.Discovery(run="r1", route="seed")])
        _, ledger = candidates.record(folder, ledger, candidate)
    (folder / "inbox").mkdir()
    (folder / "inbox" / "filed.PDF").write_bytes((paths.pdfs(folder) / f"{ALPHA}.pdf").read_bytes())  # Alpha's bytes
    (folder / "inbox" / "new.pdf").write_bytes(_pdf(("New",)))


def _fill_gaps(folder: Path) -> None:
    """Give the two-work project what its hints name: Alpha carries the keyword and the family tag and cites Beta."""
    cites = {"id": "r1", "role": "cites", "target": BETA, "detail": "d", "citing": UNVERIFIED}

    def fill(work: dict[str, Any]) -> None:
        work["display"]["keywords"] = ["grid"]
        work["classification"]["method_tags"] = ["F1"]
        work["relations"] = [cites]

    _edit_work(folder, ALPHA, fill)


def test_a_valid_project_reports_exact_counts(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _write_project(tmp_path / "project")
    _edit_work(folder, ALPHA, lambda work: work["classification"].update(method=None, contribution="procedure"))  # admitted
    _add_candidates_and_inbox(folder)
    state = status.project_status(folder)
    assert (state.works, state.with_pdf, state.without_pdf, state.resources) == (2, 1, 1, 0)
    assert dict(state.evidence) == {"verified": 1, "unverified": 1, "missing": 2}  # I1; I3; Alpha's claim and I2
    assert state.not_found == (BETA,)
    assert list(state.refused_classifications) == [BETA]
    assert state.detail_slides is None  # the outputs name no pptx
    hints = [(hint.name, hint.count, hint.names) for hint in state.hints]
    assert hints == [("keywords_without_work", 1, ("grid",)), ("entries_without_work", 1, ("family: F1",)), ("works_without_link", 2, (ALPHA, BETA))]
    assert (state.candidates, dict(state.waiting)) == ((2, 1), {"inbox": 1, "records/fetched": 0})
    assert status.project_status(folder, project=store.load_project(folder)) == state  # a caller's own load gives the same state
    assert cli.main(["status", "--project", str(folder)]) == 0
    out = capsys.readouterr().out
    assert "works: 2 (1 with PDF, 1 without); resources: 0\n" in out
    assert "candidates: 2 (1 held by a work)" in out
    assert "detail slide" not in out
    assert "PDFs not yet imported: inbox/ 1, records/fetched/ 0\nworks per tier: Core 2\nworks per cluster: Cluster 1 2\n" in out
    assert "\nworks per guiding question: Question one 1; Question two 2\n" in out  # Alpha for both, by two implementations for the first
    assert "relations per role" not in out  # the project has none
    assert f"hint\tkeywords_without_work\t1\tgrid\nhint\tentries_without_work\t1\tfamily: F1\nhint\tworks_without_link\t2\t{ALPHA}, {BETA}\n" in out


def test_the_works_per_cluster_follow_the_main_cluster_and_the_relations_their_role(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _write_project(tmp_path / "project")
    sub, empty = {"key": "c1a", "label": "Sub", "short": "S", "parent": "c1"}, {"key": "c2", "label": "Cluster 2", "short": "C2"}
    _write_taxonomy(folder, "topic_clusters", [*TAXONOMY["topic_clusters"][1], empty, sub])
    _edit_work(folder, ALPHA, lambda work: work["classification"].update(cluster="c1a", also_clusters=["c2"]))
    _edit_work(folder, ALPHA, lambda work: work.update(relations=[*_cites(BETA), {**_cites("A1", "uses_block")[0], "id": "r2"}]))
    state = status.project_status(folder)
    joined = "Cluster 1 \N{SINGLE RIGHT-POINTING ANGLE QUOTATION MARK} Sub"
    assert state.per_cluster == (("Cluster 1", 2), (joined, 1), ("Cluster 2", 0))  # a cluster includes its sub-themes; also_clusters do not count
    assert state.per_role == (("cites", 1), ("uses_block", 1))
    assert cli.main(["status", "--project", str(folder)]) == 0
    assert "\nrelations per role: cites 1; uses_block 1\n" in capsys.readouterr().out


def test_a_project_without_tiers_clusters_and_questions_prints_none_of_their_lines(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _write_project(tmp_path / "project")
    settings = store.load_project(folder).settings
    for key in (ALPHA, BETA):
        _edit_work(folder, key, lambda work: work.update(implementations=[], classification={"core": True}))
    for name in ("method_groups", "topic_clusters", "guiding_questions"):
        _write_taxonomy(folder, name, [])
    store.write_record(folder / "records" / "project.yaml", settings.model_copy(update={"tiers": []}))
    assert cli.main(["status", "--project", str(folder)]) == 0
    assert " per " not in capsys.readouterr().out


def test_a_pdf_fetched_for_a_candidate_excluded_since_waits_for_no_import(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _add_candidates_and_inbox(folder)
    fetched = folder / "records" / "fetched" / "W2-0123456789ab.pdf"
    fetched.parent.mkdir()
    fetched.write_bytes(b"x")
    assert status.project_status(folder).waiting["records/fetched"] == 1
    (folder / "records" / "exclusions.yaml").write_text("- id: W2\n  reason: read and not taken\n", encoding="utf-8")
    (folder / "inbox" / "W2-revised.pdf").write_bytes(b"y")  # a name of the user's own says nothing
    before = status.project_status(folder).waiting["inbox"]
    (folder / "inbox" / "W2-revised.pdf").unlink()
    assert (status.project_status(folder).waiting["records/fetched"], before - status.project_status(folder).waiting["inbox"]) == (0, 1)


def test_files_that_are_no_pdf_are_counted_per_import_folder(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _write_project(tmp_path / "project")
    inbox, fetched = folder / "inbox", folder / "records" / "fetched"
    for path in (inbox / "papers.zip", inbox / ".hidden", inbox / ".cache" / "note.txt", inbox / "paper.pdf.part", fetched / "W1.yaml"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"x")
    assert dict(status.project_status(folder).other_files) == {"inbox": 1}  # the fetch's receipt is its own file
    assert cli.main(["status", "--project", str(folder)]) == 0
    assert "PDFs not yet imported: inbox/ 0 (1 other file), records/fetched/ 0\n" in capsys.readouterr().out
    (inbox / "folder").mkdir()
    (inbox / "folder" / "list.ris").write_bytes(b"x")
    assert cli.main(["status", "--project", str(folder)]) == 0
    assert "inbox/ 0 (2 other files), " in capsys.readouterr().out


def test_a_project_without_gaps_prints_no_hint_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _write_project(tmp_path / "project")
    _fill_gaps(folder)
    assert cli.main(["status", "--project", str(folder)]) == 0
    assert "hint" not in capsys.readouterr().out
    assert status.project_status(folder).hints == ()


def test_the_works_with_a_detail_slide_count_only_when_the_outputs_name_pptx(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _write_project(tmp_path / "project")
    _edit_work(folder, BETA, lambda work: work.update(slide={"problem": {"text": "Problem.", "locator": VERIFIED}}))
    assert status.project_status(folder).detail_slides is None
    settings = store.load_project(folder).settings
    store.write_record(folder / "records" / "project.yaml", settings.model_copy(update={"outputs": ["xlsx", "pptx"]}))
    assert status.project_status(folder).detail_slides == 1  # Alpha, a core work without slide texts, is no gap
    assert cli.main(["status", "--project", str(folder)]) == 0
    out = capsys.readouterr().out
    assert "works with a detail slide: 1\n" in out
    assert "without slide texts" not in out


def test_the_stored_slide_texts_are_evidence_items(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    slide = {"problem": {"text": "Problem.", "locator": VERIFIED}, "results": {"text": "Results.", "locator": UNVERIFIED}}
    _edit_work(folder, BETA, lambda work: work.update(slide=slide))
    state = status.project_status(folder)
    assert dict(state.evidence) == {"verified": 2, "unverified": 1, "missing": 3}  # the two of the project plus a verified and a missing text


def test_a_resource_item_counts_among_the_evidence_items(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    described = {"work": ALPHA, "reason": "Describes it.", "locator": VERIFIED}
    resource = {"key": "r1", "kind": "dataset", "name": "Data", "description": "D", "described_by": described}
    (folder / "records" / "resources").mkdir(exist_ok=True)
    store.write_record(folder / "records" / "resources" / "r1.yaml", schema.Resource.model_validate(resource))
    state = status.project_status(folder)
    assert dict(state.evidence) == {"verified": 2, "unverified": 1, "missing": 2}  # the project's four plus the resource's verified reason
    _exclude(folder, "r1")
    excluded = status.project_status(folder)
    assert (dict(excluded.evidence), excluded.resources, excluded.excluded) == ({"verified": 1, "unverified": 1, "missing": 2}, 0, 0)


def test_a_rating_that_needs_no_quote_counts_in_no_output(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    settings = store.load_project(folder).settings
    store.write_record(folder / "records" / "project.yaml", settings.model_copy(update={"matrices": [schema.MatrixSpec.model_validate(MATRIX)]}))
    marked = xlsx.build_xlsx(store.load_project(folder), {})[1].marked_cells
    cells, locators = {"mass": "R", "year": "B", "water": "?"}, {"mass": VERIFIED, "year": NEEDS_REVIEW}
    _edit_work(folder, ALPHA, lambda work: work["matrix"].update(cells=cells, locators=locators))
    project = store.load_project(folder)
    counts = {"verified": 2, "unverified": 2, "missing": 2}  # the project's four plus the verified and the unverified rating
    assert dict(status.project_status(folder).evidence) == counts
    graph = graph_data.project_graph(project)
    page = graph_page.render_page(graph, graph_layout.compute_overview(graph), pdf_paths={}, dark=True)
    assert dict(page.diagnostics.evidence) == counts
    assert xlsx.build_xlsx(project, {})[1].marked_cells == marked + 1  # the unverified rating alone


def test_an_exclusion_of_an_openalex_id_that_is_no_candidate_refuses_the_status(tmp_path: Path) -> None:
    folder = _write_project(tmp_path / "project")
    _add_candidates_and_inbox(folder)
    _exclude(folder, "W2", "W9")
    with pytest.raises(ValueError, match=r"records/exclusions\.yaml: 'W9' is no candidate"):
        status.project_status(folder)


def test_an_excluded_work_leaves_the_counts_and_the_hints(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = _write_project(tmp_path / "project")
    settings = store.load_project(folder).settings
    store.write_record(folder / "records" / "project.yaml", settings.model_copy(update={"outputs": ["xlsx", "pptx"]}))
    _exclude(folder, BETA)
    state = status.project_status(folder)
    assert (state.works, state.with_pdf, state.excluded) == (1, 1, 1)
    assert dict(state.evidence) == {"verified": 1, "unverified": 0, "missing": 2}  # Beta's I3 gone
    assert (state.not_found, list(state.refused_classifications), state.detail_slides) == ((), [ALPHA], 0)
    assert [(hint.name, hint.names) for hint in state.hints] == [
        ("keywords_without_work", ("grid",)),
        ("entries_without_work", ("family: F1", "aspect: P2")),  # Beta, the only user of P2, is excluded
        ("works_without_link", (ALPHA,)),
    ]
    assert cli.main(["status", "--project", str(folder)]) == 0
    assert "excluded works: 1\n" in capsys.readouterr().out


# ---------------------------------------------------------------- hints on an in-memory project
def _work(key: str, **sections: object) -> schema.Work:
    """Return a work with only a title, not core, and the given sections over these defaults."""
    metadata = {"title": key, "citation_label": key}
    data = {"key": key, "legacy_id": key, "metadata": metadata, "classification": {"core": False}, "display": {"title": key}}
    return schema.Work.model_validate(data | sections)


def _assigned(*blocks: str) -> list[dict[str, Any]]:
    """Return one implementation assigned to each of the building blocks."""
    assignments = [{"block": block, "question": "T1"} for block in blocks]
    return [
        {"legacy_id": "I1", "name": "n", "question": "q", "task": "t", "how": {"text": "How.", "locator": UNVERIFIED}, "assignments": assignments}
    ]


def _block(number: int) -> schema.BuildingBlock:
    return schema.BuildingBlock(id=f"A{number}", name=f"Block {number}", description="d")


def _cites(target: str, role: str = "cites") -> list[dict[str, Any]]:
    return [{"id": "r1", "role": role, "target": target, "detail": "d", "citing": UNVERIFIED}]


def _project(works: Sequence[schema.Work], settings: dict[str, Any] | None = None, **taxonomy: object) -> store.Project:
    """Return a project of the works, the workbook test's settings (one core tier) over the given fields and the taxonomy lists given."""
    lists = dict.fromkeys(("guiding_questions", "topic_clusters", "method_groups", "building_blocks", "method_families", "aspects", "keywords"), ())
    by_key = MappingProxyType({work.key: work for work in sorted(works, key=lambda work: work.key)})
    taxonomy_files = store.Taxonomy(**(lists | taxonomy))
    return store.Project(schema.ProjectSettings.model_validate(SETTINGS | (settings or {})), taxonomy_files, by_key, MappingProxyType({}))


def _hints(project: store.Project) -> dict[str, tuple[int, tuple[str, ...]]]:
    return {hint.name: (hint.count, hint.names) for hint in status.project_hints(project)}


def test_works_without_a_block_and_blocks_and_keywords_without_a_work_are_named() -> None:
    keywords = (schema.KeywordGroup(group="Data", terms=["grid", "mesh"]),)
    works = [
        _work("2020_A", implementations=_assigned("A1"), display={"title": "A", "keywords": ["grid"]}),
        _work("2020_B", relations=_cites("A2", "uses_block")),
        _work("2020_C"),
    ]
    found = _hints(_project(works, building_blocks=(_block(1), _block(2), _block(3)), keywords=keywords))
    assert found["works_without_block"] == (1, ("2020_C",))
    assert found["blocks_without_work"] == (1, ("Block 3",))
    assert found["keywords_without_work"] == (1, ("mesh",))
    assert "works_without_block" not in _hints(_project(works, keywords=keywords))  # a project without blocks has no such gap


def test_a_resource_no_work_is_linked_to_is_named() -> None:
    locator = {"status": "unverified", "source": {"artifact": "agent", "ref": "test"}}
    links = {
        "Linked": {"work_links": [{"id": "l1", "work": "2020_A", "role": "uses", "reason": "r", "locator": locator}]},
        "Described": {"described_by": {"work": "2020_A", "reason": "r", "locator": locator}},
        "Loose": {},
    }
    resources = {
        name.lower(): schema.Resource.model_validate({"key": name.lower(), "kind": "dataset", "name": name, "description": "d"} | link)
        for name, link in links.items()
    }
    found = _hints(replace(_project([_work("2020_A")]), resources=resources))
    assert found["resources_without_link"] == (1, ("Loose",))


def test_groups_questions_and_clusters_nothing_belongs_to_are_named() -> None:
    groups = tuple(
        schema.MethodGroup(id=group, name=f"Group {group}", description="d", members=members, children=children)
        for group, members, children in (("M1", ["A1"], []), ("M2", [], ["M1"]), ("M3", ["A2"], []))
    )
    questions = tuple(schema.GuidingQuestion(id=f"T{number}", name=f"Question {number}", task="t", description="d") for number in (1, 2))
    clusters = (
        schema.TopicCluster(key="r1", label="Root one", short="R1"),  # holds the work of its first sub-theme
        schema.TopicCluster(key="s1", label="Sub one", short="S1", parent="r1"),
        schema.TopicCluster(key="s2", label="Sub two", short="S2", parent="r1"),
        schema.TopicCluster(key="r2", label="Root two", short="R2"),  # only an also-cluster of the work
        schema.TopicCluster(key="r3", label="Root three", short="R3"),
    )
    classification = {"core": False, "cluster": "s1", "also_clusters": ["r2"]}
    works = [_work("2020_A", classification=classification, implementations=_assigned("A1"))]
    lists = {"building_blocks": (_block(1), _block(2)), "method_groups": groups, "guiding_questions": questions, "topic_clusters": clusters}
    found = _hints(_project(works, **lists))
    assert found["groups_without_work"] == (1, ("Group M3",))  # M2 holds the block of its subgroup
    assert found["questions_without_implementation"] == (1, ("Question 2",))
    assert found["clusters_without_work"] == (2, ("Sub two", "Root three"))


def test_a_method_in_use_without_a_family_is_named_only_for_a_project_with_families() -> None:
    methods = tuple(
        schema.MethodEntry(name=name, description="d", family=family) for name, family in (("Direct", None), ("Grid", "g"), ("Spare", None))
    )
    works = [_work(f"2020_{name}", classification={"core": False, "method": name}) for name in ("Direct", "Grid")]
    families = (schema.CodeLabel(code="g", label="Grids"),)
    assert _hints(_project(works, methods=methods, method_families=families))["methods_without_family"] == (1, ("Direct",))  # Spare has no work
    assert "methods_without_family" not in _hints(_project(works, methods=methods))


def test_list_entries_no_work_uses_are_named_with_their_list() -> None:
    methods = tuple(
        schema.MethodEntry(name=name, description="d", family=family, retired=retired)
        for name, family, retired in (("Direct", "d", False), ("Grid", "g", False), ("Spare", "s", False), ("Old", None, True))
    )
    areas = tuple(schema.VocabularyEntry(name=name, description="d", retired=name == "Past") for name in ("Fluids", "Solids", "Past"))
    families = tuple(schema.CodeLabel(code=code, label=code) for code in ("d", "g", "s", "t"))
    aspects = (schema.CodeLabel(code="cost", label="Cost"), schema.CodeLabel(code="speed", label="Speed"))
    codes = [{"code": code, "meaning": "m"} for code in ("a", "b", "c", "-")]
    matrix = {"key": "m", "label": "M", "columns": [{"key": "c1", "label": "C1"}], "codes": codes}
    other = {"key": "n", "label": "N", "columns": [{"key": "c2", "label": "C2"}], "codes": codes[:1]}  # the same code, used only in the first
    implementation = {**_assigned("A1")[0], "aspects": ["cost"]}
    works = [
        _work(
            "2020_A",
            classification={"core": False, "method": "Direct", "area": "Fluids", "method_tags": ["t"]},
            matrix={"cells": {"c1": "a+b"}},  # a joined code counts for each of its codes
            implementations=[implementation],
        ),
        _work("2020_B", classification={"core": False, "method": "Grid"}),  # family g only through its method
    ]
    lists = {"methods": methods, "areas": areas, "method_families": families, "aspects": aspects}
    found = _hints(_project(works, {"matrices": [matrix, other]}, **lists))["entries_without_work"]
    assert found == (6, ("method: Spare", "area: Solids", "family: s", "code: c (M)", "code: a (N)", "aspect: speed"))  # no retired entry, no "-"


def test_no_list_entry_is_named_when_every_one_is_used() -> None:
    methods = (schema.MethodEntry(name="Direct", description="d", family="d"),)
    works = [_work("2020_A", classification={"core": False, "method": "Direct"})]
    assert "entries_without_work" not in _hints(_project(works, methods=methods, method_families=(schema.CodeLabel(code="d", label="D"),)))


def test_a_block_or_leaf_cluster_of_more_than_the_limit_is_named_with_its_number() -> None:
    clusters = (
        schema.TopicCluster(key="root", label="Root", short="R"),
        schema.TopicCluster(key="sub", label="Sub", short="S", parent="root"),
        schema.TopicCluster(key="solo", label="Solo", short="T"),
    )
    works = [  # everyone is in solo and block 1, the first LARGE also in the sub-theme and block 2
        _work(
            f"2020_W{number:02d}",
            classification={"core": False, "cluster": "solo", "also_clusters": ["sub"] if number < LARGE else []},
            implementations=_assigned("A1", *(["A2"] if number < LARGE else [])),
        )
        for number in range(LARGE + 1)
    ]
    found = _hints(_project(works, building_blocks=(_block(1), _block(2)), topic_clusters=clusters))
    assert found["blocks_over_limit"] == (1, (f"Block 1 ({LARGE + 1})",))  # LARGE works are no hint, and a root is no leaf
    assert found["clusters_over_limit"] == (1, (f"Solo ({LARGE + 1})",))


def test_a_cluster_with_works_but_none_of_the_first_tier_is_named_only_for_a_project_with_tiers() -> None:
    tiers = [{"key": "core", "label": "Core", "description": "d", "core": True}, {"key": "ref", "label": "Ref", "description": "d", "core": False}]
    clusters = (
        schema.TopicCluster(key="r1", label="Root one", short="R1"),
        schema.TopicCluster(key="s1", label="Sub one", short="S1", parent="r1"),
        schema.TopicCluster(key="r2", label="Root two", short="R2"),
        schema.TopicCluster(key="r3", label="Root three", short="R3"),  # holds no work
    )
    works = [
        _work("2020_A", classification={"core": False, "tier": "ref", "cluster": "s1"}),  # only the sub-theme holds a work, of the second tier
        _work("2020_B", classification={"core": True, "tier": "core", "cluster": "r2"}),
    ]
    assert _hints(_project(works, {"tiers": tiers}, topic_clusters=clusters))["clusters_without_first_tier"] == (1, ("Root one",))
    assert "clusters_without_first_tier" not in _hints(_project(works, {"tiers": []}, topic_clusters=clusters))


@pytest.mark.parametrize(
    ("layout", "expected"),
    [
        ({("A", "core"): 10, ("B", "ref"): 10}, (20, ("A: core", "B: ref"))),
        ({("A", "core"): 10, ("A", "ref"): 2, ("B", "ref"): 8}, (18, ("A: core", "B: ref"))),  # 90 percent still says nothing
        ({("A", "core"): 9, ("B", "ref"): 10}, None),  # 19 works
        ({("A", "core"): 9, ("A", "ref"): 3, ("B", "ref"): 8}, None),  # 85 percent
        ({("A", "core"): 19, ("A", "ref"): 1}, None),  # one area
        ({("A", "core"): 10, ("B", "core"): 10}, None),  # one tier
    ],
    ids=["repeats", "ninety-percent", "nineteen-works", "eighty-five-percent", "one-area", "one-tier"],
)
def test_a_tier_that_repeats_the_area_is_named_from_twenty_works_at_ninety_percent(
    layout: dict[tuple[str, str], int], expected: tuple[int, tuple[str, ...]] | None
) -> None:
    pairs = [pair for pair, count in layout.items() for _ in range(count)]
    works = [_work(f"2020_W{number:02d}", classification={"core": False, "area": area, "tier": tier}) for number, (area, tier) in enumerate(pairs)]
    assert _hints(_project(works)).get("tier_repeats_area") == expected


def test_works_without_a_link_are_named_core_works_first_and_a_relation_links_both_ends() -> None:
    works = [
        _work("2020_A"),
        _work("2020_B", classification={"core": True}, relations=_cites("A1", "uses_block")),  # a block relation is no link
        _work("2020_C", classification={"core": True}, relations=_cites("2020_D")),
        _work("2020_D", classification={"core": True}),  # linked by the relation of C alone
        _work("2020_E"),
    ]
    assert _hints(_project(works))["works_without_link"] == (3, ("2020_B", "2020_A", "2020_E"))


@pytest.mark.parametrize(
    ("beyond", "links", "named"),  # works beyond the least count, the links of the first work, whether the hint is named
    [(-1, {}, False), (0, {}, True), (0, {"code": [LINK]}, False), (0, {"weights": [LINK]}, False)],
    ids=["one-work-short", "none", "code", "weights"],
)
def test_a_project_without_code_or_weights_links_is_named_from_the_least_count_of_works_on(
    beyond: int, links: dict[str, Any], *, named: bool
) -> None:
    count = status._LINK_WORKS + beyond
    works = [_work(f"2020_W{number:02d}", links=links if number == 0 else {}) for number in range(count)]
    assert _hints(_project(works)).get("no_code_or_weights_links") == ((count, ()) if named else None)


def test_a_claim_naming_a_number_none_of_its_quotes_holds_is_named_with_the_number() -> None:
    def quote(text: str) -> dict[str, Any]:
        return {"quote": text, "status": "unverified", "source": SOURCE}

    claims = {
        "result": {"text": "It reaches 59 % in 12 runs.", "locator": quote("It reaches 58.97% on average.")},
        "limit": {"text": "It fails after 45 epochs.", "locator": quote("It fails."), "supporting": [quote("Training stops after 45 epochs.")]},
        "use": {"text": "It serves 3 groups.", "locator": quote("It serves groups.")},
    }
    assert _hints(_project([_work("2020_A", claims=claims)]))["unquoted_numbers"] == (1, ("2020_A result: 12",))


def test_the_crowded_arrows_of_an_architecture_are_a_hint(monkeypatch: pytest.MonkeyPatch) -> None:
    plain = _project([_work("2020_A", implementations=_assigned("A1"))], building_blocks=(_block(1),))
    monkeypatch.setattr(status.architecture, "crowded_arrows", lambda extension: (f"{extension} 0-1: 10 < 16",))
    assert "crowded_arrows" not in _hints(plain)  # a project without the extension
    assert _hints(replace(plain, architecture="desktop"))["crowded_arrows"] == (1, ("desktop 0-1: 10 < 16",))


def test_the_hints_cover_the_shown_works_only() -> None:
    claims = {"result": {"text": "It reaches 99 %.", "locator": {"status": "unverified", "source": SOURCE}}}
    works = [
        _work("2020_A", relations=_cites("2020_B"), implementations=_assigned("A1")),
        _work("2020_B", relations=_cites("A1", "uses_block")),
        _work("2020_C", claims=claims),  # no block, no link and an unquoted number
    ]
    gaps = {"works_without_block", "works_without_link", "unquoted_numbers"}
    assert set(_hints(_project(works, building_blocks=(_block(1),)))) == gaps
    excluding = replace(_project(works, building_blocks=(_block(1),)), exclusions=(schema.Exclusion(id="2020_C", reason="off topic"),))
    assert _hints(excluding) == {}


def test_an_answer_that_lost_a_source_to_the_exclusions_is_named_by_its_question_or_the_project() -> None:
    locator = {"quote": "a quote", "status": "needs_review", "source": SOURCE}
    works = [_work(key, claims={"result": {"text": "It works.", "locator": locator}}) for key in ("2020_A", "2020_B")]

    def answer(*keys: str) -> dict[str, Any]:
        return {"text": "Yes.", "sources": [{"work": key, "item": "claims.result"} for key in keys]}

    entries = (("T1", "Lost?", answer("2020_A", "2020_B")), ("T2", "Kept?", answer("2020_A")), ("T3", "Open?", None))
    questions = tuple(
        schema.GuidingQuestion.model_validate({"id": q, "name": name, "task": "t", "description": "d", "answer": given}) for q, name, given in entries
    )
    project = _project(works, {"title": "Demo", "answer": answer("2020_B")}, guiding_questions=questions)
    assert "answers_without_source" not in _hints(project)
    excluding = replace(project, exclusions=(schema.Exclusion(id="2020_B", reason="off topic"),))
    assert _hints(excluding)["answers_without_source"] == (2, ("Demo", "Lost?"))


def test_status_shows_ten_names_per_list_and_points_to_the_check_report(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    keys = tuple(f"2020_K{number:02d}" for number in range(12))
    evidence = {"verified": 0, "unverified": 0, "missing": 0}
    state = status.ProjectStatus(
        works=12,
        with_pdf=0,
        excluded=0,
        resources=0,
        evidence=evidence,
        not_found=keys,
        refused_classifications=dict.fromkeys(keys[:11], ("bad area",)),
        detail_slides=10,
        candidates=None,
        waiting={},
        other_files={},
        per_tier=(),
        per_cluster=(),
        per_question=(),
        per_role=(),
        hints=(status.Hint("works_without_link", 12, keys), status.Hint("no_code_or_weights_links", 12)),
    )
    monkeypatch.setattr(status, "project_status", lambda _folder: state)
    assert cli.main(["status", "--project", "unused"]) == 0
    lines = capsys.readouterr().out.splitlines()
    more = "(all in the check report)"
    assert [line for line in lines if line.startswith("bibliography not found\t")] == [
        *(f"bibliography not found\t{key}" for key in keys[:10]),
        f"bibliography not found\tand 2 more {more}",
    ]
    assert [line for line in lines if line.startswith("classification incomplete\t")][-2:] == [
        f"classification incomplete\t{keys[9]}\tbad area",
        f"classification incomplete\tand 1 more {more}",
    ]
    assert "works with a detail slide: 10" in lines
    assert f"hint\tworks_without_link\t12\t{', '.join(keys[:10])}, and 2 more {more}" in lines
    assert "hint\tno_code_or_weights_links\t12" in lines
