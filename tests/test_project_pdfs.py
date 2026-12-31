"""Tests of the lookup of a project's PDFs below `pdfs/` and of their filing into the folders of the sorting.

Responsibilities:
  - Check the lookup: every regular file below `pdfs/` by name, a linked folder not entered and a linked file skipped,
    no `pdfs/` giving none, and two files of one name refused with both paths
  - Check the filing: the PDFs of a cluster, a sub-theme with a tier that is not core and a work without cluster moved
    where the sorting puts them, an emptied folder removed, a file of no work and a record without file left alone, a
    second run moving nothing, a taxonomy change moving again; the PDF of an excluded work kept out of the folder that is
    passed on, found there and brought back with its work; and an occupied target refusing before anything moves
  - Check the check before a writer's first write (`filing_problem`): a PDF still to write blocked at its own place
    or at the place it then moves to, none without such an entry

Design principles:
  - The records are built in memory as a `project_store.Project` and the files written in a temporary folder; the
    filing reads only `pdfs/`

This module does NOT:
  - Test the folder names of the sorting (test_project_sorting) or the writers that call the filing (their own tests)
"""

import dataclasses
from pathlib import Path

import pytest

from literature_evidence_map.common import common_paths as paths
from literature_evidence_map.project import project_pdfs as pdfs
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

CLUSTERS = (
    schema.TopicCluster(key="noise", label="Rauschen", short="Rauschen"),
    schema.TopicCluster(key="flow", label="Strömung", short="Strömung"),
    schema.TopicCluster(key="flow-a", label="Wirbel", short="Wirbel", parent="flow"),
)
TIERS = [
    schema.Tier(key="K", label="Kern", description="d", core=True),
    schema.Tier(key="V", label="Vergleich", description="d", core=False),
]
ALPHA, BETA, GAMMA, DELTA = "2020_Alpha", "2021_Beta", "2022_Gamma", "2023_Delta"


def _work(key: str, cluster: str | None, tier: str | None) -> schema.Work:
    metadata = {"title": key, "citation_label": f"{key} (2020)", "pdf": {"name": f"{key}.pdf"}}
    data = {"key": key, "legacy_id": key, "metadata": metadata, "display": {"title": key}}
    return schema.Work.model_validate(data | {"classification": {"core": False, "cluster": cluster, "tier": tier}})


def _project(clusters: tuple[schema.TopicCluster, ...] = CLUSTERS) -> store.Project:
    """Return Alpha in a cluster (core tier), Beta in a sub-theme (tier V), Gamma without cluster and Delta without its file."""
    weights = schema.EdgeTypeWeights(cites=1, compares=1, uses=1, extends=1, hierarchy=1, block=1, describes=1, refers=1)
    settings = schema.ProjectSettings(schema_version=3, title="T", language="de", search_allowed=False, edge_type_weights=weights, tiers=TIERS)
    works = [_work(ALPHA, "noise", "K"), _work(BETA, "flow-a", "V"), _work(GAMMA, None, "K"), _work(DELTA, "noise", "K")]
    return store.Project(settings, store.Taxonomy((), clusters, (), (), (), (), ()), {work.key: work for work in works}, {})


def _files(folder: Path) -> dict[str, str]:
    """Return every file and link below `pdfs/` by its path relative to `pdfs/`, with its content."""
    root = paths.pdfs(folder)
    return {
        path.relative_to(root).as_posix(): path.read_text(encoding="utf-8") for path in sorted(root.rglob("*")) if path.is_file() or path.is_symlink()
    }


def _write(folder: Path, relative: str, text: str) -> None:
    path = paths.pdfs(folder) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_the_lookup_finds_every_regular_file_below_pdfs_without_following_links(tmp_path: Path) -> None:
    assert pdfs.pdf_files(tmp_path) == {}  # no pdfs/
    _write(tmp_path, "a.pdf", "a")
    _write(tmp_path, "01_X/02.01_Y/b.pdf", "b")
    _write(tmp_path.parent / f"{tmp_path.name}-outside", "c.pdf", "c")
    (paths.pdfs(tmp_path) / "linked").symlink_to(paths.pdfs(tmp_path.parent / f"{tmp_path.name}-outside"), target_is_directory=True)
    (paths.pdfs(tmp_path) / "d.pdf").symlink_to(paths.pdfs(tmp_path) / "a.pdf")
    assert pdfs.pdf_files(tmp_path) == {"a.pdf": paths.pdfs(tmp_path) / "a.pdf", "b.pdf": paths.pdfs(tmp_path) / "01_X" / "02.01_Y" / "b.pdf"}
    _write(tmp_path, "02_Z/a.pdf", "again")
    home = tmp_path.name  # paths in a message are relative to the project folder, through the folder of its name
    with pytest.raises(ValueError, match=rf"share the name a\.pdf: {home}/pdfs/a\.pdf and {home}/pdfs/02_Z/a\.pdf"):
        pdfs.pdf_files(tmp_path)


def test_the_filing_moves_each_pdf_into_its_folder_removes_emptied_folders_and_moves_again_after_a_taxonomy_change(tmp_path: Path) -> None:
    _write(tmp_path, f"{ALPHA}.pdf", "alpha")
    _write(tmp_path, f"stale/{BETA}.pdf", "beta")  # alone in its folder
    _write(tmp_path, f"old/{GAMMA}.pdf", "gamma")
    _write(tmp_path, "old/notes.pdf", "foreign")  # a file of no work
    assert pdfs.file_pdfs(tmp_path, _project()) == 3
    filed = {
        f"01_Rauschen/{ALPHA}.pdf": "alpha",
        f"02_Stroemung/02.01_Wirbel/V/{BETA}.pdf": "beta",
        f"{GAMMA}.pdf": "gamma",
        "old/notes.pdf": "foreign",
    }
    assert _files(tmp_path) == filed
    assert not (paths.pdfs(tmp_path) / "stale").exists()
    assert pdfs.file_pdfs(tmp_path, _project()) == 0  # a second run moves nothing
    assert pdfs.file_pdfs(tmp_path, _project((CLUSTERS[1], CLUSTERS[2], CLUSTERS[0]))) == 2  # the clusters reordered
    assert set(_files(tmp_path)) == {f"02_Rauschen/{ALPHA}.pdf", f"01_Stroemung/01.01_Wirbel/V/{BETA}.pdf", f"{GAMMA}.pdf", "old/notes.pdf"}
    assert sorted(path.name for path in paths.pdfs(tmp_path).iterdir()) == ["01_Stroemung", "02_Rauschen", f"{GAMMA}.pdf", "old"]


def test_the_pdf_of_an_excluded_work_leaves_the_folder_that_is_passed_on_and_comes_back_with_it(tmp_path: Path) -> None:
    _write(tmp_path, f"01_Rauschen/{ALPHA}.pdf", "alpha")
    out = dataclasses.replace(_project(), exclusions=(schema.Exclusion(id=ALPHA, reason="by the maker"),))
    assert pdfs.file_pdfs(tmp_path, out) == 1
    kept = tmp_path / paths.LEFT_OUT / f"{ALPHA}.pdf"
    assert (_files(tmp_path), pdfs.pdf_files(tmp_path)) == ({}, {f"{ALPHA}.pdf": kept})
    assert (pdfs.file_pdfs(tmp_path, out), pdfs.file_pdfs(tmp_path, _project())) == (0, 1)
    assert (_files(tmp_path), kept.parent.exists()) == ({f"01_Rauschen/{ALPHA}.pdf": "alpha"}, False)


def test_an_occupied_target_refuses_the_filing_before_anything_moves(tmp_path: Path) -> None:
    _write(tmp_path, f"{ALPHA}.pdf", "alpha")
    _write(tmp_path, f"{BETA}.pdf", "beta")
    (paths.pdfs(tmp_path) / "02_Stroemung" / "02.01_Wirbel" / "V" / f"{BETA}.pdf").mkdir(parents=True)  # a folder holds Beta's place
    with pytest.raises(FileExistsError, match=rf"pdfs/02_Stroemung/02\.01_Wirbel/V/{BETA}\.pdf"):
        pdfs.file_pdfs(tmp_path, _project())
    assert _files(tmp_path) == {f"{ALPHA}.pdf": "alpha", f"{BETA}.pdf": "beta"}  # Alpha's free move was not made either


def test_the_check_before_the_writes_counts_each_pdf_to_write_at_its_place_and_its_move(tmp_path: Path) -> None:
    project = _project()
    assert pdfs.filing_problem(tmp_path, project, [f"{DELTA}.pdf"]) is None  # no pdfs/ yet: nothing blocks
    (paths.pdfs(tmp_path) / "01_Rauschen" / f"{DELTA}.pdf").mkdir(parents=True)  # where Delta's PDF, once written, moves to
    assert pdfs.filing_problem(tmp_path, project) is None  # Delta has no file yet, so no move
    problem = pdfs.filing_problem(tmp_path, project, [f"{DELTA}.pdf"])
    assert problem is not None
    assert problem.endswith(f": {tmp_path.name}/pdfs/01_Rauschen/{DELTA}.pdf")
    (paths.pdfs(tmp_path) / f"{GAMMA}.pdf").mkdir()  # the place a new Gamma PDF is written to
    assert pdfs.filing_problem(tmp_path, project, [f"{GAMMA}.pdf"]) == problem.replace(f"01_Rauschen/{DELTA}.pdf", f"{GAMMA}.pdf")
