"""Tests of a project's optional architecture extension (`project_architecture.load`) and the test-owned architecture.

Responsibilities:
  - Provide the small test-owned architecture (`write`): two stages and the overall view, three modules in two sections
    with one module's two variants, one route, a lane diagram with two parts and one figure that all three views name
  - Check that `load` reads the document, the figure of each stage and of the overall view and the lane diagram, and that
    a shape violation, a missing figure file, a signal colour that lacks a value, a signal key off its pattern, a signal
    reference to an undefined family, a section without a family, a module that no stage adds, a module or variant with
    works but no template and a template its variant does not link are each reported with their field and yield no
    extension, and that a figure path naming an existing file outside `records/architecture/` (absolute or through `..`)
    is refused with its field
  - Check that `crowded_arrows` names each kind of crowded arrow of a drawing and none of a route its view hides

Design principles:
  - The document is built as data and written as JSON, so a test changes one field of it without a fixture file

This module does NOT:
  - Test the store's diagnostic, the payload or the page (test_outputs_build, test_outputs_graph_page)
"""

import dataclasses
import json
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import pytest

from literature_evidence_map.project import project_architecture as architecture

FIGURE = '<svg viewBox="0 0 120 30"><g class="node"><path d="M1 1H60V29H1Z"/><text x="8" y="19">Stufe</text></g></svg>'
LANES = (
    '<svg class="builtGrouped" viewBox="0 0 220 40">'
    '<g class="node" data-parts="M1" data-signal-family="data"><rect x="1" y="1" width="69" height="30"/>'
    '<text x="6" y="20"><tspan>Kern</tspan><tspan></tspan></text></g>'
    '<g class="edge" data-parts="M1 M3"><path d="M70 16H140"/></g>'
    '<g class="node" data-parts="M3"><path d="M140 1H210V31H140Z"/><text x="146" y="20"><tspan>Zusatz</tspan></text></g></svg>'
)


def document(works: Sequence[str]) -> dict[str, Any]:
    """Return the test-owned architecture linking the first work to every module and the second to the second variant, the first to none."""
    first, second = works[0], works[-1]

    def master(width: float) -> dict[str, Any]:
        return {
            "frame": [0, 0, width, 300],
            "sections": [
                {
                    "i": 0,
                    "x": 10,
                    "y": 10,
                    "w": 300,
                    "h": 120,
                    "items": [["M1", 20, 40, 120], ["M2", 160, 40, 130]],
                    "variants": [["M2-0", 160, 80, 60], ["M2-1", 230, 80, 60]],
                },
                {"i": 1, "x": 360, "y": 10, "w": 200, "h": 120, "items": [["M3", 370, 40, 150]], "variants": []},
            ],
            "paths": {"0-1": [[310, 54], [360, 54]]},
            "underpass": [0, 0],
        }

    stage = {
        "description": "Erste Stufe.",
        "question": "Was trägt?",
        "important_when": "Wichtig, wenn es trägt.",
        "figure": "architecture/figures/S.svg",
    }
    return {
        "modules": {
            "M1": {"name": "Kern", "label": "Kern", "purpose": "Trägt alles.", "works": [first]},
            "M2": {"name": "Wahl", "label": "Wahl", "purpose": "Wählt.", "works": [first, second]},
            "M3": {"name": "Zusatz", "label": "Zusatz", "purpose": "Ergänzt.", "works": [first]},
        },
        "core": ["M1"],
        "requires": {"M3": ["M2"]},
        "variants": {"M2": [["A", "Variante A", []], ["B", "Variante B", [second]]]},
        "sections": [
            {
                "title": "Grundgerüst",
                "optional": False,
                "modules": ["M1", "M2"],
                "signals": ["data", "clock"],
                "arrows": [{"from": "M1", "to": "M2", "title": "Kern zu Wahl", "signal": "data"}],
            },
            {"title": "Ergänzung", "optional": True, "modules": ["M3"], "signals": ["clock"]},
        ],
        "stages": [
            {
                **stage,
                "id": "S1",
                "label": "Start",
                "ids": ["M1", "M2"],
                "added": ["M1", "M2"],
                "added_choices": ["M2-0"],
                "visible_choices": ["M2-0"],
                "copy": "Der Kern wählt A.",
            },
            {
                **stage,
                "id": "S2",
                "label": "Ausbau",
                "ids": ["M1", "M2", "M3"],
                "added": ["M3"],
                "added_choices": ["M2-1"],
                "visible_choices": ["M2-0", "M2-1"],
                "copy": "Der Zusatz ergänzt.",
            },
        ],
        "overall": {"description": "Alles.", "copy": "Kern, Wahl und Zusatz zusammen.", "figure": "architecture/figures/S.svg"},
        "base": {"copy": "Grundpfad.", "scopes": ["M1"]},
        "basis": {
            "M1": {first: "Vorlage des Kerns."},
            "M2-1": {second: "Vorlage von B."},
            "M3": {first: "Vorlage des Zusatzes."},
        },
        "project": {"M3": "Im Projekt später."},
        "routes": [{"from": 0, "to": 1, "source": "M2", "target": "M3", "title": "Wahl zu Zusatz", "main": True, "signal": "clock"}],
        "masters": {"desktop": master(600), "portrait": master(580)},
        "signals": {  # test-owned keys and colours, none of them the first project's
            "data": {"name": "Daten", "colour": {"light": "#0b5d8c", "dark": "#8fd3ff"}, "glyph": '<path d="M1 8H15"/>'},
            "clock": {"name": "Takt", "colour": {"light": "#7a3e9d", "dark": "#e0b8ff"}, "glyph": '<circle cx="8" cy="8" r="6"/>'},
        },
    }


def write(folder: Path, works: Sequence[str], change: Callable[[dict[str, Any]], None] = lambda _: None) -> None:
    """Write the test-owned architecture into a project folder after `change` edited its document."""
    data = document(works)
    change(data)
    (folder / "records" / "architecture" / "figures").mkdir(parents=True)
    (folder / "records" / "architecture" / "figures" / "S.svg").write_text(FIGURE, encoding="utf-8")
    (folder / "records" / "architecture" / "lanes.svg").write_text(LANES, encoding="utf-8")
    (folder / architecture.FILE).write_text(json.dumps(data), encoding="utf-8")


def test_load_reads_the_document_each_stage_figure_and_the_lanes(tmp_path: Path) -> None:
    write(tmp_path, ["w1", "w2"])
    errors: list[str] = []
    extension = architecture.load(tmp_path, {"w1", "w2"}, errors)
    assert errors == []
    assert extension is not None
    assert [stage.id for stage in extension.document.stages] == ["S1", "S2"]
    assert extension.figures == {"S1": FIGURE, "S2": FIGURE, "all": FIGURE}
    assert extension.lanes == LANES


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda data: data["modules"]["M1"].update(colour="red"), "records/architecture.json: modules.M1.colour: Extra inputs are not permitted"),
        (
            lambda data: data["stages"][1].update(figure="architecture/figures/gone.svg"),
            "records/architecture.json: stages[1].figure: 'architecture/figures/gone.svg' is no file inside the project",
        ),
        (
            lambda data: data["signals"]["clock"].update(colour={"light": "#7a3e9d"}),
            "records/architecture.json: signals.clock.colour.dark: Field required",
        ),
        (
            lambda data: data["signals"].update({"Audio": data["signals"]["clock"]}),
            "records/architecture.json: signals.Audio.[key]: String should match pattern '^[a-z][a-z0-9_-]{0,31}$'",
        ),
        (
            lambda data: data["sections"][0].update(signals=["data", "audio"]),
            "records/architecture.json: sections[0].signals: 'audio' is not a signal family",
        ),
        (
            lambda data: data["sections"][1].update(signals=[]),
            "records/architecture.json: sections.1.signals: Tuple should have at least 1 item after validation, not 0",
        ),
        (
            lambda data: data["stages"][1].update(added=[]),
            "records/architecture.json: stages: 'M3' is added by no stage",
        ),
        (
            lambda data: data["stages"][1].update(id="all"),
            "records/architecture.json: stages[1].id: 'all' is the id of the overall view",
        ),
        (
            lambda data: data["sections"][0]["arrows"][0].update(signal="audio"),
            "records/architecture.json: sections[0].arrows[0].signal: 'audio' is not a signal family",
        ),
        (
            lambda data: data["basis"].pop("M3"),
            "records/architecture.json: basis: 'M3' links works but names none of them as its implementation template",
        ),
        (
            lambda data: data["variants"]["M2"][0][2].append("w1"),
            "records/architecture.json: basis: 'M2-0' links works but names none of them as its implementation template",
        ),
        (
            lambda data: data["basis"].update({"M2-1": {"w1": "Vorlage einer anderen Variante."}}),
            "records/architecture.json: basis.M2-1: 'w1' is not a work its module and it link",
        ),
        (
            lambda data: data["routes"][0].update(signal="audio"),
            "records/architecture.json: routes[0].signal: 'audio' is not a signal family",
        ),
    ],
    ids=[
        "shape",
        "figure",
        "colour",
        "key",
        "section-signal",
        "section-without-signal",
        "module-without-stage",
        "stage-named-overall",
        "arrow-signal",
        "module-without-template",
        "variant-without-template",
        "template-not-linked",
        "route-signal",
    ],
)
def test_a_violation_is_reported_with_its_field_and_yields_no_extension(
    tmp_path: Path, change: Callable[[dict[str, Any]], None], message: str
) -> None:
    write(tmp_path / "project", ["w1", "w2"], change)
    errors: list[str] = []
    assert architecture.load(tmp_path / "project", {"w1", "w2"}, errors) is None
    assert errors == [message]


@pytest.mark.parametrize("where", ["stages[1].figure", "overall.figure"])
@pytest.mark.parametrize("kind", ["absolute", "parent"])
def test_a_figure_outside_the_architecture_folder_is_reported_like_a_missing_one(tmp_path: Path, where: str, kind: str) -> None:
    folder = tmp_path / "project"
    outside = folder / "records" / "secret.svg"  # an existing file, so only its place refuses it
    named = str(outside) if kind == "absolute" else "architecture/../secret.svg"  # a figure path is relative to records/

    def change(data: dict[str, Any]) -> None:
        if where.startswith("stages"):
            data["stages"][1]["figure"] = named
        else:
            data["overall"]["figure"] = named

    write(folder, ["w1", "w2"], change)
    outside.write_text(FIGURE, encoding="utf-8")
    assert (folder / "records" / named).resolve() == outside.resolve()  # either kind names that file
    errors: list[str] = []
    assert architecture.load(folder, {"w1", "w2"}, errors) is None
    assert errors == [f"records/architecture.json: {where}: {named!r} lies outside records/architecture/"]


@pytest.mark.parametrize(
    ("back", "when", "lanes", "found"),
    [
        ([[360, 80], [310, 80]], None, LANES, []),  # the way back in a line of its own
        ([[360, 80], [320, 80], [320, 90], [310, 90]], None, LANES, ["1-0: 10 < 16"]),  # a bend right before the tip
        ([[360, 62], [310, 62]], None, LANES, ["0-1 + 1-0: 8 < 12"]),  # two arrows at one place of a section
        ([[360, 80], [340, 80], [340, 50], [330, 50], [330, 100], [310, 100]], None, LANES, ["0-1 + 1-0: 4 < 6"]),  # side by side for a stretch
        ([[360, 62], [310, 62]], {"lacks": ["M1"]}, LANES, []),  # no view shows it
        ([[360, 80], [320, 80], [320, 90], [310, 90]], {"no_choices": ["M2-1"]}, LANES, ["1-0: 10 < 16"]),  # the stage without the variant's module
        ([[360, 80], [330, 80], [310, 80]], None, LANES.replace("M70 16H140", "H70 V16"), []),  # straight on; a path without a start
        ([[360, 80]], None, LANES, []),  # a point
        ([[360, 80], [310, 80]], None, LANES.replace("M70 16H140", "M70 16H130V24H140"), ["lanes M1 M3: 10 < 16"]),
    ],
)
def test_crowded_arrows_names_the_arrows_a_view_shows_too_close(
    tmp_path: Path, back: list[list[int]], when: dict[str, Any] | None, lanes: str, found: list[str]
) -> None:
    def add(data: dict[str, Any]) -> None:
        data["stages"][1]["ids"] = ["M1", "M3"]
        data["routes"].append({"from": 1, "to": 0, "source": "M3", "target": "M1", "title": "Zurück", "when": when})
        for master in data["masters"].values():
            master["paths"]["1-0"] = back

    write(tmp_path, ["w1", "w2"], add)
    errors: list[str] = []
    extension = architecture.load(tmp_path, {"w1", "w2"}, errors)
    assert errors == []
    assert extension is not None
    expected = [name if name.startswith("lanes") else f"{drawing} {name}" for name in found for drawing in ("desktop", "portrait")]
    assert architecture.crowded_arrows(dataclasses.replace(extension, lanes=lanes)) == tuple(dict.fromkeys(expected))


def test_a_line_two_routes_share_needs_room_for_both_beside_it(tmp_path: Path) -> None:
    def add(data: dict[str, Any]) -> None:
        data["routes"].append({"from": 0, "to": 1, "source": "M1", "target": "M3", "title": "Kern zu Zusatz"})
        for master in data["masters"].values():
            master["paths"]["0-1"] = [[310, 54], [330, 54]]  # enough for one arrow

    write(tmp_path, ["w1", "w2"], add)
    extension = architecture.load(tmp_path, {"w1", "w2"}, [])
    assert extension is not None
    assert architecture.crowded_arrows(extension) == ("desktop 0-1: 20 < 22", "portrait 0-1: 20 < 22")
