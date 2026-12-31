"""The rules by which the outputs mark what the code could not confirm as `unverified` and leave out excluded records.

Responsibilities:
  - Decide which works, resources and short answers an output shows (`shown_project`): all but those the project's
    exclusions name, with every relation, resource link and hierarchy evidence that names an excluded work removed and
    every answer that rests on one of these or on such a relation; the graph projection, the workbook, the deck and
    `status` each start from it
  - Give the status of an item of a work or resource (`item_status`): none when it needs no quote
    (`project_checks.quote_required`), so every output shows it unmarked and counts it nowhere; `verified` when it has a
    primary locator with a quote and every primary locator is `verified` or `verified_normalized`, `missing` when no
    primary locator holds a quote, `unverified` otherwise
  - Decide whether a work's bibliography was found in OpenAlex or Crossref (`bibliography_found`), the one rule of
    `status`, the check report, the `.bib` and the lines of a build; the page, workbook and deck show nothing of it
  - Name the statements a work's slide stores (`slide_statements`, each by its item path `slide.<name>`), which the deck
    marks by `item_status` and the check report counts and draws like every other statement
  - Give the short answers of a shown project (`shown_answers`): the project's own, then those of its guiding questions,
    each with the primary quotes of the items it rests on, of an implementation only the one of what it does (`how`),
    since what could be transferred answers no question unless the source names it, and with each confirmed further
    passage of these items that adds a number of the answer; beside them the other confirmed further passages, which may
    carry a part of the answer without a number; it is marked unless every such item is `verified`
  - Name the words every output shows for the item states (`STATUS_LABELS`) and the two statuses they mark (`OPEN`)
  - Count how the shown works got into the project and word it in the project's language (`origin_sentence`), the one
    sentence of the page and the workbook's legend

Design principles:
  - Only the stored locator statuses decide (the `store` command sets them when a quote stands in the PDF text); no PDF
    is read
  - The bibliography follows its identification alone (`metadata.identified_from`), so its fields have no item status;
    the classification has none either, as the agent's classification is trusted

This module does NOT:
  - Verify quotes, set a locator status, write records, change a loaded project or render an output

"""

import dataclasses
from collections.abc import Iterable, Mapping
from types import MappingProxyType
from typing import Literal

from literature_evidence_map import evidence
from literature_evidence_map.project import project_candidates as candidates
from literature_evidence_map.project import project_checks as checks
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

Status = Literal["verified", "unverified", "missing"]
type _Passage = tuple[schema.Work, str, schema.Locator]  # a quote with its work and the path of its item
OPEN: tuple[Status, ...] = ("unverified", "missing")  # the statuses an output marks and lists as open
STATUS_LABELS: Mapping[str, Mapping[Status, str]] = MappingProxyType(
    {
        "de": MappingProxyType({"verified": "geprüft", "unverified": "ungeprüft", "missing": "fehlt"}),
        "en": MappingProxyType({"verified": "verified", "unverified": "unverified", "missing": "missing"}),
    },
)
_VERIFIED = frozenset({"verified", "verified_normalized"})  # the locator statuses of a quote the code found in the PDF text
_FOUND_IN = frozenset({"openalex", "crossref"})
_SEARCHED = frozenset({"query", "reference", "citation"})  # the discovery routes of a search; `seed` records a work looked up by name
_ORIGIN: Mapping[str, tuple[str, str]] = MappingProxyType(  # (German, English) words of `origin_sentence`; a plural is its noun + `s`
    {
        "sentence": (
            "{works}: {held} unter den Treffern der Suche in OpenAlex ({how}, {hits}){rest}.",
            "{works}: {held} among the hits of the OpenAlex search ({how}, {hits}){rest}.",
        ),
        "rest": (", {brought} weitere mitgebracht oder einzeln ergänzt", ", {brought} more brought along or added one by one"),
        "cited": ("die Zitate bekannter Arbeiten", "the citations of known works"),
        "and": (" und ", " and "),
        "work": ("Arbeit", "work"),
        "works": ("Arbeiten", "works"),
        "phrase": ("Suchphrase", "search phrase"),
        "phrases": ("Suchphrasen", "search phrases"),
        "hit": ("Treffer", "hit"),
        "hits": ("Treffer", "hits"),
    },
)


def _quoted(owner: schema.Work | schema.Resource, path: str) -> list[schema.Locator]:
    """Return the primary locators of the item at the path that hold a quote, in their order."""
    return [locator for locator in checks.primary_locators(owner, path) if locator.quote and locator.quote.strip()]


def item_status(owner: schema.Work | schema.Resource, path: str) -> Status | None:
    """Return the status of the item at the path by its primary locators, None when it needs no quote (module responsibilities).

    Raises
    ------
    LookupError
        If the path is no field path or names nothing on the record.

    """
    if not checks.quote_required(owner, path):
        return None
    if not _quoted(owner, path):
        return "missing"
    return "verified" if all(locator.status in _VERIFIED for locator in checks.primary_locators(owner, path)) else "unverified"


def bibliography_found(work: schema.Work) -> bool:
    """Return whether the work's identification names OpenAlex or Crossref."""
    source = work.metadata.identified_from
    return source is not None and source.artifact in _FOUND_IN


def origin_sentence(works: Mapping[str, schema.Work], found: Iterable[schema.Candidate], language: schema.Language) -> str | None:
    """Return the sentence that says how the shown works got into the project, None without a discovery of a search.

    A work is among the hits when a candidate it holds (`project_candidates.holders`) has a discovery of the route `query`,
    `reference` or `citation`, also when the user had brought it along, since no record tells the two apart; else it was
    brought along or added one by one. Hits are the candidates of `found` with such a discovery, held or not, and phrases
    the distinct texts of the `query` discoveries.
    """
    hits = [item for item in found if any(step.route in _SEARCHED for step in item.discoveries)]
    if not hits:
        return None
    holders, words = candidates.holders(works), {key: pair[language == "en"] for key, pair in _ORIGIN.items()}
    held = len({holders.of(item) for item in hits} - {None})
    steps = [step for item in hits for step in item.discoveries if step.route in _SEARCHED]
    phrases = len({step.query for step in steps if step.route == "query"})

    def counted(number: int, noun: str) -> str:
        return f"{number} {words[noun if number == 1 else f'{noun}s']}"

    how = [counted(phrases, "phrase")] if phrases else []
    how += [words["cited"]] if any(step.route != "query" for step in steps) else []
    rest = words["rest"].format(brought=len(works) - held) if len(works) > held else ""
    named = {"works": counted(len(works), "work"), "hits": counted(len(hits), "hit"), "how": words["and"].join(how)}
    return words["sentence"].format(held=held, rest=rest, **named)


def slide_statements(work: schema.Work) -> tuple[tuple[str, schema.Statement], ...]:
    """Return the item path `slide.<name>` and the statement of every statement the work's slide stores, in field order.

    The set follows the schema: every field of `project_schema.Slide` that holds a statement, so the figures are none,
    and no second list of names can fall out of step with it.
    """
    slide = work.slide
    if slide is None:
        return ()
    stored = ((name, getattr(slide, name)) for name in type(slide).model_fields)
    return tuple((f"slide.{name}", value) for name, value in stored if isinstance(value, schema.Statement))


@dataclasses.dataclass(frozen=True, slots=True)
class ShownAnswer:
    """A short answer: its question (None for the project's own), its text, and each quote it rests on as work, item path and locator.

    `further` holds the confirmed further passages of the same items that are not among the `sources`.
    """

    question: schema.GuidingQuestion | None
    text: str
    sources: tuple[_Passage, ...]
    further: tuple[_Passage, ...]
    status: Status  # verified when every item it rests on is, else unverified


def _telling(answer: str, items: Iterable[tuple[schema.Work, str]]) -> tuple[list[_Passage], list[_Passage]]:
    """Return the quotes to show below the answer and the other confirmed further passages of its items.

    Shown are the primary quotes, and after them each confirmed further passage that adds a number: one of the answer that
    neither a primary quote nor a passage taken before holds.
    """
    primary = [(work, path, _quoted(work, path)) for work, path in items]
    held = [locator.quote for *_, locators in primary for locator in locators]

    def open_numbers(*further: str | None) -> int:
        return len(evidence.numbers.missing_numbers(answer, [*held, *further], small=True))  # «1 of 4» is a finding too

    shown: list[_Passage] = []
    further: list[_Passage] = []
    for work, path, locators in primary:
        shown += [(work, path, locator) for locator in locators]
        for locator in checks.supporting_locators(work, path):
            if locator.status not in _VERIFIED:
                continue
            if open_numbers(locator.quote) < open_numbers():
                held.append(locator.quote)
                shown.append((work, path, locator))
            else:
                further.append((work, path, locator))
    return shown, further


def shown_answers(project: store.Project) -> tuple[ShownAnswer, ...]:
    """Return the answers of a shown project (`shown_project`), the project's own first, then the guiding questions' in their order."""
    given = [(None, project.settings.answer), *((question, question.answer) for question in project.taxonomy.guiding_questions)]
    shown = []
    for question, answer in given:
        if answer is not None:
            items = [(project.works[source.work], checks.answer_item(source.item)) for source in answer.sources]
            verified = all(item_status(work, path) == "verified" for work, path in items)
            sources, further = map(tuple, _telling(answer.text, items))
            shown.append(ShownAnswer(question, answer.text, sources, further, "verified" if verified else "unverified"))
    return tuple(shown)


def shown_project(project: store.Project) -> store.Project:
    """Return the project an output shows: without the excluded works and resources (`project.exclusions`) and every reference to them.

    A shown work loses its relations to an excluded work, a resource its `described_by` and work links naming one, and
    a building block's hierarchy step the implementations of one among its evidence; only a resource itself holds links
    to it, so they go with it. A short answer with a source among what is gone, an excluded work or a relation to one, goes
    as a whole, since its text may speak of it. The project itself stays unchanged.
    """
    excluded = {exclusion.id for exclusion in project.exclusions}
    if excluded.isdisjoint({*project.works, *project.resources}):
        return project
    gone = {item.legacy_id for key, work in project.works.items() if key in excluded for item in work.implementations}
    works = {
        key: work.model_copy(update={"relations": [item for item in work.relations if item.role == "uses_block" or item.target not in excluded]})
        for key, work in project.works.items()
        if key not in excluded
    }
    resources = {
        key: resource.model_copy(
            update={
                "described_by": None if resource.described_by and resource.described_by.work in excluded else resource.described_by,
                "work_links": [link for link in resource.work_links if link.work not in excluded],
            }
        )
        for key, resource in project.resources.items()
        if key not in excluded
    }

    def kept(step: schema.HierarchyChild) -> schema.HierarchyChild:
        return step.model_copy(update={"evidence": [name for name in step.evidence if name not in gone]})

    def complete(answer: schema.Answer | None) -> schema.Answer | None:
        """Return the answer, None when the shown works lack an item it rests on."""
        try:
            for source in answer.sources if answer else ():
                checks.primary_locators(works[source.work], source.item)
        except LookupError:
            return None
        return answer

    blocks = tuple(block.model_copy(update={"hierarchy": [kept(step) for step in block.hierarchy]}) for block in project.taxonomy.building_blocks)
    questions = tuple(question.model_copy(update={"answer": complete(question.answer)}) for question in project.taxonomy.guiding_questions)
    return dataclasses.replace(
        project,
        settings=project.settings.model_copy(update={"answer": complete(project.settings.answer)}),
        taxonomy=dataclasses.replace(project.taxonomy, building_blocks=blocks, guiding_questions=questions),
        works=MappingProxyType(works),
        resources=MappingProxyType(resources),
    )
