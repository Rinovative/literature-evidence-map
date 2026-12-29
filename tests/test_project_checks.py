"""Tests of the quote rule: which items need a primary quote and which locators hold it.

Responsibilities:
  - Check the quote rule per kind of item: the primary locators of statements, implementations with a transfer,
    relations, positive cells, resource items and a PDF-cited setup, and no quote for an empty claim, a `?`
    cell, a setup without PDF or another path
  - Check that a relation names its further passages
  - Check the refusal of a path that names nothing

Design principles:
  - A small work and resource built from dictionaries

This module does NOT:
  - Test the statuses the outputs derive from the rule (test_outputs_checks owns them)
"""

from typing import Any

import pytest

from literature_evidence_map.project import project_checks as checks
from literature_evidence_map.project import project_schema as schema


def _locator(quote: str = "q", ref: str = "x.pdf") -> dict[str, Any]:
    return {"page": 2, "place": "Table 1", "quote": quote, "status": "verified", "source": {"artifact": "pdf", "ref": ref}}


def _work(**changes: Any) -> schema.Work:  # noqa: ANN401 - any record field
    relation = {"id": "r2", "role": "cites", "target": "2021_Beta_Method", "detail": "d", "citing": _locator(), "supporting": [_locator("more")]}
    data = {
        "key": "2020_Alpha_Network",
        "legacy_id": "W1",
        "metadata": {"title": "T", "citation_label": "Alpha (2020)"},
        "classification": {"core": True},
        "display": {"title": "T"},
        "relations": [relation, relation | {"id": "r1"}],
    }
    return schema.Work.model_validate(data | changes)


def _resource() -> schema.Resource:
    link = {"id": "l2", "work": "2020_Alpha_Network", "role": "uses", "reason": "r", "locator": _locator()}
    data = {"key": "demo-data", "kind": "dataset", "name": "Demo", "description": "d", "work_links": [link, link | {"id": "l1"}]}
    return schema.Resource.model_validate(data)


def _statement(quote: str, artifact: str = "pdf") -> dict[str, Any]:
    return {"text": "t", "locator": _locator(quote) | {"source": {"artifact": artifact, "ref": "x"}}}


def test_the_quote_rule_names_the_primary_locators_of_each_kind_of_item() -> None:
    implementation = {"legacy_id": "I2", "name": "N", "question": "Q", "task": "T", "how": _statement("how"), "transfer": _statement("premise")}
    matrix = {"cells": {"mass": "R", "energy": "?", "contrast": "R+B"}, "locators": {"mass": _locator("cell")}}
    work = _work(claims={"result": _statement("claim")}, matrix=matrix, implementations=[implementation])
    quotes = {
        "claims.result": ["claim"],
        "implementations[I2]": ["how", "premise"],
        "relations[r1]": ["q"],
        "matrix.cells.mass": ["cell"],
        "matrix.cells.contrast": [],  # a positive code whose locator is still absent
    }
    for path, expected in quotes.items():
        assert (checks.quote_required(work, path), [locator.quote for locator in checks.primary_locators(work, path)]) == (True, expected)
    for path in ("claims.limit", "matrix.cells.energy", "matrix.cells.absent", "implementations", "relations", "display.title"):
        assert (checks.quote_required(work, path), checks.primary_locators(work, path)) == (False, [])
    assert [locator.quote for locator in checks.supporting_locators(work, "relations[r1]")] == ["more"]
    resource = _resource().model_copy(
        update={"described_by": schema.DescribedBy.model_validate({"work": "w", "reason": "r", "locator": _locator("d")})}
    )
    assert [locator.quote for locator in checks.primary_locators(resource, "described_by")] == ["d"]
    assert checks.quote_required(resource, "work_links[l1]")
    for artifact, required in (("pdf", True), ("agent", False)):  # a setup from a catalogue is no PDF item
        product = {"category": "c", "configuration": "c", "model": "m", "price": {"text": "1"}, "setup": _statement("setup", artifact)}
        rig = schema.Resource.model_validate(_resource().model_dump(mode="json") | {"kind": "industrial", "product": product})
        assert (checks.quote_required(rig, "product.setup"), len(checks.primary_locators(rig, "product.setup"))) == (required, 1)


def test_a_path_that_names_nothing_is_refused() -> None:
    with pytest.raises(LookupError, match="holds no item"):
        checks.quote_required(_work(), "implementations[I9]")
