"""Tests of the rule by which the outputs mark what the code could not confirm.

Responsibilities:
  - Check each branch of the item status: `verified` with every primary quote confirmed (either verified status),
    `missing` without a primary quote, `unverified` with a primary locator of any other status, and none for an item
    that needs no quote (a rating of `?` or an en dash alone, a catalogue setup)
  - Check the shown answers: the project's own first, a question without one left out, the primary quotes of an item, of an
    implementation only the one of what it does, in place of a single one a confirmed further passage with more of the
    answer's numbers, `unverified` with one source whose item is not verified, and an answer
    gone with one source that is an excluded work or a relation to it
  - Check the bibliography rule: found when the identification names OpenAlex or Crossref, not found when it names
    another source or none
  - Check the origin sentence in both languages: works held by id and DOI, hits and phrases counted, a seed no hit, the
    singulars, citations alone, and no sentence without a search

Design principles:
  - Records are built in memory from dictionaries

This module does NOT:
  - Test the quote rule per kind of item (test_project_checks owns it) or render an output
"""

import dataclasses
from pathlib import Path
from typing import Any

import pytest

from literature_evidence_map.outputs import outputs_checks as rule
from literature_evidence_map.project import project_init
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store


def _locator(status: str = "verified", quote: str | None = "q") -> dict[str, Any]:
    return {"page": 1, "place": "Sec. 1", "quote": quote, "status": status, "source": {"artifact": "pdf", "ref": "x.pdf"}}


def _work(**fields: object) -> schema.Work:
    metadata = {"title": "T", "citation_label": "T"}
    data = {"key": "2020_Alpha_Network", "legacy_id": "P1", "metadata": metadata, "classification": {"core": True}, "display": {"title": "T"}}
    return schema.Work.model_validate(data | fields)


def _implementation(how: dict[str, Any], transfer: dict[str, Any]) -> dict[str, Any]:
    statements = {"how": {"text": "h", "locator": how}, "transfer": {"text": "t", "locator": transfer}}
    return {"legacy_id": "I1", "name": "N", "question": "Q", "task": "T"} | statements


@pytest.mark.parametrize(
    ("how", "transfer", "expected"),
    [
        (_locator(), _locator("verified_normalized"), "verified"),
        (_locator(), _locator("needs_review"), "unverified"),
        (_locator("unverified", None), _locator("unverified", None), "missing"),
    ],
)
def test_a_quote_required_item_takes_the_status_of_its_primary_locators(how: dict[str, Any], transfer: dict[str, Any], expected: str) -> None:
    work = _work(implementations=[_implementation(how, transfer)])
    assert rule.item_status(work, "implementations[I1]") == expected


@pytest.mark.parametrize(("code", "expected"), [("\N{EN DASH}", None), ("?", None), ("S+?", "missing")])
def test_a_rating_has_a_status_only_with_a_code_that_needs_a_quote(code: str, expected: str | None) -> None:
    assert rule.item_status(_work(matrix={"cells": {"mass": code}}), "matrix.cells.mass") == expected


def test_a_catalogue_setup_has_no_status() -> None:
    setup = {"text": "Mounted.", "locator": {"status": "unverified", "source": {"artifact": "agent", "ref": "catalogue"}}}
    product = {"category": "c", "configuration": "k", "model": "m", "price": {"text": "on request"}, "setup": setup}
    data = {"key": "r1", "kind": "industrial", "name": "N", "description": "D", "product": product}
    assert rule.item_status(schema.Resource.model_validate(data), "product.setup") is None


def _hit(number: int, *steps: str, doi: str | None = None) -> schema.Candidate:
    """Return the candidate `W<number>` with a discovery per step: a query text, `ref` or `cit` for a parent's, or `seed`."""
    routes = {"ref": {"route": "reference", "parent": "W9"}, "cit": {"route": "citation", "parent": "W9"}, "seed": {"route": "seed"}}
    discoveries = [{"run": "r1"} | routes.get(step, {"route": "query", "query": step}) for step in steps]
    return schema.Candidate.model_validate({"id": f"W{number}", "doi": doi, "title": "T", "discoveries": discoveries})


@pytest.mark.parametrize(
    ("works", "found", "german", "english"),
    [
        (  # the OpenAlex id and the DOI hold a work, a candidate no work holds is a hit, a seed is none
            3,
            [_hit(1, "alpha"), _hit(2, "alpha", "cit", doi="10.1/beta"), _hit(3, "beta"), _hit(4, "seed")],
            "3 Arbeiten: 2 unter den Treffern der Suche in OpenAlex (2 Suchphrasen und die Zitate bekannter Arbeiten, 3 Treffer), "
            "1 weitere mitgebracht oder einzeln ergänzt.",
            "3 works: 2 among the hits of the OpenAlex search (2 search phrases and the citations of known works, 3 hits), "
            "1 more brought along or added one by one.",
        ),
        (
            1,
            [_hit(1, "alpha")],
            "1 Arbeit: 1 unter den Treffern der Suche in OpenAlex (1 Suchphrase, 1 Treffer).",
            "1 work: 1 among the hits of the OpenAlex search (1 search phrase, 1 hit).",
        ),
        (
            1,
            [_hit(1, "ref")],
            "1 Arbeit: 1 unter den Treffern der Suche in OpenAlex (die Zitate bekannter Arbeiten, 1 Treffer).",
            "1 work: 1 among the hits of the OpenAlex search (the citations of known works, 1 hit).",
        ),
        (1, [_hit(1, "seed")], None, None),
    ],
)
def test_the_origin_sentence_counts_what_the_search_found(works: int, found: list[schema.Candidate], german: str | None, english: str | None) -> None:
    held = [{"openalex_id": "W1"}, {"doi": "https://doi.org/10.1/Beta"}, {"openalex_id": "W4"}][:works]
    shown = {f"w{number}": _work(metadata={"title": "T", "citation_label": "T"} | ids) for number, ids in enumerate(held)}
    assert [rule.origin_sentence(shown, found, language) for language in ("de", "en")] == [german, english]


def test_an_answer_shows_every_quote_it_rests_on_and_none_is_shown_that_lost_a_source(tmp_path: Path) -> None:
    good, open_, out = "2020_Alpha_Network", "2021_Beta_Network", "2022_Gamma_Network"
    project_init.init_project(tmp_path / "p", "T", "en")
    project = store.load_project(tmp_path / "p")
    result, approach, relation = "claims.result", "implementations[I1]", "relations[r1]"
    both = _implementation(_locator(quote="how"), _locator(quote="transfer"))
    second = _implementation(_locator("unverified", None), _locator(quote="transfer"))
    extends = {"id": "r1", "role": "extends", "target": out, "detail": "d", "citing": _locator()}
    works = {
        good: _work(key=good, claims={"result": {"text": "r", "locator": _locator()}}, implementations=[both]),
        open_: _work(key=open_, claims={"result": {"text": "r", "locator": _locator("no_text")}}, implementations=[second], relations=[extends]),
        out: _work(key=out, claims={"result": {"text": "r", "locator": _locator()}}),
    }

    def answer(*items: tuple[str, str]) -> dict[str, Any]:
        return {"text": "Yes.", "sources": [{"work": work, "item": item} for work, item in items]}

    given = {"Q1": answer((open_, f"{approach}.transfer")), "Q2": answer((good, result), (open_, result)), "Q3": None}
    given |= {"Q4": answer((good, result), (out, result)), "Q5": answer((good, result), (open_, relation))}  # an excluded work, a relation to it
    entries = ({"id": q, "name": q, "task": "t", "description": "d", "answer": a} for q, a in given.items())
    questions = tuple(schema.GuidingQuestion.model_validate(entry) for entry in entries)
    settings = project.settings.model_copy(update={"answer": schema.Answer.model_validate(answer((good, approach)))})
    taxonomy = dataclasses.replace(project.taxonomy, guiding_questions=questions)
    held = dataclasses.replace(project, settings=settings, taxonomy=taxonomy, works=works, exclusions=(schema.Exclusion(id=out, reason="off topic"),))
    shown = rule.shown_answers(rule.shown_project(held))
    quotes = [[(work.key, locator.quote) for work, _, locator in item.sources] for item in shown]
    assert [(item.question.id if item.question else None, quoted, item.status) for item, quoted in zip(shown, quotes, strict=True)] == [
        (None, [(good, "how")], "verified"),  # not what could be transferred
        ("Q1", [(open_, "transfer")], "verified"),  # named by itself
        ("Q2", [(good, "q"), (open_, "q")], "unverified"),
    ]


def test_an_answer_shows_its_quote_and_the_confirmed_passage_that_adds_a_number(tmp_path: Path) -> None:
    project_init.init_project(tmp_path / "p", "T", "en")
    project = store.load_project(tmp_path / "p")
    further = [
        _locator("needs_review", "78 % of 36 falls"),
        _locator(quote="78 % of the falls"),
        _locator(quote="78 % again"),
        _locator(quote="1 of 4"),
    ]
    work = _work(claims={"result": {"text": "r", "locator": _locator(quote="most falls"), "supporting": further}})
    for text, quotes, others in (  # never the unconfirmed one
        ("In 78 % of 36 falls.", ["most falls", "78 % of the falls"], ["78 % again", "1 of 4"]),
        ("In 1 of 4 falls.", ["most falls", "1 of 4"], ["78 % of the falls", "78 % again"]),
        ("In most falls.", ["most falls"], ["78 % of the falls", "78 % again", "1 of 4"]),
    ):
        answer = schema.Answer.model_validate({"text": text, "sources": [{"work": work.key, "item": "claims.result"}]})
        held = dataclasses.replace(project, settings=project.settings.model_copy(update={"answer": answer}), works={work.key: work})
        (shown,) = rule.shown_answers(held)
        assert [[locator.quote for *_, locator in found] for found in (shown.sources, shown.further)] == [quotes, others]


@pytest.mark.parametrize(("artifact", "found"), [("openalex", True), ("crossref", True), ("pdf", False), (None, False)])
def test_a_bibliography_is_found_only_through_openalex_or_crossref(artifact: str | None, *, found: bool) -> None:
    source = None if artifact is None else {"artifact": artifact, "ref": "r"}
    work = _work(metadata={"title": "T", "citation_label": "T", "identified_from": source})
    assert rule.bibliography_found(work) is found
