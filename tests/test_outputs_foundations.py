"""Tests of the foundations of a literature project on small invented works.

Responsibilities:
  - Offer `make_works`, works made from a table of which builds on which, to the tests of the diagrams
  - Check the foundations: every work another one builds on, in order, with its bases and its followers in theirs and the
    strongest of several relations, a work that only compares last; the resources of a work, each once with the role and the place that says so
  - Check the names: the term with first author and year and what the work is, the citation for a work without a term

Design principles:
  - A project is a table of which key builds on which

This module does NOT:
  - Lay out or draw anything (test_outputs_diagrams, test_outputs_slides)
"""

from collections.abc import Mapping, Sequence

from literature_evidence_map.outputs import outputs_foundations as foundations
from literature_evidence_map.project import project_schema as schema

CITING = {"status": "unverified", "source": {"artifact": "agent", "ref": "a"}}


def make_works(links: Mapping[str, Sequence[str]], peripheral: Sequence[str] = (), gist: str | None = None) -> dict[str, schema.Work]:
    """Return a work per key, its year the key's start, which extends the works its entry names, with the words `gist`, and cites every work."""
    works = {}
    for key, targets in links.items():
        named = [*(("extends", target) for target in targets), *(("cites", target) for target in links)]
        relations = [
            {"id": f"r{number}", "role": role, "target": target, "detail": "d", "gist": gist, "citing": CITING}
            for number, (role, target) in enumerate(named, 1)
        ]
        data = {
            "key": key,
            "legacy_id": key,
            "metadata": {"title": key, "citation_label": f"Label {key[5:]} ({key[:4]})", "year": int(key[:4])},
            "classification": {"core": key not in peripheral, "method_short": key[5:]},
            "display": {"title": f"{key[5:]} \N{MIDDLE DOT} An invented method"},
            "relations": relations,
        }
        works[key] = schema.Work.model_validate(data)
    return works


def test_every_work_another_builds_on_or_compares_with_is_a_foundation_with_its_bases_and_its_followers_in_order() -> None:
    base, side, middle, lone = "2015_Base", "2016_Side", "2017_Middle", "2014_Lone"
    links = {
        base: [],
        side: [],
        lone: [],
        middle: [base, side],
        "2020_Two": [middle, base],
        "2021_Three": [side, base],
        "2022_Four": [base, lone],
        "2023_Five": [base],
    }
    works = make_works(links, peripheral=["2023_Five"])
    four = works["2022_Four"]
    weaker = schema.Relation.model_validate({"id": "r90", "role": "uses", "target": base, "detail": "d", "citing": CITING})
    works["2022_Four"] = four.model_copy(update={"relations": [weaker, *(item for item in four.relations if item.target != lone)]})
    works["2021_Three"] = works["2021_Three"].model_copy(
        update={"relations": [weaker, weaker.model_copy(update={"id": "r91", "role": "adopts", "target": side})]}
    )
    against = [weaker.model_copy(update={"role": "compares", "target": target}) for target in (middle, middle, lone)]  # one of them twice
    for key in ("2020_Two", "2022_Four"):
        works[key] = works[key].model_copy(update={"relations": [*works[key].relations, *against]})
    found = foundations.foundations(works)
    assert [len(item.builders) for item in found] == [5, 2, 1, 0]
    assert [
        (item.work.key, [link.work.key for link in item.bases], [(link.work.key, link.relation.role, link.followers) for link in item.followers])
        for item in found
    ] == [
        (  # the works that extend it before the one that uses it, the most used first, a core one before a newer one that is not
            base,
            [],
            [(middle, "extends", 1), ("2022_Four", "extends", 0), ("2020_Two", "extends", 0), ("2023_Five", "extends", 0), ("2021_Three", "uses", 0)],
        ),
        (side, [], [(middle, "extends", 1), ("2021_Three", "adopts", 0)]),
        (middle, [base, side], [("2020_Two", "extends", 0), ("2022_Four", "compares", 0)]),  # one that also compares extends it
        (lone, [], [("2022_Four", "compares", 0), ("2020_Two", "compares", 0)]),
    ]
    assert foundations.bases(works["2021_Three"]) == (side, base)  # the stronger relation first


def test_a_work_has_each_linked_resource_once_the_one_it_describes_as_such() -> None:
    locator = CITING | {"page": 4}
    data = {
        "key": "flow-data",
        "name": "Flow data",
        "kind": "dataset",
        "description": "d",
        "described_by": {"work": "2015_Base", "reason": "r", "locator": CITING},
    }
    links = [
        {"id": "l1", "work": "2015_Base", "role": "uses", "reason": "r", "locator": CITING},
        {"id": "l2", "work": "2016_Side", "role": "implements", "reason": "r", "locator": locator},
    ]
    resource = schema.Resource.model_validate(data | {"legacy_id": "flow-data", "work_links": links})
    found = foundations.resources([resource])
    assert {key: [(item.key, role, place.page) for item, role, place in items] for key, items in found.items()} == {
        "2015_Base": [("flow-data", "describes", None)],
        "2016_Side": [("flow-data", "implements", 4)],
    }


def test_every_work_is_named_by_one_rule_term_first_author_year_and_what_it_is() -> None:
    dot = " \N{MIDDLE DOT} "
    cases = {
        "2020_A": ("Net", "Li, Kovachki et al. (2020)", f"Net{dot}Fluxes on grids"),
        "2021_B": ("Net", "van Hooft (2021)", "Net"),
        "2022_C": (None, "Choi, Kumar (2022)", "Learning invented flows"),
    }
    works = [
        work.model_copy(
            update={
                "classification": work.classification.model_copy(update={"method_short": cases[key][0]}),
                "metadata": work.metadata.model_copy(update={"citation_label": cases[key][1]}),
                "display": schema.Display(title=cases[key][2]),
            }
        )
        for key, work in make_works({key: [] for key in cases}).items()
    ]
    named = foundations.names(works)
    assert [(name.term, name.cited, name.what) for name in named.values()] == [
        ("Net", "Li 2020", "Fluxes on grids"),
        ("Net", "van Hooft 2021", ""),
        ("Choi 2022", "", "Learning invented flows"),
    ]
    assert [name.short for name in named.values()] == ["Net (Li 2020)", "Net (van Hooft 2021)", "Choi 2022"]
