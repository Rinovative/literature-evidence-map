"""Tests of the layout of the diagrams of the connections on an invented project.

Responsibilities:
  - Check over a project with foundations of every size that each connection is shown with its foundation, that no box, text
    or arrow meets another one and that all stay in the room between title and footer
  - Check the slides: an overview and groups for many followers, one slide for some, shared ones for few, the title that
    names what a shared slide holds, the row of bases and resources cut to a list, the works that compare with a
    foundation in groups and as a list beside those that build on it
  - Check that a project without words has no diagram and that a work is found on its own slide first

Design principles:
  - The geometry is checked by rules that hold for every slide, never by coordinates

This module does NOT:
  - Draw a shape (test_outputs_slides) or fill in the words (test_outputs_connections)
"""

import dataclasses
import itertools
from types import MappingProxyType

import pytest
from test_outputs_foundations import CITING, make_works
from test_outputs_xlsx import _write_project

from literature_evidence_map.outputs import outputs_diagrams as diagrams
from literature_evidence_map.outputs import outputs_slides as slides
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

BIG, MID, SMALL, PAIR, MANY = "2010_Big", "2011_Mid", "2012_Small", "2013_Pair", "2014_Many"  # the last one builds on 24 works
KEY = [f"2015_Key{index}" for index in range(4)]  # followers of `BIG` that others build on
LONG = "Wärmeübergangskoeffizientenbestimmungsverfahren im Drehrohr"  # its first word is longer than the narrow lanes


def _links() -> dict[str, list[str]]:
    links: dict[str, list[str]] = {BIG: [], MID: [BIG], SMALL: [MID, BIG], PAIR: []}
    links |= {key: [BIG, *KEY[:index][-1:]] for index, key in enumerate(KEY)}  # each builds on the one before it too
    links |= {f"2016_Other{index:02d}": [BIG] for index in range(24)}
    links |= {f"2017_User{index}{key[-1]}": [key] for key in KEY for index in range(3)}
    links |= {f"2018_Some{index}": [MID] for index in range(8)}
    links |= {f"2019_Few{index}": [SMALL] for index in range(3)}
    return links | {"2020_Last": [PAIR]}


@pytest.fixture(scope="module")
def project(tmp_path_factory: pytest.TempPathFactory) -> store.Project:
    """Return the project of the table above with nine resources of `BIG`, two groups among its followers and one very long word."""
    base = store.load_project(_write_project(tmp_path_factory.mktemp("diagrams") / "project"))
    works = make_works(_links(), gist="Irregular grids")
    for index, key in enumerate(sorted(key for key in works if "Other" in key)):
        relations = works[key].relations
        first = relations[0].model_copy(update={"group": f"Group {index % 2}", "gist": LONG if index == 3 else "Irregular grids"})
        works[key] = works[key].model_copy(update={"relations": [first, *relations[1:]]})
    for key in (key for key in works if "User" in key or "Some" in key):  # twenty works compare with `BIG`, their group from an earlier role
        relations = [
            item.model_copy(update={"role": "compares", "group": "Group 0"}) if item.target == BIG else item for item in works[key].relations
        ]
        works[key] = works[key].model_copy(update={"relations": relations})
    for key in [key for key in works if "Other" in key][:12]:  # twelve compare with `SMALL`, on which three others build
        against = works[key].relations[0].model_copy(update={"id": "r90", "role": "compares", "target": SMALL, "gist": schema.NO_GIST, "group": None})
        works[key] = works[key].model_copy(update={"relations": [*works[key].relations, against]})
    resources = {
        f"data-{index}": schema.Resource.model_validate(
            {
                "key": f"data-{index}",
                "legacy_id": f"data-{index}",
                "name": f"Data {index}",
                "kind": "dataset",
                "description": "d",
                "work_links": [{"id": "l1", "work": BIG, "role": "implements" if index else "uses", "reason": "r", "locator": CITING | {"page": 3}}],
            }
        )
        for index in range(9)
    }
    return dataclasses.replace(base, works=MappingProxyType(works), resources=MappingProxyType(resources))


def _stretched(project: store.Project) -> store.Project:
    """Return the project with a work that builds on 24 others and every text as long as a project may hold it."""
    links = _links()
    more = {MANY: [key for key in links if "Other" in key]} | {f"2021_Fan{index}": [MANY] for index in range(5)}
    more |= {"2022_Ring": ["2023_Loop"], "2023_Loop": ["2022_Ring"]}  # each builds on the other
    full = {f"2024_Full{count}": [key for key in links if "Other" in key][:4] for count in (12, 13)}  # one slide and groups, with as much below
    more |= full | {f"2025_Leaf{index:02d}": [key for key in full if index < int(key[-2:])] for index in range(13)}
    works = {
        key: work.model_copy(
            update={
                "classification": work.classification.model_copy(update={"method_short": f"{key[5:]} {'an invented method ' * 5}".strip()}),
                "display": schema.Display(title="A very long invented title of a paper on irregular grids " * 6),
                "relations": [item.model_copy(update={"gist": LONG, "group": item.group and LONG}) for item in work.relations],
            }
        )
        for key, work in (make_works(links | more, gist=LONG) | dict(project.works)).items()
    }
    resources = {
        key: item.model_copy(
            update={
                "name": "A very long invented name of a dataset on irregular grids " * 6,
                "work_links": [
                    link.model_copy(update={"id": f"l{index}", "work": work}) for index, work in enumerate((BIG, *full)) for link in item.work_links
                ],
            }
        )
        for key, item in project.resources.items()
    }
    return dataclasses.replace(project, works=MappingProxyType(works), resources=MappingProxyType(resources))


def _pages(project: store.Project) -> list[diagrams.Page]:
    return diagrams.layout(project, slides._LABELS["en"], diagrams.Jumps(), lambda work: f"{work.key}.pdf")


def _meet(one: tuple[float, float, float, float], other: tuple[float, float, float, float], slack: float = 0.02) -> bool:
    """Whether two rectangles of left, top, width and height overlap by more than the slack in cm."""
    across = min(one[0] + one[2], other[0] + other[2]) - max(one[0], other[0])
    down = min(one[1] + one[3], other[1] + other[3]) - max(one[1], other[1])
    return across > slack and down > slack


@pytest.mark.parametrize("long", [False, True], ids=["usual", "longest"])
def test_every_connection_is_shown_with_its_foundation_and_nothing_meets_on_a_slide(project: store.Project, *, long: bool) -> None:
    project = _stretched(project) if long else project
    pages = _pages(project)
    shown = {
        (key, foundation)
        for page in pages
        for (foundation,) in (box.keys for box in page.boxes if box.look == "foundation")
        for box in page.boxes
        for key in box.keys
    }
    assert {(key, item.target) for key, work in project.works.items() for item in work.relations if item.role == "extends"} <= shown
    for page in pages:
        areas = [box.area for box in page.boxes]
        texts = [label.area for label in page.labels]
        wide = [(left - 0.05, top, width + 0.1, height) for left, top, width, height in areas]  # an arrow has a width
        lines = [
            (min(a[0], b[0]) - 0.03, min(a[1], b[1]) + 0.03, abs(a[0] - b[0]) + 0.06, abs(a[1] - b[1]) - 0.06)
            for arrow in page.arrows
            for a, b in itertools.pairwise(arrow.points)
            if a[0] == b[0]
        ]
        assert not [pair for pair in itertools.combinations(areas + texts, 2) if _meet(*pair)], page.title
        assert not [(line, area) for line in lines for area in [*wide, *texts] if _meet(line, area)], page.title
        for left, top, width, height in areas + texts:
            assert diagrams.LEFT - 0.01 <= left < left + width <= diagrams.LEFT + diagrams.WIDTH + 0.01
            assert diagrams._TOP - 0.01 <= top < top + height <= diagrams._BOTTOM + 0.01


def test_a_foundation_gets_the_slides_its_followers_need(project: store.Project) -> None:
    pages = _pages(project)
    assert [page.title for page in pages] == ["Big", "Big", "Big", "Mid", "Small", "Key0, Key1, Pair", "Key2, Key3"]  # a pair fills up a slide
    overview, compared, grouped, single, beside = pages[:5]
    looks = [[box.look for box in page.boxes] for page in (overview, grouped, single)]
    assert (looks[0].count("work"), looks[0].count("resource"), looks[0].count("list")) == (5, 5, 5 + 1)  # each list above a work, the last below
    assert overview.boxes[5].paragraphs[0][0].text == "and 4 more"
    upon = next(box for box in overview.boxes if box.look == "list" and box.keys)
    assert upon.paragraphs[1][0].text.endswith(" [missing]")  # a name in a list is marked like an arrow
    bars = [box.paragraphs[1:] for page in pages[:5] for box in page.boxes if box.look == "foundation"]
    counted = "30 extend it \N{MIDDLE DOT} 20 compare with it"
    assert ["".join(text.text for line in bar for text in line) for bar in bars] == [counted] * 3 + [""] * 2  # where no slide shows them all
    heads = [[box.paragraphs[0][0].text for box in page.boxes if box.look == "list"] for page in (compared, grouped, beside)]
    assert heads == [
        ["Compare with it (1/2)", "Compare with it (2/2)", "Group 0"],
        ["Group 1 (1/2)", "Group 1 (2/2)", "Extend it"],
        ["Compare with it"],
    ]
    line = next(box for box in beside.boxes if box.look == "list").paragraphs[1]
    assert "".join(text.text for text in line) == "Other00 (Label Other00 2016) [missing]"  # neither its kind, which the heading says, nor a dash
    assert (looks[2].count("work"), looks[2].count("foundation"), grouped.labels) == (8 + 1 + 1, 1, [])  # with the work it builds on
    told = ["".join(text.text for text in label.texts) for label in single.labels]
    assert told[0] == "extends Irregular grids [missing]"  # what it builds on, a relation without a quote


def test_a_project_without_words_has_no_diagram_and_a_work_is_found_on_the_slide_that_shows_it_best(project: store.Project) -> None:
    places = diagrams.places(_pages(project), 10)
    assert (places[BIG], places[MID], places[KEY[1]]) == (10, 13, 15)  # its own slide, although an earlier one has its box
    assert (places["2018_Some3"], places["2016_Other00"]) == (13, 11)  # its box, although an earlier slide lists its name
    assert set(places) == set(_links())
    assert _pages(dataclasses.replace(project, works=MappingProxyType(make_works(_links())))) == []
