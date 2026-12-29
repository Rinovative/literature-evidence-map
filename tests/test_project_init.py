"""Tests of `init`: the empty template of a new project folder and its all-or-nothing creation.

Responsibilities:
  - Check that `init` (through the command line) writes a project that loads with the given title and language, the
    reference edge weights, empty taxonomy files, the working folders, an empty candidate ledger and no exclusion, and leaves no
    staging folder
  - Check that `init` creates exactly the entries of the layout, for a name of the most characters: `inbox/`, `records/`
    and the folder of the project's name at the root, in that folder `outputs/` and `pdfs/`, and in `records/` the
    settings and the folders the commands write into
  - Check that an existing path, an empty folder included, refuses and stays as it was
  - Check that the staging folder a killed run left goes with the next creation of the same name, and only that one
  - Check that a name that is no plain word chain or too long refuses before anything is written, a name starting with
    a dot, which could look like a staging folder, among them
  - Check that a parent on a file system outside `common.locks.LOCAL_TYPES` refuses through the command line with the
    writers' `LockError` text and creates nothing

Design principles:
  - The project is read back through `load_project` and the ledger's `load`, the readers the other commands use
  - The mount table is a file of the test outside `tmp_path` naming the root as local (or as NFS), so the check gives
    the same answer on any machine

This module does NOT:
  - Test the store's validation or the other commands on the new project
"""

import dataclasses
from pathlib import Path

import pytest

from literature_evidence_map import cli, common
from literature_evidence_map.project import project_candidates as candidates
from literature_evidence_map.project import project_init as init
from literature_evidence_map.project import project_store as store


@pytest.fixture(autouse=True)
def mounts(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the mount table at a file outside `tmp_path` naming the root as ext4, so the parent counts as local on any machine."""
    table = tmp_path_factory.mktemp("mounts") / "mounts"
    table.write_text("rootfs / ext4 rw 0 0\n", encoding="utf-8")
    monkeypatch.setattr(common.locks, "MOUNTS", table)
    return table


def test_init_writes_a_project_that_loads(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    folder = tmp_path / "demo"
    assert cli.main(["init", "--project", str(folder), "--title", "Demo literature", "--language", "de"]) == 0
    project = store.load_project(folder)
    settings = project.settings
    assert (settings.schema_version, settings.title, settings.language) == (3, "Demo literature", "de")
    assert (settings.outputs, settings.search_allowed, settings.tiers, settings.matrices) == (["html", "xlsx", "pptx"], True, [], [])
    assert settings.edge_type_weights.model_dump() == dict(init.EDGE_TYPE_WEIGHTS)
    assert all(getattr(project.taxonomy, field.name) == () for field in dataclasses.fields(project.taxonomy))
    taxonomy = ("aspects", "building_blocks", "guiding_questions", "keywords", "method_families", "method_groups", "topic_clusters")
    assert sorted(path.name for path in (folder / "records" / "taxonomy").iterdir()) == [f"{name}.yaml" for name in taxonomy]
    assert (candidates.load(folder, project.exclusions), project.exclusions) == (candidates.Ledger({}), ())
    assert [path.name for path in tmp_path.iterdir()] == ["demo"]  # no staging folder left
    assert "next:" in capsys.readouterr().out


def test_init_creates_exactly_the_entries_of_the_layout(tmp_path: Path) -> None:
    folder = tmp_path / ("9-A_" + "b" * 30)  # 34 characters, a digit first
    init.init_project(folder, "Demo", "en")
    assert sorted(path.name for path in folder.iterdir()) == [folder.name, "inbox", "records"]
    assert sorted(path.name for path in (folder / folder.name).iterdir()) == ["outputs", "pdfs"]
    assert sorted(path.name for path in (folder / "records").iterdir()) == [
        "candidates",
        "exclusions.yaml",
        "fetched",
        "project.yaml",
        "reading",
        "reports",
        "resources",
        "taxonomy",
        "translations",
        "works",
    ]


def test_init_removes_what_a_killed_run_of_the_same_name_left(tmp_path: Path) -> None:
    (tmp_path / ".demo.init-k1ll3d_0" / "demo" / "records").mkdir(parents=True)
    (tmp_path / ".demo.init-notes" / "draft").mkdir(parents=True)  # no staging folder
    (tmp_path / ".demo2.init-k1ll3d_0").mkdir()
    init.init_project(tmp_path / "demo", "Demo", "en")
    assert sorted(path.name for path in tmp_path.iterdir()) == [".demo.init-notes", ".demo2.init-k1ll3d_0", "demo"]


@pytest.mark.parametrize(
    "name", [".demo.init-notes", "_demo", "my birds", "a" * 35, "Inbox"], ids=["leftover", "first", "character", "length", "taken"]
)
def test_init_refuses_a_name_that_is_no_short_plain_word_chain(tmp_path: Path, name: str) -> None:
    with pytest.raises(ValueError, match="a project's name is 1 to 34"):
        init.init_project(tmp_path / name, "Notes", "en")
    assert list(tmp_path.iterdir()) == []


def test_init_refuses_an_existing_path(tmp_path: Path) -> None:
    folder = tmp_path / "demo"
    folder.mkdir()
    with pytest.raises(FileExistsError, match="exists"):
        init.init_project(folder, "Demo", "en")
    assert (list(folder.iterdir()), [path.name for path in tmp_path.iterdir()]) == ([], ["demo"])


def test_init_refuses_a_parent_on_no_local_file_system_before_anything_is_created(
    tmp_path: Path, mounts: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    mounts.write_text("server:/export / nfs4 rw 0 0\n", encoding="utf-8")
    with pytest.raises(common.locks.LockError) as refused:
        common.locks.require_local(tmp_path)  # the refusal every writer of the project would give
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["init", "--project", str(tmp_path / "demo"), "--title", "Demo", "--language", "en"])
    assert exit_info.value.code == 1
    assert capsys.readouterr().err == f"init failed: {refused.value}\n"
    assert list(tmp_path.iterdir()) == []  # neither the folder nor a staging folder
