"""Tests of the words of the diagrams: the steps of `connect` on an invented project.

Responsibilities:
  - Check the steps: the connections listed under their foundation with kind, name and sentence, the answers written into
    the works' records, both files gone at the end; what `build` is told is missing
  - Check what becomes of an answer: filed, refused with its reason and listed again, a line of no connection, which stays, or
    one to words filed before, which stay
  - Check the groups of a foundation with many followers: asked, refused when missing, and those in use named

Design principles:
  - The project is the enriched one of test_outputs_xlsx, in which Beta extends Alpha, Gamma uses Alpha and adopts from Beta
    and Alpha compares with Beta

This module does NOT:
  - Lay out or draw a diagram (test_outputs_diagrams)
"""

from pathlib import Path
from typing import Any

import pytest
from test_outputs_xlsx import ALPHA, BETA, GAMMA, _edit_work, _enrich, _write_project

from literature_evidence_map.outputs import outputs_connections as connections
from literature_evidence_map.outputs import outputs_foundations as foundations
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

LIST, ANSWERS = Path("records/connections.txt"), Path("records/connections.answer.txt")


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """Return the project on disk."""
    return _enrich(_write_project(tmp_path / "project"))


def _listed(project: Path) -> dict[str, list[str]]:
    """Return the open file below its instructions: each foundation's line with those of its connections."""
    found: dict[str, list[str]] = {}
    for line in (project / LIST).read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            found[line] = []
        elif found:
            found[[*found][-1]].append(line)
    return found


def _answer(project: Path, *lines: str) -> None:
    (project / ANSWERS).write_text("\n".join(lines) + "\n", encoding="utf-8")


def _words(project: Path) -> dict[tuple[str, str], tuple[str | None, str | None]]:
    works = store.load_project(project).works.values()
    return {(work.key, relation.target): (relation.gist, relation.group) for work in works for relation in work.relations if relation.gist}


def test_the_connections_are_listed_answered_and_filed_until_nothing_is_open(project: Path) -> None:
    left = connections.connect(project)
    assert (left.file, left.open, left.filed) == (project.resolve() / LIST, 4, 0)
    alpha, beta = _listed(project).values()
    marks = [line.split("\t")[0] for line in (*alpha, *beta)]
    assert [line.split("\t")[1:] for line in (*alpha, *beta)] == [
        ["+ Beta 2021", "Detail extends."],
        ["- Gamma 2022", "Detail uses."],
        ["- Gamma 2022", "Detail adopts."],
        ["= GridNet (Alpha 2020)", "Detail compares."],
    ]
    assert connections.missing(store.load_project(project)) == 0  # no connection has words: the project has no diagrams
    _answer(project, f"{marks[0]}\t Irregular grids ", f"{marks[1]}\tAll 47 cases", f"{marks[2]}\t-", f"{marks[3]}\t-", "zzzz\tNowhere")
    left = connections.connect(project)
    assert (left.open, left.filed, [*left.unused]) == (2, 2, ["zzzz\tNowhere"])
    assert left.refused[f"{marks[1]} All 47 cases"] == "the sentence does not hold the numbers 47"
    assert "only a comparison may stand without words" in left.refused[f"{marks[2]} -"]
    again = _listed(project)
    assert [line.split("\t")[0] for lines in again.values() for line in lines if not line.startswith("! ")] == marks[1:3]  # they keep their marks
    assert "! the sentence does not hold the numbers 47 \N{MIDDLE DOT} was: All 47 cases" in next(iter(again.values()))
    assert (project / ANSWERS).read_text(encoding="utf-8") == "zzzz\tNowhere\n"
    assert connections.missing(store.load_project(project)) == 2
    _answer(project, f"{marks[0]}\tToo late", f"{marks[1]}\tFirst words", f"{marks[1]}\tTraining data", f"{marks[2]}\t{'x' * 61}")
    left = connections.connect(project)
    assert ([*left.refused], [*left.unused]) == ([f"{marks[2]} {'x' * 61}"], [f"{marks[0]}\tToo late"])  # words once filed stay
    assert next(iter(left.refused.values())).startswith("words: ")
    _edit_work(project, GAMMA, lambda work: work["relations"][1].update(detail="Another sentence."))
    _answer(project, f"{marks[2]}\tLoss function")
    assert [*connections.connect(project).unused] == [f"{marks[2]}\tLoss function"]  # an answer to the former sentence
    marks[2] = next(iter(_listed(project).values()))[0].split("\t")[0]
    _answer(project, f"{marks[2]}\tLoss function\tA group nobody asked")
    listed, answered = ((project / name).read_bytes() for name in (LIST, ANSWERS))
    connections.connect(project)
    (project / LIST).write_bytes(listed)  # as an interruption between the records and the list leaves them
    (project / ANSWERS).write_bytes(answered.replace(b"Loss", b"Other"))
    left = connections.connect(project)
    assert (left.file, left.open, (project / LIST).exists(), (project / ANSWERS).exists()) == (None, 0, False, False)
    assert _words(project) == {
        (BETA, ALPHA): ("Irregular grids", None),
        (GAMMA, ALPHA): ("Training data", None),
        (GAMMA, BETA): ("Loss function", None),
        (ALPHA, BETA): (schema.NO_GIST, None),
    }
    assert connections.missing(store.load_project(project)) == 0


def test_an_answer_given_before_a_relation_got_another_target_meets_no_connection(project: Path) -> None:
    connections.connect(project)
    _, (line, _) = _listed(project).values()  # Gamma adopts from Beta
    mark = line.split("\t")[0]

    def turned(work: dict[str, Any]) -> None:
        uses, adopts = work["relations"]
        uses["target"], adopts["target"] = adopts["target"], uses["target"]

    _edit_work(project, GAMMA, turned)
    _answer(project, f"{mark}\tLoss function")
    left = connections.connect(project)
    assert (left.filed, [*left.unused]) == (0, [f"{mark}\tLoss function"])


def test_a_foundation_with_many_followers_asks_for_groups_and_names_those_in_use(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(foundations, "MANY", 1)

    def grouped(work: dict[str, Any]) -> None:
        for relation in work["relations"]:
            relation.update(gist="Irregular grids", group="Other geometries")

    _edit_work(project, BETA, grouped)
    connections.connect(project)
    (alpha, lines), (beta, _) = _listed(project).items()  # one work builds on Beta, another only compares with it
    assert (alpha.endswith("[groups: Other geometries]"), "[groups" in beta, len(lines)) == (True, False, 1)
    mark = lines[0].split("\t")[0]
    _answer(project, f"{mark}\tTraining data")
    assert connections.connect(project).refused == {f"{mark} Training data": "the group is missing"}
    _edit_work(project, GAMMA, lambda work: work["relations"][0].update(gist="Filed words"))  # when the foundation had few followers
    _answer(project, f"{mark}\tTraining data\tOther geometries")
    assert connections.connect(project).filed == 1
    assert _words(project)[GAMMA, ALPHA] == ("Filed words", "Other geometries")
