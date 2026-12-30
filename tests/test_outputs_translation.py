"""Tests of the translation of a project's own texts: the steps of `translate` and the project in its second language.

Responsibilities:
  - Offer `german_project`, the enriched project of test_outputs_xlsx in German with an architecture, a drawing text of two
    lines and two sentences that differ only in a work's label and title, and `answer`, the filled answer files, to the
    tests of the build
  - Check the steps: the table of names and recurring words alone and first, then the texts under their work's heading with
    the filed names that occur; an unanswered file that stays as it is; the end with nothing open
  - Check what becomes of an answer: filed, refused with its problem and open again, missing and still open, or a line of no
    text, which stays in its answer file; an answer that breaks a rule of its field or repeats another name; a pair edited
    by hand, one of an excluded work and one the project no longer holds
  - Check the hint of a term translated otherwise, and that a drawing and a sentence with stored strings are put together again

Design principles:
  - The project is written once and copied per test; the filler reverses the letters of every word, so it is one-to-one

This module does NOT:
  - Test the outputs of the second language (test_outputs_build) or which fields are marked (test_project_schema)
"""

import json
import re
import shutil
from collections.abc import Callable, Mapping
from pathlib import Path

import pytest
import test_project_architecture as architecture
from test_outputs_xlsx import ALPHA, BETA, GAMMA, SETTINGS, VERIFIED, _edit_work, _enrich, _exclude, _write_project

from literature_evidence_map.common import common_locks as locks
from literature_evidence_map.outputs import outputs_translation as translation
from literature_evidence_map.project import project_store as store

OPEN, FILED = Path("records/translations/open"), Path("records/translations/en.json")
LISTED = "{t1} führt «{t2}» im Verzeichnis auf."


def filler(text: str) -> str:
    """Return the text with the letters of every word of three or more reversed."""
    return re.sub(r"[^\W\d_]{3,}", lambda match: match[0][::-1], text)


def german_project(folder: Path) -> Path:
    """Write the test project in German (module Responsibilities)."""
    _enrich(_write_project(folder, language="de"), language="de", outputs=["html", "xlsx", "pptx"], aspects_label="Aspekte")
    for key, name in ((ALPHA, "Alpha 2020"), (BETA, "Beta 2021")):
        claim = {"text": f"{name} führt «Title {name}» im Verzeichnis auf.", "locator": VERIFIED}
        _edit_work(folder, key, lambda work, claim=claim: work["claims"].update(limit=claim))
    _edit_work(folder, ALPHA, lambda work: work["links"]["weights"][0].update(label="Gewichte"))  # "Weights" is a word of the English workbook
    _edit_work(folder, BETA, lambda work: (work["display"].update(title="KNN · Kurzer Name"), work["classification"].update(method_short="Kurzname")))
    architecture.write(folder, [ALPHA, BETA])
    lanes = folder / "records/architecture/lanes.svg"
    drawing = lanes.read_text(encoding="utf-8").replace("<tspan>Zusatz</tspan>", "<tspan>Weiterer</tspan><tspan>Zusatz &amp; mehr</tspan>")
    lanes.write_text(drawing.replace("<svg ", '<svg aria-label="Fluss der Daten" ', 1), encoding="utf-8")
    return folder


def answer(folder: Path, change: Callable[[str], str | None] = filler) -> dict[str, str]:
    """Answer every open file, a text `change` gives nothing for not at all; return the listed texts with their answers."""
    given: dict[str, str] = {}
    for path in (folder / OPEN).glob("*.txt"):
        rows = [line.split("\t") for line in path.read_text(encoding="utf-8").split("\n") if re.match(r"[a-z]+\t", line)]
        answers = {mark: change(text) for mark, text in rows}
        lines = [f"{mark}\t{text}" for mark, text in answers.items() if text is not None]
        path.with_name(f"{path.stem}.answer.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        given |= {text: answers[mark] or "" for mark, text in rows}
    return given


@pytest.fixture(scope="module")
def written(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Return the project folder every test copies."""
    return german_project(tmp_path_factory.mktemp("written") / "project")


@pytest.fixture
def project(written: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return a copy of the project on a local file system by the test's mount table."""
    (tmp_path / "mounts").write_text("rootfs / ext4 rw 0 0\n", encoding="utf-8")
    monkeypatch.setattr(locks, "MOUNTS", tmp_path / "mounts")
    return shutil.copytree(written, tmp_path / "project")


def _filed(folder: Path) -> Mapping[str, str]:
    return json.loads((folder / FILED).read_text(encoding="utf-8"))["texts"]


def _named(folder: Path) -> Path:
    """Answer the table, so that the texts are open, and return their file."""
    translation.translate(folder)
    answer(folder)
    (path,) = translation.translate(folder).files
    return path


def test_the_names_are_asked_alone_with_the_recurring_words_then_the_texts_until_nothing_is_open(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(translation, "_WORD_TEXTS", 2)
    works = {path: path.read_bytes() for path in (project / "records/works").iterdir()}
    for key in (ALPHA, BETA):
        _edit_work(project, key, lambda work, key=key: work["claims"].update(use={"text": f"Die Gitterweite zählt: {key}.", "locator": VERIFIED}))
        works[project / f"records/works/{key}.yaml"] = (project / f"records/works/{key}.yaml").read_bytes()
    first = translation.translate(project)
    assert [path.name for path in first.files] == ["table.txt"]
    assert not (project / FILED).exists()  # nothing filed, so `build` knows no second language yet
    table = answer(project, lambda text: None if text == "Gitterweite" else filler(text))
    assert {"Demo project", "Question one", "Gitterweite", "grid", "Family"} <= table.keys()
    assert not {"It works.", LISTED, "{t1}", "Title Alpha 2020", "P1"} & table.keys()  # sentences, a stored title and a code
    assert not {"KNN · Kurzer Name", "Kurzname"} & table.keys()  # the names of a work
    second = translation.translate(project)
    (path,) = second.files
    text = path.read_text(encoding="utf-8")
    assert path.name == "texts_01.txt"
    assert "Gitterweite = " not in text  # left without a translation and not asked again
    assert f"\nKern = {filler('Kern')}\n" in text  # in «Der Kern wählt A.»
    assert "\nDemo project = " not in text  # filed too, but in no sentence
    assert "\n# Title Alpha 2020\n" in text
    before = path.read_bytes()
    assert (translation.translate(project).files.keys(), path.read_bytes()) == ({path}, before)  # an agent may be at work on it
    answer(project)
    done = translation.translate(project)
    assert (done.open, dict(done.files), dict(done.refused), dict(done.unused)) == (0, {}, {}, {})
    assert list((project / OPEN).iterdir()) == []
    assert {path: path.read_bytes() for path in works} == works


def test_an_answer_is_filed_refused_with_its_problem_or_still_missing_and_a_line_of_no_text_stays(project: Path) -> None:
    _edit_work(project, ALPHA, lambda work: work["claims"].update(use={"text": "Mit <b>2,5</b> mm und 1200 Schritten.", "locator": VERIFIED}))
    path = _named(project)
    wrong = {
        "Mit <b>2,5</b> mm und 1200 Schritten.": "With <b>2.5</b> mm and 1,300 steps.",
        "Closed domain.": "Closed <i>domain</i>.",
        "Weiterer⏎Zusatz & mehr": "a⏎b⏎c",
        "It works.": " ",
        LISTED: "{t1} lists it.",
    }
    answer(project, lambda text: None if text == "Transfers." else wrong.get(text, filler(text)))
    answers = path.with_name("texts_01.answer.txt")
    answers.write_text(answers.read_text(encoding="utf-8") + "9999\tnobody\na second line\n", encoding="utf-8")
    left = translation.translate(project)
    assert left.refused == {
        "Mit <b>2,5</b> mm und 1200 Schritten.": "the translation lacks the numbers 1200",
        "Closed domain.": "markup tags or placeholders differ from the text's: </i>, <i>",
        "Weiterer\nZusatz & mehr": "the translation has more lines than the drawing",
        "It works.": "the translation is blank",
        LISTED: "markup tags or placeholders differ from the text's: {t2}",
    }
    assert left.open == 6  # these and the one without an answer
    assert dict(left.unused) == {answers: ["9999\tnobody", "a second line"]}
    assert answers.read_text(encoding="utf-8") == "9999\tnobody\na second line\n"
    (again,) = left.files
    assert again.name == "texts_02.txt"  # the kept lines never meet another text
    lines = again.read_text(encoding="utf-8").split("\n")
    place = next(place for place, line in enumerate(lines) if line.endswith("\tClosed domain."))
    assert lines[place + 1] == "! markup tags or placeholders differ from the text's: </i>, <i> · was: Closed <i>domain</i>."
    right = {"Mit <b>2,5</b> mm und 1200 Schritten.": "With <b>2.5</b> mm and 1,200 steps."}
    answer(project, lambda text: right.get(text, filler(text)))
    assert translation.translate(project).open == 0
    assert _filed(project)["Mit <b>2,5</b> mm und 1200 Schritten."] == "With <b>2.5</b> mm and 1,200 steps."


def test_an_answer_that_breaks_a_rule_of_its_field_or_repeats_a_name_is_refused_alone(project: Path) -> None:
    areas = project / "records/taxonomy/areas.yaml"
    areas.write_text("- {name: Netze, description: d}\n- {name: Gitter, description: d}\n", encoding="utf-8")
    translation.translate(project)
    wrong = {"Netze": "Meshes", "Gitter": "Meshes", "Aspekte": "Aspects: all", "Side": "…"}
    answer(project, lambda text: wrong.get(text, filler(text)))
    left = translation.translate(project)
    assert left.refused.keys() == wrong.keys()
    assert "duplicate area 'Meshes'" in left.refused["Netze"]
    assert "aspects_label must be 1 to 31 characters" in left.refused["Aspekte"]
    assert [path.name for path in left.files] == ["table.txt"]  # still no sentence: four names are open
    assert _filed(project)["Demo project"] == filler("Demo project")


def test_a_pair_edited_by_hand_is_checked_an_excluded_works_pair_stays_and_one_of_no_text_goes(project: Path) -> None:
    _named(project)
    answer(project)
    translation.translate(project)
    pairs = dict(_filed(project))
    pairs |= {"It works.": "It works 7 times in 12.", "Kein Text des Projekts.": "No text of the project."}
    (project / FILED).write_text(json.dumps({"terms": {}, "texts": pairs}), encoding="utf-8")
    _exclude(project, GAMMA)
    left = translation.translate(project)
    assert left.refused == {"It works.": "the text does not hold the numbers 7, 12"}
    assert left.open == 1
    assert "Detail adopts." in _filed(project)  # only the excluded work has it
    assert not {"It works.", "Kein Text des Projekts."} & _filed(project).keys()


def test_a_filed_text_that_names_a_work_added_since_keeps_its_translation(project: Path) -> None:
    claim = {"text": "Nutzt Omega mit x^{2} neben Alpha 2020.", "locator": VERIFIED}
    _edit_work(project, ALPHA, lambda work: work["claims"].update(use=claim))
    _named(project)
    answer(project, lambda text: "Beside {t1}, Omega, no Omegan, with x^{2}." if text == "Nutzt Omega mit x^{2} neben {t1}." else filler(text))
    assert translation.translate(project).open == 0
    _edit_work(project, GAMMA, lambda work: work["metadata"].update(title="Omega"))
    assert translation.translate(project).open == 0
    assert (
        _filed(project)["Nutzt {t1} mit x^{2} neben {t2}."] == "Beside {t2}, {t1}, no Omegan, with x^{2}."
    )  # a word that only begins with the title stays


def test_a_filed_text_that_translates_a_term_otherwise_is_a_hint(project: Path) -> None:
    sentences = {"Alle Aspekten zugleich.": "All facets at once.", "Zwei der Aspekte fehlen.": "Two aspects are missing."}
    for slot, text in zip(("use", "role"), sentences, strict=True):
        _edit_work(project, ALPHA, lambda work, slot=slot, text=text: work["claims"].update({slot: {"text": text, "locator": VERIFIED}}))
    translation.translate(project)
    answer(project, lambda text: "Aspect" if text == "Aspekte" else filler(text))
    translation.translate(project)
    answer(project, lambda text: sentences.get(text, filler(text)))
    left = translation.translate(project)
    assert left.hints == [("Aspekte", "Aspect", "Alle Aspekten zugleich.")]  # inflected in both languages
    assert left.open == 0
    later = "Keine Aspekte offen."
    _edit_work(project, ALPHA, lambda work: work["claims"].update(takeaway={"text": later, "locator": VERIFIED}))
    translation.translate(project)
    answer(project, lambda _: "Nothing is open.")
    assert [text for *_, text in translation.translate(project).hints] == [later, "Alle Aspekten zugleich."]  # the one filed now first


def test_the_second_set_puts_stored_strings_and_drawings_together_again(project: Path) -> None:
    assert translation.second_set(project, store.load_project(project)) is None
    _named(project)
    loaded = store.load_project(project)
    half = translation.second_set(project, loaded)
    assert half is not None
    assert (half.project, half.open) == (None, translation.translate(project).open)
    answer(project, lambda text: "«{t2}» is listed by {t1}." if text == LISTED else filler(text))
    translation.translate(project)
    second = translation.second_set(project, loaded)
    assert second is not None
    assert second.project is not None
    assert (second.language, second.project.settings.language) == ("en", "en")
    limits = [claim.text for key in (ALPHA, BETA) if (claim := second.project.works[key].claims.limit)]
    assert limits == ["«Title Alpha 2020» is listed by Alpha 2020.", "«Title Beta 2021» is listed by Beta 2021."]
    assert second.project.works[ALPHA].claims.limit is not None
    assert second.project.works[ALPHA].claims.limit.locator == loaded.works[ALPHA].claims.limit.locator  # type: ignore[union-attr]
    assert second.project.architecture is not None
    lanes = second.project.architecture.lanes
    assert "<tspan>reretieW</tspan><tspan>ztasuZ &amp; rhem</tspan>" in lanes
    assert f'aria-label="{filler("Fluss der Daten")}"' in lanes
    assert SETTINGS["title"] not in second.project.settings.title
