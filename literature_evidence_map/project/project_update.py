"""The `store` command's update of a project: the operating agent's findings validated and written into the records.

Responsibilities:
  - Read update files (`UpdateFile`: `works` and `resources` entries for a stored record by `key` or a new one by `new`,
    and `exclude`) and refuse a call with every reason of every file and entry before anything is written
  - Turn each statement `{text, quote?, page?, place?, supporting?}`, relation and matrix quote into a `schema.Locator`
    against the work's usable PDF page texts (`evidence.quotes.verify_quote`), `unverified` without a quote and
    `no_text` without a PDF or usable text; each further passage of a statement or relation (`supporting`, `{quote,
    page?, place?}`) the same way, in the given order, counted like a primary quote; the quote of a resource's `described_by`
    or work link against the texts of the work it names, a work of the same call included
  - Resolve a `new` work with OpenAlex by id or DOI, Crossref as the DOI fallback (an arXiv id by its DataCite DOI),
    name it by `project_keys.assign_names` next to the project's keys, legacy ids and PDF names, and file its given PDF
    under that name with its sha256 and its source (`sources_import.pdf_source`); a resolved new work first gets its
    publication data and, a conference paper, the year of its conference (`sources_publication.enrich`), a failed
    lookup only a warning; provider names that give no key authors (another script) give way to the entry's `authors`
  - Give a stored work no provider identified yet its bibliography (`identify`): the provider's record of a DOI, OpenAlex id
    or arXiv id with its publication data, looked up as for a new work, or the given authors, year and title of a work no
    provider knows
  - Correct the author names of a stored work (`authors` beside `key`, all of them as the paper prints them, in its
    order), whatever identified it: each name typographically cleaned, the citation label formed from them and the split
    names looked up anew (`sources_publication.author_names`, a failed request only a warning); the work's line names the
    correction, unchanged names are no change
  - Correct the publication data of a stored work (`publication` beside `key`): each given field replaces the stored one,
    null clears it, and the record names it as corrected (`schema.Publication.corrected`), so a refresh keeps it; the
    work's line names each change
  - File a PDF given with an existing work without PDF under the import's attached name
    (`sources_import.attached_name`), with the same checks and source as a new work's PDF; a work with a PDF refuses one
  - Check the title of every given PDF on its first pages (`sources_import.title_problem`) and return a warning for
    each work whose title is not there; the PDF is filed anyway and nothing of the warning is stored
  - Return a warning for each given claim that names a number none of its primary and supporting quotes holds
    (`evidence.numbers.missing_numbers`), advising a `supporting` quote; the claim is stored anyway
  - Name each given quote the check did not confirm, and each statement, relation and link given without one, by its
    record, its place in the update file, its status and its beginning (`Stored.unconfirmed`)
  - Return a warning for each given assignment whose block and question share no method group although a group names one
    of them; the assignment is stored anyway
  - Merge the given fields of a work (classification, display, claims, matrix, links, slide) and of a resource into the
    stored ones, the term of a new name also into `classification.method_short`; replace or extend their lists
    (implementations, relations, work links), allocating the ids of items without one (`project_ids`), and change the
    given fields of stored relations by their id (`update_relations`)
  - Name a new resource by `project_ids.resource_key`, a key already taken refused
  - Return one line per work and resource that names what the call removed (list items, fields and entries cleared by
    null) or corrected (author names, publication data)
  - Append exclusions of candidates, works and resources with their reasons to `records/exclusions.yaml`; an entry with
    another reason or `until_pdf` than the recorded one of its id replaces it, an id given alone keeps it; `until_pdf` is
    refused but for a work without a PDF
  - Write the records and each given PDF under the project lock through the project's write slot, a PDF from its bytes
    read again before the first write, which must still have the sha256 planned (else a reason of the refusal); a new PDF
    is written to `pdfs/<name>`, then the project's PDFs are moved into their folders (`project_pdfs.file_pdfs`)

Design principles:
  - All or nothing: the records of the call pass the schema, the classification domain
    (`project_store.classification_problems`) and the cross-file checks (`project_store.validate_records`), the filing
    of the projected project (stored works overlaid by the planned ones, each new PDF at `pdfs/<name>`) finds no
    blocked target (`project_pdfs.filing_problem`), and each given PDF read again still has its planned sha256, before
    the first write; a refused call writes nothing
  - The record models are the one validator: an update file declares only what `store` turns into record data itself
    (targets, ids, locators, a given PDF), every other value reaches `schema.Work` or `schema.Resource` as given
  - No agent call and no retry: a quote's status is what the quote check gives; a failed request fails the call, but
    for the optional publication data of a new or identified work and the split names of corrected authors
  - A locator status comes only from the quote check
  - A given field replaces the stored one, a field not given stays (a new work starts from the schema's defaults), and
    null clears an optional field, a claim, a matrix entry or a link list; `slide: null` removes the slide, any other
    section is never null; a changed matrix code loses the quotes of the former one unless new ones are given
  - `implementations`, `relations` and `work_links` replace the stored list whole; `add_implementations`,
    `add_relations` and `add_work_links` append to it and leave the stored items untouched; a list given both ways, an
    added item with an id, an added relation with the role, target and detail of a held one and an added implementation
    with the name of a held one (case and outer spaces aside) are refused
  - `update_relations` changes only what an entry gives, a given quote the citing locator whole and a given `supporting`
    the whole list of further passages; it excludes `relations`, not `add_relations`, whose items are compared with the
    changed ones, and a changed role, target or detail may not repeat another relation
  - A changed detail or target drops the relation's `gist` and `group`, the words of its diagram, unless they are given too
  - Unlike a statement, which an update file gives whole, a changed relation keeps its further passages until
    `supporting` is given: a change of the quote alone replaces the citing passage, not what the further ones hold
  - A slide's figure captions are stored as given: the deck build verifies them on their pages

This module does NOT:
  - Search, fetch, import or identify PDFs, judge quotes beyond the quote check, write a report file or rename existing
    works: the key of an identified work keeps its old or missing year

Notes:
  A relative `pdf` path is read relative to its update file; its bytes must start with `%PDF-`. A page is a hint: the
  quote is checked on it first, then on every page; a quote found (`verified`, `verified_normalized`) or a similar
  passage (`needs_review`) is located on the page where it starts (a found quote on the hinted page, else on the first
  page that holds it), any other status keeps the hint, and a hint outside the document counts as none. A quote's place
  is the agent's given place (non-blank), else for a located quote its page (`page <n>`). A new work's key surnames are the last words of its authors
  (`project_keys.display_families`), so a work needs at least one author; one that no provider resolves is stored only
  with `title` and `year` and without `identified_from`, and reported as unidentified.
  Identification: `identify` is refused for a work whose `identified_from` names a provider, for an id no provider resolves, for one
  another work of the project or the call holds and for one that names another work by title and first author
  (`sources_identify.compared`), unless the work's PDF shows the found title, which is a warning. A doubt is a warning in any case, as for a
  new work. A field the provider omits keeps its stored value, but a DOI or OpenAlex
  id beside a new, different other one, the publication date of another year and the split names of other authors go, each
  named in the work's line, as are corrections of the publication data that the provider's data replace. The stored title
  stays where the first pages of the work's PDF hold it, unless `identify` gives one; a display title equal to the old
  title follows.
  Matrix entries merge by column in `cells`, `labels` and `quotes` (stored as `locators`). A changed or cleared
  cell loses its stored quotes unless `quotes` gives a new one, and a null in `quotes` removes the quote of a cell that
  stays, its further passages with it.
  A resources entry holds the fields of `schema.Resource` but `legacy_id`. Its
  `described_by` is `{work, reason, quote?, page?, place?}`, a work link `{id?, work, role, reason, quote?, page?, place?,
  origin_url?}`; `product` is replaced whole, its `setup` a statement from a catalogue, whose quote no PDF can confirm. A
  new resource (`new: {name}`) needs `kind` and `description` besides its name.

"""

import hashlib
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Annotated, Any, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from literature_evidence_map import common, evidence
from literature_evidence_map.extraction import extraction_inputs as inputs
from literature_evidence_map.sources import sources_fetch as fetch
from literature_evidence_map.sources import sources_http as http
from literature_evidence_map.sources import sources_identify as identify
from literature_evidence_map.sources import sources_import as importer
from literature_evidence_map.sources import sources_openalex as openalex
from literature_evidence_map.sources import sources_publication as publication
from literature_evidence_map.sources import sources_typography as typography

from . import project_candidates as candidates
from . import project_ids as ids
from . import project_keys as keys
from . import project_pdfs as pdfs
from . import project_schema as schema
from . import project_store as store

_TERM_END = " \N{MIDDLE DOT} "  # what separates the term of a work's name from the rest
_PAGES = "pages"  # the page-text folder of the cache folder, as `sources_identify` keeps it
_HELD = "another writer of the project runs"
_EXCLUDED = "excluded by the operating agent (store)"  # the reason of an exclusion given without one
_AGENT = schema.SourceRef(artifact="agent", ref="store")  # the source of a locator of a work without PDF
_QUOTED = {"claims", "implementations", "add_implementations", "relations", "add_relations", "update_relations", "matrix", "slide"}  # with quotes
_SLIDE_TEXTS = ("problem", "core", "results", "scope")  # the statements of a slide; its figures reach the record as given
_QUOTE_FIELDS = {"quote", "page", "place"}  # what a locator replaces in a relation or resource link
_CONTENT = ("role", "target", "detail")  # what no two relations of a work share
_BIBLIOGRAPHY = {"title", "year", "authors"}  # what `identify` takes instead of an id
_FOUND = ("verified", "verified_normalized")  # the statuses of a quote found in the page texts
_SHOWN = 80  # the characters of an unconfirmed quote its line shows

_Page = Annotated[int, Field(ge=1)]
type _Texts = tuple[str, tuple[str, ...]]  # a PDF's name and its usable page texts (none when unusable)


class _In(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class _Quote(_In):
    quote: str | None = None
    page: _Page | None = None
    place: schema.NonBlank | None = None


class _Passage(_In):
    """A further quote of a statement or relation: its quote is required."""

    quote: schema.NonBlank
    page: _Page | None = None
    place: schema.NonBlank | None = None


class _Statement(_Quote):
    text: str
    supporting: list[_Passage] = []


class _Implementation(_In):
    model_config = ConfigDict(extra="allow")  # the fields store does not treat reach `schema.Implementation` as given

    legacy_id: str | None = None
    how: _Statement
    transfer: _Statement | None = None


class _Relation(_Quote):
    id: str | None = None
    role: schema.RelationRole
    target: str
    detail: str
    supporting: list[_Passage] = []


class _RelationChange(_Quote):
    """The fields of a stored relation to change; `model_fields_set` tells a given field, and the record model refuses a null one."""

    id: str
    role: schema.RelationRole | None = None
    target: str | None = None
    detail: str | None = None
    gist: str | None = None
    group: str | None = None
    supporting: list[_Passage] = []

    @model_validator(mode="after")
    def _check_change(self) -> Self:
        if not (given := self.model_fields_set - {"id"}):
            msg = f"the entry of {self.id} gives no field to change"
            raise ValueError(msg)
        if self.quote is None and given & _QUOTE_FIELDS:
            msg = "page and place belong to a quote: give the quote too"
            raise ValueError(msg)
        return self


class _Matrix(_In):
    scope: _Statement | None = None
    cells: dict[str, str | None] = {}
    labels: dict[str, str | None] = {}
    quotes: dict[str, _Quote | None] = {}


class _Slide(_In):
    model_config = ConfigDict(extra="allow")  # figures reach `schema.Slide` as given

    problem: _Statement | None = None
    core: _Statement | None = None
    results: _Statement | None = None
    scope: _Statement | None = None


class _New(_In):
    doi: str | None = None
    openalex: schema.OpenAlexId | None = None
    arxiv: str | None = None
    title: str | None = None
    year: int | None = None
    authors: list[str] = []

    @model_validator(mode="after")
    def _one_identifier(self) -> Self:
        if sum(value is not None for value in (self.doi, self.openalex, self.arxiv)) > 1:
            msg = "give at most one of doi, openalex and arxiv"
            raise ValueError(msg)
        return self

    def given_doi(self) -> str | None:
        return self.doi or (schema.ARXIV_DOI.format(self.arxiv) if self.arxiv else None)


class _Identify(_New):
    """The identity of a stored work: an id a provider resolves, or the bibliography of a work no provider knows."""

    year: Annotated[int, Field(ge=1000, le=9999)] | None = None

    @model_validator(mode="after")
    def _one_way(self) -> Self:
        named = bool(self.openalex or self.given_doi())
        if named == bool(self.model_fields_set & _BIBLIOGRAPHY) or not (named or (self.authors and self.year)):
            msg = "identify gives one of doi, openalex and arxiv, or authors and year (title optional) of a work no provider knows"
            raise ValueError(msg)
        return self


class _Work(_In):
    """A works entry; `model_fields_set` tells a given section from one not given, and only `slide` may be null."""

    key: str | None = None
    new: _New | None = None
    identify: _Identify | None = None
    authors: list[str] = []  # beside key, they replace the stored author names
    publication: dict[schema.PublicationField, str | None] = {}  # beside key, each replaces the stored field, null clears it
    pdf: str | None = None
    classification: dict[str, Any] = {}
    display: dict[str, Any] = {}
    claims: dict[schema.ClaimName, _Statement | None] = {}
    implementations: list[_Implementation] = []
    add_implementations: list[_Implementation] = []
    relations: list[_Relation] = []
    add_relations: list[_Relation] = []
    update_relations: list[_RelationChange] = []
    matrix: _Matrix = _Matrix()
    links: dict[str, Any] = {}
    slide: _Slide | None = None  # given as null, it removes the stored slide

    @model_validator(mode="after")
    def _check_entry(self) -> Self:
        _refuse_entry(self, (ids.IMPLEMENTATIONS, "relations"))
        if self.new is not None and self.identify is not None:
            msg = "identify names a stored work by its key; new holds the identity of a new one"
            raise ValueError(msg)
        if "authors" in self.model_fields_set:
            if self.new is not None or self.identify is not None:
                msg = "authors corrects the names of a stored work beside its key; new and identify carry authors of their own"
                raise ValueError(msg)
            if not (self.authors and all(map(typography.clean_name, self.authors))):
                msg = "authors holds every author of the work, none of them blank"
                raise ValueError(msg)
        if self.publication and (self.new is not None or self.identify is not None):
            msg = "publication corrects the data of a stored work beside its key; new and identify look them up"
            raise ValueError(msg)
        if {"relations", "update_relations"} <= self.model_fields_set:
            msg = "relations replaces the stored list and update_relations changes items of it: give one of them"
            raise ValueError(msg)
        if len({change.id for change in self.update_relations}) < len(self.update_relations):
            msg = "update_relations names a relation twice"
            raise ValueError(msg)
        return self


class _Linked(_Quote):
    """The work a resource link names, with the quote from that work's PDF."""

    work: str
    reason: str


class _WorkLink(_Linked):
    id: str | None = None
    role: schema.ResourceLinkRole
    origin_url: str | None = None


class _Product(_In):
    model_config = ConfigDict(extra="allow")  # category, configuration, model and price reach `schema.Product` as given

    setup: _Statement | None = None


class _NewResource(_In):
    name: schema.NonBlank


class _Resource(_In):
    model_config = ConfigDict(extra="allow")  # the plain fields reach `schema.Resource` as given

    key: str | None = None
    new: _NewResource | None = None
    described_by: _Linked | None = None
    product: _Product | None = None
    work_links: list[_WorkLink] = []
    add_work_links: list[_WorkLink] = []

    @model_validator(mode="after")
    def _check_entry(self) -> Self:
        _refuse_entry(self, ("work_links",))
        if "legacy_id" in (self.model_extra or {}):
            msg = "legacy_id: never given for a resource"
            raise ValueError(msg)
        return self


def _refuse_entry(given: _Work | _Resource, lists: Sequence[str]) -> None:
    """Refuse an entry without exactly one target, a list given both ways and an added item with an id."""
    if (given.key is None) == (given.new is None):
        msg = "an entry names exactly one of key (a stored record) and new"
        raise ValueError(msg)
    for name in lists:
        if {name, f"add_{name}"} <= given.model_fields_set:
            msg = f"{name} replaces the stored list and add_{name} appends to it: give one of them"
            raise ValueError(msg)
        if any(getattr(item, ids.id_field(name)) for item in getattr(given, f"add_{name}")):
            msg = f"an item of add_{name} gets a new id: give no {ids.id_field(name)}"
            raise ValueError(msg)


class UpdateFile(_In):
    """Content of an update file: the works and resources to store and the ids to exclude.

    An exclusion names a candidate id, a work key or a resource key, alone or with its reason.
    """

    works: list[_Work] = []
    resources: list[_Resource] = []
    exclude: list[str | schema.Exclusion] = []


@dataclass(frozen=True, slots=True)
class Stored:
    """What a call stored: one line per work and resource, the quote status counts, the exclusions, the warnings and the unconfirmed quotes.

    A line also names what the call removed from or corrected in the stored record; a warning is a lookup's, a PDF title's, a claim number's
    or an assignment's. An unconfirmed quote is a line of its record's key, its place in the update file, its status and its beginning.
    """

    lines: tuple[str, ...]
    statuses: Mapping[str, int]
    excluded: tuple[str, ...]
    warnings: tuple[str, ...] = ()
    unconfirmed: tuple[str, ...] = ()


@dataclass(slots=True)
class _Entry:
    """One works entry while it is planned: its file and place, its record data, its given PDF and its outcome line."""

    file: Path
    where: str
    given: _Work
    data: dict[str, Any] = field(default_factory=dict)  # empty while the entry has no record (refused)
    pdf: tuple[Path, str] | None = None  # the path of a given PDF and its sha256
    origin: str | None = None  # its source as the record names it (`sources_import.pdf_source`)
    texts: _Texts | None = None
    line: str = ""
    gone: list[str] = field(default_factory=list)  # what the call removes from or corrects in the stored record, for the line
    lookup: str = ""  # the warnings of its lookup: publication data or split names that failed, a found work that may be another
    another: str = ""  # why the id of its identification names another work, unless its PDF shows the found title


def _reasons(error: Exception) -> list[str]:
    """Return one reason per error of a pydantic refusal, else the message on one line."""
    if isinstance(error, ValidationError):
        return [f"{'.'.join(map(str, entry['loc'])) or 'record'}: {entry['msg']}" for entry in error.errors(include_url=False)]
    return [" ".join(str(error).split())]


def _refusal(errors: Sequence[str]) -> ValueError:
    return ValueError("\n".join(["store refused; nothing was written:", *(f"- {error}" for error in errors)]))


@dataclass(slots=True)
class _Quotes:
    """The quotes of a call as they are checked: the count of each status and one line per quote not confirmed."""

    record: str = ""  # the key of the record being planned, which a line names
    statuses: Counter[str] = field(default_factory=Counter)
    unconfirmed: list[str] = field(default_factory=list)

    def add(self, locator: schema.Locator, where: str, reason: str) -> None:
        """Count the status of a locator and name its place in the update file with the check's reason, unless its quote was found."""
        self.statuses[locator.status] += 1
        if locator.status not in _FOUND:
            quote = " ".join((locator.quote or "").split())
            shown = f'"{quote[:_SHOWN]}{"…" if len(quote) > _SHOWN else ""}"' if quote else "no quote"
            self.unconfirmed.append(f"{self.record} {where}: {locator.status}{f' ({reason})' if reason else ''}: {shown}")


def _locator(given: _Quote | _Passage, texts: _Texts | None, quotes: _Quotes, where: str) -> dict[str, Any]:
    """Return the locator of the quote at a place against the usable page texts of a PDF (module Notes: a page is a hint) and add it to `quotes`."""
    quote, page, place = given.quote, given.page, given.place
    source, reason = _AGENT if texts is None else schema.SourceRef(artifact="pdf", ref=texts[0]), ""
    if quote is None or texts is None or not texts[1]:  # no usable text gives `no_text` before any check of the quote
        locator = schema.Locator(page=page, place=place, quote=quote, status="unverified" if quote is None else "no_text", source=source)
    else:
        pages = texts[1]
        hint = page if page is not None and page <= len(pages) else None
        check = evidence.quotes.verify_quote(quote, pages, hint)
        if hint is not None and check.status not in _FOUND:  # the hinted page first, then every page
            check = evidence.quotes.verify_quote(quote, pages, None)
        located, reason = check.status in inputs.ACCEPTED_STATUSES, check.reason
        at = check.page if located else hint
        locator = schema.Locator(page=at, place=place or (f"page {at}" if located else None), quote=quote, status=check.status, source=source)
    quotes.add(locator, where, reason)
    return locator.model_dump(mode="json")


def _passages(given: Sequence[_Passage], texts: _Texts | None, quotes: _Quotes, where: str) -> list[dict[str, Any]]:
    """Return the locators of the further passages of the item at a place, in the given order (`_locator`)."""
    return [_locator(passage, texts, quotes, f"{where}.supporting[{index}]") for index, passage in enumerate(given)]


def _statement(given: _Statement | None, texts: _Texts | None, quotes: _Quotes, where: str) -> dict[str, Any] | None:
    if given is None:
        return None
    locator = _locator(given, texts, quotes, where)
    return {"text": given.text, "locator": locator, "supporting": _passages(given.supporting, texts, quotes, where)}


def _merged(model: type[BaseModel] | None, data: Mapping[str, Any], given: Mapping[str, Any], where: str, gone: list[str]) -> dict[str, Any]:
    """Return the data of a record part with the given fields replaced; a null gives an optional field its default.

    Without a model the part is a mapping by column, from which a null removes the entry. A null that cleared a value is
    named in `gone` with the path prefix `where`; an unknown name and the null of a required field are the record model's to refuse.
    """
    merged = {**data, **given}
    for name in [name for name, value in given.items() if value is None]:
        empty = None
        if model is None:
            del merged[name]
        elif (declared := model.model_fields.get(name)) is not None and not declared.is_required():
            merged[name] = empty = declared.get_default()
        if data.get(name, empty) != empty:
            gone.append(f"cleared {where}{name}")
    return merged


def _filled(item: Mapping[str, Any], where: str = "") -> set[str]:
    """Return the paths of an item's filled fields, and of the quotes and further passages in the statements and locators below them."""
    nested = [(f"{where}.{name}", value) for name, value in item.items() if isinstance(value, dict)]
    own = {f"{where}.{name}" for name, value in item.items() if value and (not where or name in {"quote", "supporting"})}
    return own.union(*(_filled(value, path) for path, value in nested))


def _apply_list(given: _Work | _Resource, data: dict[str, Any], name: str, build: Callable[[Any, str], dict[str, Any]], gone: list[str]) -> None:
    """Replace a list of the record data by the given items, or append the added ones, an item without id under the next free one.

    `build` gets each item with its place in the update file. A replacement names in `gone` each stored item it leaves out
    and each filled field and quote a kept item no longer has.
    """
    replaced, stored, id_field = name in given.model_fields_set, data.get(name, []), ids.id_field(name)
    section = name if replaced else f"add_{name}"
    items = getattr(given, section)
    assigned = ids.assign_ids(data, name, [getattr(item, id_field) for item in items], owner=data["key"])
    built = [build(item, f"{section}[{index}]") | {id_field: ident} for index, (item, ident) in enumerate(zip(items, assigned, strict=True))]
    if replaced:
        given_again = dict(zip(assigned, built, strict=True))  # the record model refuses a repeated id
        for item in stored:
            kept = given_again.get(item[id_field])
            gone_parts = set() if kept is None else _filled(item) - _filled(kept)
            lost = [""] if kept is None else sorted(part for part in gone_parts if not any(part.startswith(f"{outer}.") for outer in gone_parts))
            gone += [f"removed {name}[{item[id_field]}]{part}" for part in lost]
    data[name] = built if replaced else [*stored, *built]


def _change_relations(entry: _Entry, quotes: _Quotes) -> list[str]:
    """Change the given fields of the stored relations in the entry's record data and return the reasons against the changes."""
    problems: list[str] = []
    relations: list[dict[str, Any]] = entry.data.get("relations", [])
    by_id = {item["id"]: item for item in relations}
    changed: list[tuple[str, dict[str, Any]]] = []
    for index, change in enumerate(entry.given.update_relations):
        where = f"update_relations[{index}]"
        if (item := by_id.get(change.id)) is None:
            problems.append(f"{where}: {change.id!r} is no relation of the work")
            continue
        fields = change.model_dump(mode="json", exclude=_QUOTE_FIELDS | {"id", "supporting"}, exclude_unset=True)
        turned = "compares" in (item["role"], fields.get("role")) and fields.get("role", item["role"]) != item["role"]
        if turned or any(
            name in fields and fields[name] != item[name] for name in ("detail", "target")
        ):  # words drawn from the former say nothing now
            fields = {"gist": None, "group": None} | fields
        item.update(fields)
        if change.quote is not None:
            item["citing"] = _locator(change, entry.texts, quotes, where)
        if "supporting" in change.model_fields_set:
            if item["supporting"] and not change.supporting:
                entry.gone.append(f"removed relations[{change.id}].supporting")
            item["supporting"] = _passages(change.supporting, entry.texts, quotes, where)
        if fields:  # a change of the quote alone repeats nothing new
            changed.append((where, item))
    for where, item in changed:  # once every change is made
        if same := [other["id"] for other in relations if other is not item and all(other[name] == item[name] for name in _CONTENT)]:
            problems.append(f"{where}: relation {same[0]} has its role, target and detail already")
    return problems


def _repeated(given: _Work, data: Mapping[str, Any]) -> list[str]:
    """Return the reasons against the added relations and implementations that the work holds already or an earlier added one repeats."""
    problems: list[str] = []
    held = {(item["role"], item["target"], item["detail"]): item["id"] for item in data.get("relations", [])}
    for index, relation in enumerate(given.add_relations):
        where = f"add_relations[{index}]"
        if (same := held.setdefault((relation.role, relation.target, relation.detail), where)) != where:
            problems.append(f"{where}: relation {same} has its role, target and detail already")
    named = {item["name"].strip().lower(): item["legacy_id"] for item in data.get(ids.IMPLEMENTATIONS, [])}
    for index, implementation in enumerate(given.add_implementations):
        where, name = f"add_implementations[{index}]", (implementation.model_extra or {}).get("name")
        # a name that is no text is the record model's to refuse
        if isinstance(name, str) and (same := named.setdefault(name.strip().lower(), where)) != where:
            problems.append(f"{where}: implementation {same} has its name already; to change a stored one, give the whole list as `implementations`")
    return problems


def _apply_sections(entry: _Entry, quotes: _Quotes) -> list[str]:
    """Merge the given sections into the entry's record data (module Design principles) and return the reasons against changed and added items."""
    given, data, texts, gone = entry.given, entry.data, entry.texts, entry.gone
    claims: dict[str, Any] = {slot: _statement(claim, texts, quotes, f"claims.{slot}") for slot, claim in given.claims.items()}
    for name, model, fields in (
        ("classification", schema.Classification, given.classification),
        ("display", schema.Display, given.display),
        ("claims", schema.Claims, claims),
        ("links", schema.WorkLinks, given.links),
    ):
        data[name] = _merged(model, data.get(name, {}), fields, f"{name}.", gone)
    term, separator, _ = str(given.display.get("title")).partition(_TERM_END)
    if separator and "method_short" not in given.classification:  # one term in every output: it follows a new name
        data["classification"]["method_short"] = term
    _apply_matrix(entry, quotes)
    if (slide := given.slide) is not None:
        filled = [name for name in _SLIDE_TEXTS if name in slide.model_fields_set]
        statements = {name: _statement(getattr(slide, name), texts, quotes, f"slide.{name}") for name in filled}
        data["slide"] = _merged(schema.Slide, data.get("slide") or {}, (slide.model_extra or {}) | statements, "slide.", gone)
    elif "slide" in given.model_fields_set:
        data |= _merged(schema.Work, data, {"slide": None}, "", gone)
    problems = _change_relations(entry, quotes) + _repeated(given, data)

    def implementation(item: _Implementation, where: str) -> dict[str, Any]:
        statements = {name: _statement(getattr(item, name), texts, quotes, f"{where}.{name}") for name in ("how", "transfer")}
        return {**(item.model_extra or {}), **statements}

    def relation(item: _Relation, where: str) -> dict[str, Any]:
        located = {"citing": _locator(item, texts, quotes, where), "supporting": _passages(item.supporting, texts, quotes, where)}
        return item.model_dump(mode="json", exclude=_QUOTE_FIELDS | {"supporting"}) | located

    _apply_list(given, data, ids.IMPLEMENTATIONS, implementation, gone)
    _apply_list(given, data, "relations", relation, gone)
    return problems


def _apply_matrix(entry: _Entry, quotes: _Quotes) -> None:
    """Merge the given matrix fields into the entry's record data, each mapping by column; a changed code or a null quote loses its former quotes."""
    given, stored, texts = entry.given.matrix, entry.data.get("matrix", {}), entry.texts
    cleared: dict[str, Any] = {column: None for column, code in given.cells.items() if code is None}
    former = cleared | {column: None for column, code in given.cells.items() if code != stored.get("cells", {}).get(column)}
    locators = former | {
        column: None if quoted is None else _locator(quoted, texts, quotes, f"matrix.quotes.{column}") for column, quoted in given.quotes.items()
    }
    scope = {"scope": _statement(given.scope, texts, quotes, "matrix.scope")} if "scope" in given.model_fields_set else {}
    matrix = _merged(schema.WorkMatrix, stored, scope, "matrix.", entry.gone)
    further = former | {column: None for column, quoted in given.quotes.items() if quoted is None}  # go with the quote they support
    for name, columns in (("cells", given.cells), ("labels", given.labels), ("locators", locators), ("supporting", further)):
        matrix[name] = _merged(None, stored.get(name, {}), columns, f"matrix.{name}.", entry.gone)
    matrix["cells"] |= cleared  # held as null, so the check of the columns also refuses an unknown one
    entry.data["matrix"] = matrix


def _linked_texts(given: _Linked, works: Mapping[str, schema.Work], read: Mapping[str, _Texts], folder: Path, cache: Path) -> _Texts | None:
    """Return the PDF name and usable page texts of the work a resource link names, None without a PDF or for an unknown work.

    `read` holds the texts of the call's works, a given PDF not filed yet among them; without a quote no text is read.
    """
    work = works.get(given.work)
    if work is None or work.metadata.pdf is None:  # the reference check refuses an unknown work
        return None
    if given.quote is None:
        return work.metadata.pdf.name, ()
    if work.key in read:
        return read[work.key]
    name, texts = inputs.pdf_pages(folder, work, cache / _PAGES)
    return name, evidence.text.usable_pages(texts)


def _plan_resources(
    files: Sequence[tuple[Path, UpdateFile]],
    project: store.Project,
    texts_of: Callable[[_Linked], _Texts | None],
    quotes: _Quotes,
    errors: list[str],
) -> tuple[dict[str, schema.Resource], list[str]]:
    """Return the records of the resource entries and one line each, their links' quotes checked against the texts of the works they name."""
    resources: dict[str, schema.Resource] = {}
    lines: list[str] = []
    problems: list[str] = []

    def linked(item: _Linked, place: str) -> dict[str, Any]:
        try:
            texts = texts_of(item)
        except (ValueError, OSError, RuntimeError) as error:  # as for a work's own quotes
            problems.extend(_reasons(error))
            texts = None
        return item.model_dump(mode="json", exclude=_QUOTE_FIELDS) | {"locator": _locator(item, texts, quotes, place)}

    for where, given in [(f"{path}: resources[{index}]", given) for path, update in files for index, given in enumerate(update.resources)]:
        gone: list[str] = []
        problems.clear()
        stored = project.resources.get(given.key or "")
        try:
            if given.new is not None:
                data: dict[str, Any] = {"key": ids.resource_key(given.new.name), "name": given.new.name}
                if data["key"] in project.resources:
                    problems.append(f"its key {data['key']} is taken by a stored resource; change that one by its key or give another name")
            elif stored is not None:
                data = stored.model_dump(mode="json")
            else:
                errors.append(f"{where}: {given.key!r} is no resource of the project")
                continue
            if data["key"] in resources:
                problems.append(f"resource {data['key']} is given twice")
            quotes.record = data["key"]
            fields = dict(given.model_extra or {})
            if "described_by" in given.model_fields_set:
                fields["described_by"] = None if given.described_by is None else linked(given.described_by, "described_by")
            if "product" in given.model_fields_set:
                fields["product"] = None
                if (product := given.product) is not None:  # its setup comes from a catalogue, not from a work's PDF
                    fields["product"] = {**(product.model_extra or {}), "setup": _statement(product.setup, None, quotes, "product.setup")}
            data = _merged(schema.Resource, data, fields, "", gone)
            _apply_list(given, data, "work_links", linked, gone)
            resources[data["key"]] = schema.Resource.model_validate(data)
            lines.append(_line(f"{'stored' if given.new is None else 'new'} resource {data['key']}", gone))
        except ValueError as error:
            problems.extend(_reasons(error))
        errors += [f"{where}: {problem}" for problem in problems]
    return resources, lines


def _line(outcome: str, gone: Sequence[str]) -> str:
    """Return the line of a stored record: its outcome and what the call removed from it or corrected in it."""
    return f"{outcome}: {', '.join(gone)}" if gone else outcome


def _found(client: http.JsonClient, new: _New) -> openalex.SourceWork | None:
    """Return the provider record of a new work: OpenAlex by id or DOI, else Crossref by DOI; None when none resolves it."""
    if new.openalex is not None:
        return openalex.work_by_id(client, new.openalex)
    doi = new.given_doi()
    return None if doi is None else identify.work_by_doi(client, doi)


def _key_authors(authors: Sequence[str]) -> keys.CitationAuthors:
    """Return the key authors of a work's names (`keys.citation_authors`), its refusal saying which names to give."""
    try:
        return keys.citation_authors(keys.display_families(authors))
    except ValueError as error:
        msg = f"{error}; give `authors` as the paper prints them in Latin letters"
        raise ValueError(msg) from error


def _new_metadata(found: openalex.SourceWork | None, new: _New) -> dict[str, Any]:
    """Return the metadata of a new work but its citation label: the provider's values (the given ones where it has none), else the given ones.

    Provider names that give no key authors (`_key_authors`) give way to the given ones.

    Raises
    ------
    ValueError
        If an unresolved work lacks its title or year, or there is no title or no author.

    """
    title: str | None
    year: int | None
    if found is None:
        if new.title is None or new.year is None:
            msg = "no provider resolves the work; an unidentified work needs title and year"
            raise ValueError(msg)
        title, authors, year, doi = new.title, new.authors, new.year, new.given_doi()
    else:
        title = typography.clean_title(found.title) if found.title else new.title
        authors = [typography.clean_name(name) for name in found.authors] or new.authors
        if new.authors:
            try:
                _key_authors(authors)
            except ValueError:
                authors = [typography.clean_name(name) for name in new.authors]
        year, doi = found.year if found.year is not None else new.year, found.doi
    if not title:
        msg = "the provider gives no title and none is given"
        raise ValueError(msg)
    if not authors:
        msg = "a work needs at least one author for its key; none is given or found"
        raise ValueError(msg)
    return {
        "title": title,
        "authors": authors,
        "year": year,
        "publication_date": None if found is None else found.publication_date,
        "doi": schema.normalize_doi(doi) if doi else None,
        "openalex_id": None if found is None else found.id,
        "open_access": None if found is None or found.open_access is None else found.open_access.model_dump(mode="json"),
        "identified_from": None if found is None else {"artifact": found.source, "ref": found.id or found.doi or ""},
    }


def _read(paths: Sequence[Path], errors: list[str]) -> list[tuple[Path, UpdateFile]]:
    """Return the valid update files, after appending the reasons of each refused one (a YAML syntax error included)."""
    read: list[tuple[Path, UpdateFile]] = []
    for path in paths:
        try:
            read.append((path, UpdateFile.model_validate(store.read_yaml(path))))
        except (ValueError, OSError, yaml.YAMLError) as error:
            errors += [f"{path}: {reason}" for reason in _reasons(error)]
    return read


def _read_pdf(entry: _Entry, folder: Path, cache: Path, held: Mapping[str, str]) -> list[str]:
    """Read the entry's given PDF into `entry.pdf` and `entry.origin` and return its problems.

    They are an unreadable file, no `%PDF-` header, a sha256 held already and what keeps its source from being told
    (`sources_import.pdf_source`: an invalid fetch receipt, a PDF PDFium cannot read).
    """
    source = entry.file.parent / (entry.given.pdf or "")
    try:
        data = source.read_bytes()
    except OSError as error:
        return [f"its PDF cannot be read: {error}"]
    entry.pdf = (source, hashlib.sha256(data).hexdigest())
    problems = [] if data.startswith(fetch.PDF_HEADER) else [f"its PDF {source} does not start with {fetch.PDF_HEADER.decode()}"]
    if not problems:  # only a PDF has page texts to read
        try:
            entry.origin = importer.pdf_source(folder, *entry.pdf, cache)
        except ValueError as error:
            problems += _reasons(error)
    return problems + ([f"its PDF is the PDF of {held[entry.pdf[1]]}"] if entry.pdf[1] in held else [])


def _planned_bytes(source: Path, sha256: str, errors: list[str]) -> bytes:
    """Return the bytes of a planned PDF read again, after appending a reason when they differ from the sha256 planned (the file changed since)."""
    data = source.read_bytes()
    if (digest := hashlib.sha256(data).hexdigest()) != sha256:
        errors.append(f"{source}: sha256 {digest} differs from the planned {sha256}; the file changed after planning")
    return data


def _attach(  # noqa: PLR0913 - the entry, the project, its folder, the cache and the names and PDFs held already
    entry: _Entry, project: store.Project, folder: Path, cache: Path, files: Sequence[str], held: dict[str, str]
) -> list[str]:
    """Plan the given PDF of an existing work without PDF under the import's attached name; return the problems."""
    key, pdf = entry.data["key"], entry.data["metadata"].get("pdf")
    if pdf is not None:
        return [f"work {key} holds the PDF {pdf['name']}; a PDF is not replaced"]
    name, holder = importer.attached_name(key, project.works, files)
    problems = _read_pdf(entry, folder, cache, held) + ([] if holder is None else [f"the PDF name {name} is held by {holder}"])
    if entry.pdf is not None:
        held[entry.pdf[1]] = f"the work of {entry.where}"  # reserved as accepted
        entry.data["metadata"]["pdf"] = {"name": name, "sha256": entry.pdf[1], "source": entry.origin}
    return problems


def _outcome(outcome: str, metadata: Mapping[str, Any]) -> str:
    """Return the line of a new or identified work: its outcome and the source of its bibliography."""
    source = metadata["identified_from"]
    return f"{outcome} ({'identified from ' + source['artifact'] if source else 'unidentified'})"


def _over_stored(stored: Mapping[str, Any], metadata: Mapping[str, Any]) -> dict[str, Any]:
    """Return a stored work's metadata with those of its identification in place of the stored ones (module Notes: identification)."""
    kept = dict(stored)
    if metadata["year"] != stored["year"]:
        kept["publication_date"] = None
    if metadata["authors"] != stored["authors"]:
        kept["author_names"] = []
    held = {"doi": schema.normalize_doi(stored["doi"]) if stored["doi"] else None, "openalex_id": stored["openalex_id"]}
    if any(value and metadata[name] not in (None, value) for name, value in held.items()):
        kept |= dict.fromkeys(held)
    return kept | {name: value for name, value in metadata.items() if value is not None}


def _identities(metadata: Mapping[str, Any], given: _New) -> list[str]:
    """Return the DOIs and the OpenAlex id a work goes by: the provider's and the given ones, for a provider may answer a DOI with another."""
    doi = given.given_doi()
    values = (metadata["doi"], metadata["openalex_id"], schema.normalize_doi(doi) if doi else None, given.openalex)
    return list(dict.fromkeys(value for value in values if value))


def _compared(found: openalex.SourceWork | None, given: _New, metadata: Mapping[str, Any]) -> tuple[str, str]:
    """Return how the found work fits the given title and authors (`identify.compared`), and the sentence that names both."""
    fit = identify.compared(found, given.title, given.authors) if found is not None and given.title else "same"
    by = f" by {given.authors[0]}" if given.authors else ""
    named = f"«{metadata['title']}»" if found is not None and found.title else "a work without a title"
    return fit, f"{given.openalex or given.given_doi()} names {named} by {metadata['authors'][0]}, not «{given.title}»{by}"


def _identify(entry: _Entry, given: _Identify, client: http.JsonClient, held: dict[str, str]) -> list[str]:
    """Give a stored work the bibliography of its identification (module Notes) and return the problems; its title is settled with its PDF's texts."""
    key, stored = entry.data["key"], entry.data["metadata"]
    if (source := stored["identified_from"]) is not None and source["artifact"] != "pdf":  # its PDF alone is no provider
        return [f"identify: its bibliography is from {source['artifact']} {source['ref']} already"]
    found = _found(client, given)
    if found is None and not given.authors:
        return ["identify: no provider resolves it; give its authors and year instead"]
    known = given.model_copy(update={name: stored[name] for name in _BIBLIOGRAPHY if not getattr(given, name)})  # for what the provider omits
    try:
        metadata = _new_metadata(found, known)
        own = _identities(metadata, given)
        others = dict.fromkeys(held[value] for value in own if held.get(value, f"work {key}") != f"work {key}")
        problems = [f"identify: it is {holder} already" for holder in others]
        metadata = _over_stored(stored, metadata)
        if found is not None:
            metadata, entry.lookup = publication.enrich(client, found, metadata)
            if metadata.get("publication") is None and stored["doi"] and schema.normalize_doi(stored["doi"]) == metadata["doi"]:
                metadata["publication"] = stored["publication"]  # of the same work, looked up before
            fit, named_other = _compared(found, known, metadata)
            entry.another = named_other if fit == "another" else ""
            if fit == "doubt":  # also with a PDF, which shows the title of a further part or of a work of the same name, too
                entry.lookup = "; ".join(filter(None, [entry.lookup, f"{named_other}; look whether that is the same work"]))
        metadata["citation_label"] = keys.citation_label(keys.label_families(metadata), metadata["year"])
    except ValueError as error:
        return [f"identify: {error}"]
    held |= dict.fromkeys(own, f"the work of {entry.where}")  # reserved as accepted
    entry.gone += [f"cleared metadata.{name}" for name, value in stored.items() if value and not metadata[name]]
    if metadata["publication"] and (stored["publication"] or {}).get("corrected") and not metadata["publication"]["corrected"]:
        entry.gone.append("cleared the corrections of metadata.publication")
    entry.data["metadata"], entry.line = metadata, _outcome(entry.line, metadata)
    return problems


def _correct_authors(entry: _Entry, client: http.JsonClient) -> list[str]:
    """Replace the author names of a stored work by the given ones, with the citation label and the split names, and return the problems."""
    metadata = entry.data["metadata"]
    authors = [typography.clean_name(name) for name in entry.given.authors]
    if authors == metadata["authors"]:
        return []
    try:
        names = publication.author_names(client, metadata["doi"], authors)
    except http.SourceError as error:
        names, entry.lookup = [], f"no split author names, the lookup failed: {error}"
    split = [name.model_dump(mode="json") for name in names]
    try:
        label = keys.citation_label(keys.label_families({"authors": authors, "author_names": split}), metadata["year"])
    except ValueError as error:
        return [f"authors: {error}"]
    if metadata["author_names"] and not names:
        entry.gone.append("cleared metadata.author_names")
    entry.gone.append("corrected metadata.authors")
    metadata.update(authors=authors, citation_label=label, author_names=split)
    return []


def _correct_publication(entry: _Entry) -> None:
    """Replace the given fields of a stored work's publication data and name them as corrected; the record model judges the values."""
    given, metadata = entry.given.publication, entry.data["metadata"]
    stored = metadata["publication"] or {"providers": [], "corrected": []}
    changed = {name: value for name, value in given.items() if stored.get(name) != value}
    entry.gone += [f"{'cleared' if value is None else 'corrected'} metadata.publication.{name}" for name, value in changed.items()]
    corrected = [name for name in schema.Publication.model_fields if name in {*stored["corrected"], *given}]  # in the record's order
    metadata["publication"] = {**stored, **given, "corrected": corrected}


def _settle_title(entry: _Entry, stored: schema.Work, given: _Identify) -> list[str]:
    """Keep the stored title of an identified work where its PDF's first pages hold it and none is given; a display title equal to it follows.

    Return a warning when the PDF does not show the title of the provider's record: the id may be another work's. An id whose title
    and first author both name another work is refused, unless the PDF shows that title: then a warning says so.

    Raises
    ------
    ValueError
        With this refusal.

    """
    metadata, display, title = entry.data["metadata"], entry.data["display"], stored.metadata.title
    problem = importer.title_problem(metadata["title"], entry.texts[1]) if entry.texts is not None else ""
    if entry.another and (problem or entry.texts is None):
        msg = f"identify: {entry.another}; give the work's own id"
        raise ValueError(msg)
    warnings = [f"{stored.key}: its PDF's {problem}; look whether the identity is this work's"] if problem else []
    warnings += [f"{stored.key}: {entry.another}, but its PDF shows that title; look whether that is the same work"] if entry.another else []
    if not given.title and entry.texts is not None and not importer.title_problem(title, entry.texts[1]):
        metadata["title"] = title
    if display["title"] == title:
        display["title"] = metadata["title"]
    return warnings


def _plan_new(entries: Sequence[_Entry], project: store.Project, folder: Path, client: http.JsonClient, errors: list[str]) -> None:
    """Set the data, names and PDF of the new works among the entries, and the PDF, identity, authors and publication data given with a stored one."""
    works = project.works.items()
    # the identities a new work must not repeat; a DOI, an OpenAlex id and a PDF's sha256 never collide
    held = {schema.normalize_doi(work.metadata.doi): f"work {key}" for key, work in works if work.metadata.doi}
    held |= {work.metadata.openalex_id: f"work {key}" for key, work in works if work.metadata.openalex_id}
    held |= {work.metadata.pdf.sha256: f"work {key}" for key, work in works if work.metadata.pdf and work.metadata.pdf.sha256}
    files = list(pdfs.pdf_files(folder))
    named: list[tuple[_Entry, tuple[int | None, keys.CitationAuthors, str]]] = []
    for entry in entries:
        if (new := entry.given.new) is None:
            if entry.given.pdf is not None and entry.data:
                errors += [f"{entry.where}: {problem}" for problem in _attach(entry, project, folder, client.cache, files, held)]
            if entry.given.identify is not None and entry.data:
                errors += [f"{entry.where}: {problem}" for problem in _identify(entry, entry.given.identify, client, held)]
            if entry.given.authors and entry.data:
                errors += [f"{entry.where}: {problem}" for problem in _correct_authors(entry, client)]
            if entry.given.publication and entry.data:
                _correct_publication(entry)
            continue
        found = _found(client, new)
        try:
            metadata = _new_metadata(found, new)
            authors = _key_authors(metadata["authors"])
            if found is not None:  # before the key and the label, which take a conference paper's year from its publication data
                metadata, entry.lookup = publication.enrich(client, found, metadata)
            metadata["citation_label"] = keys.citation_label(keys.label_families(metadata), metadata["year"])
            keys.work_key(metadata["year"], authors, metadata["title"])  # refuses a year outside four digits
        except ValueError as error:
            errors.append(f"{entry.where}: {error}")
            continue
        fit, named_other = _compared(found, new, metadata)
        if fit == "another":
            errors.append(f"{entry.where}: {named_other}; give the work's own id, or none")
            continue
        if fit == "doubt":
            entry.lookup = "; ".join(filter(None, [entry.lookup, f"{named_other}; look whether that is the same work"]))
        own = _identities(metadata, new)
        problems = [f"it is {holder} already" for holder in dict.fromkeys(held[value] for value in own if value in held)]
        if entry.given.pdf is not None:
            problems += _read_pdf(entry, folder, client.cache, held)
        errors += [f"{entry.where}: {problem}" for problem in problems]
        digest = None if entry.pdf is None else entry.pdf[1]
        held |= {value: f"the work of {entry.where}" for value in (*own, digest) if value}  # reserved as accepted
        entry.data = {"metadata": metadata, "classification": {"core": False}, "display": {"title": metadata["title"]}}
        named.append((entry, (metadata["year"], authors, metadata["title"])))
    existing: dict[str, str | None] = {work.legacy_id: None for work in project.works.values()}  # a new legacy id is its key
    existing |= {key: work.metadata.pdf.name if work.metadata.pdf else None for key, work in project.works.items()}
    limit = keys.pdf_name_limit(common.paths.shared(folder).name, common.system.above(folder))
    for (entry, _), names in zip(named, keys.assign_names([values for _, values in named], existing, files=files, limit=limit), strict=True):
        entry.data |= {"key": names.key, "legacy_id": names.key}
        if entry.pdf is not None:
            entry.data["metadata"]["pdf"] = {"name": names.pdf_name, "sha256": entry.pdf[1], "source": entry.origin}
        entry.line = _outcome(f"new {names.key}", entry.data["metadata"])


def _texts(entry: _Entry, stored: schema.Work | None, folder: Path, cache: Path) -> _Texts | None:
    """Return the PDF name and usable page texts of a given PDF, or of a stored one for a section with quotes or an identification; None otherwise."""
    quoting = any(getattr(entry.given, name) for name in (_QUOTED | {"identify"}) & entry.given.model_fields_set)
    if entry.pdf is not None:  # always read: its title check needs the first pages
        name, texts = entry.data["metadata"]["pdf"]["name"], evidence.text.load_page_texts(entry.pdf[0], cache / _PAGES)
    elif stored is not None and stored.metadata.pdf is not None and quoting:
        name, texts = inputs.pdf_pages(folder, stored, cache / _PAGES)
    else:
        return None
    return name, evidence.text.usable_pages(texts)


def _unquoted_numbers(work: schema.Work, given: Iterable[str]) -> list[str]:
    """Return a warning for each given claim (a slot name) of the work that names a number none of its primary and supporting quotes holds."""
    lines: list[str] = []
    for name in given:
        statement: schema.Statement = getattr(work.claims, name)
        quotes = [statement.locator.quote, *(locator.quote for locator in statement.supporting)]
        if numbers := evidence.numbers.missing_numbers(statement.text, quotes):
            lines.append(f"{work.key}: claim {name} names {', '.join(numbers)}, which none of its quotes holds; add a `supporting` quote that does")
    return lines


def _unconnected(work: schema.Work, given: int, groups: Sequence[schema.MethodGroup]) -> list[str]:
    """Return a warning for each assignment of the work's last `given` implementations whose block and question share no method group.

    A group holds the blocks of its subgroups too, as on the page. A block and a question that no group names at all
    give none: the project connects them nowhere yet.
    """
    by_id = {group.id: group for group in groups}

    def blocks(group: schema.MethodGroup) -> set[str]:  # ends: `validate_records` refuses a cycle of subgroups
        return set(group.members).union(*(blocks(by_id[child]) for child in group.children if child in by_id))

    held = [(blocks(group), group.guides) for group in groups]
    lines: list[str] = []
    for item in work.implementations[len(work.implementations) - given :]:
        for assignment in item.assignments:
            naming = [(assignment.block in members, assignment.question in guides) for members, guides in held]
            if any(map(any, naming)) and not any(map(all, naming)):
                pair = f"{assignment.block} to {assignment.question}"
                lines.append(f"{work.key}: implementation {item.name!r} assigns {pair}, which no method group connects; check the assignment")
    return lines


def _plan_works(
    entries: Sequence[_Entry], project: store.Project, folder: Path, cache: Path, errors: list[str]
) -> tuple[dict[str, schema.Work], _Quotes, list[str]]:
    """Return the records of the entries with their given sections, their checked quotes and the warnings of given PDFs, claims and assignments."""
    works: dict[str, schema.Work] = {}
    quotes = _Quotes()
    warnings: list[str] = []
    for entry in entries:
        if not entry.data:
            continue
        key: str = entry.data["key"]
        quotes.record = key
        stored = project.works.get(key) if entry.given.new is None else None
        try:
            entry.texts = _texts(entry, stored, folder, cache)
            if stored is not None and entry.given.identify is not None:
                warnings += _settle_title(entry, stored, entry.given.identify)
            problem = "" if entry.pdf is None or entry.texts is None else importer.title_problem(entry.data["metadata"]["title"], entry.texts[1])
            warnings += [f"{key}: its PDF's {problem}; filed anyway, look at it again"] if problem else []
            errors += [f"{entry.where}: {problem}" for problem in _apply_sections(entry, quotes)]
            work = schema.Work.model_validate(entry.data)
        except (ValueError, OSError, RuntimeError) as error:  # PDFium's error is a RuntimeError
            errors += [f"{entry.where}: {reason}" for reason in _reasons(error)]
            continue
        warnings += _unquoted_numbers(work, [name for name, claim in entry.given.claims.items() if claim is not None])
        given = len(entry.given.implementations) + len(entry.given.add_implementations)  # one of them is empty
        warnings += _unconnected(work, given, project.taxonomy.method_groups)
        if "classification" in entry.given.model_fields_set:
            previous = None if stored is None else stored.classification
            problems = store.classification_problems(work.classification, project.settings, project.taxonomy, stored=previous)
            errors += [f"{entry.where}: classification: {problem}" for problem in problems]
        if key in works:
            errors.append(f"{entry.where}: work {key} is given twice")
        works[key] = work
    return works, quotes, warnings


def _exclusions(
    files: Sequence[tuple[Path, UpdateFile]],
    project: store.Project,
    works: Mapping[str, schema.Work],
    ledger: candidates.Ledger,
    errors: list[str],
) -> list[schema.Exclusion]:
    """Return the exclusions given that are not recorded so yet, each id once as first given, refusing an id that names nothing.

    `works` are the works as the call leaves them, which `until_pdf` is checked against.
    """
    done = {exclusion.id: exclusion for exclusion in project.exclusions}
    known = {*ledger.candidates, *project.works, *project.resources}
    added: dict[str, schema.Exclusion] = {}
    for path, update in files:
        for given in update.exclude:
            item = given if isinstance(given, schema.Exclusion) else schema.Exclusion(id=given, reason=_EXCLUDED)
            if item.until_pdf and (item.id not in works or works[item.id].metadata.pdf is not None):
                errors.append(f"{path}: exclude: {item.id!r} is no work without a PDF, so until_pdf does not fit it")
            elif item.id in added or done.get(item.id) == item or given in done:  # an id given alone keeps the recorded entry
                continue
            elif item.id in known:
                added[item.id] = item
            else:
                errors.append(f"{path}: exclude: {item.id!r} is neither a candidate nor a work or resource of the project")
    return list(added.values())


def store_files(folder: Path, cache: Path, paths: Sequence[Path], *, env: Mapping[str, str], transport: http.Transport = http.fetch) -> Stored:
    """Validate the update files against the project and write them, all or nothing, under the project lock.

    Parameters
    ----------
    folder : Path
        The project folder, on a supported file system.
    cache : Path
        Existing cache folder outside every project (API answers and `pages/`, `sources_identify.cache_client`).
    paths : Sequence[Path]
        Update files (`UpdateFile`).
    env : Mapping[str, str]
        The environment; it may hold `OPENALEX_API_KEY`.
    transport : http.Transport
        The request function of the lookups.

    Returns
    -------
    Stored
        The summary the caller prints: one line per stored work and resource, the quote status counts, the unconfirmed
        quotes, the exclusions and the warnings.

    Raises
    ------
    ValueError
        If a file, an entry, a given PDF whose file no longer has its planned sha256, the resulting records or a
        blocked place of their PDFs (`project_pdfs.filing_problem`, checked once the records pass) are refused (the
        message lists every reason found; nothing is written), or the project does not load.
    common.locks.LockError
        If another writer holds the project lock, or the cache folder lies inside a project.
    http.SourceError
        If a lookup fails; nothing is written.

    """
    errors: list[str] = []
    files = _read(paths, errors)
    if errors:
        raise _refusal(errors)
    common.locks.require_supported(folder)
    client = identify.cache_client(cache, env, transport)
    with common.locks.hold_project(folder, _HELD):
        project = store.load_project(folder)
        ledger = candidates.load(folder, project.exclusions)
        entries = [_Entry(path, f"{path}: works[{index}]", work) for path, update in files for index, work in enumerate(update.works)]
        for entry in entries:
            if (key := entry.given.key) is not None:
                if key in project.works:
                    entry.data, entry.line = project.works[key].model_dump(mode="json"), f"stored {key}"
                else:
                    errors.append(f"{entry.where}: {key!r} is no work of the project")
        _plan_new(entries, project, folder, client, errors)
        lookups = [f"{entry.data['key']}: {entry.lookup}" for entry in entries if entry.lookup and entry.data]
        works, quotes, warnings = _plan_works(entries, project, folder, cache, errors)
        stored_works = {**project.works, **works}
        excluded = _exclusions(files, project, stored_works, ledger, errors)
        read = {entry.data["key"]: entry.texts for entry in entries if entry.texts is not None}
        resources, lines = _plan_resources(files, project, lambda given: _linked_texts(given, stored_works, read, folder, cache), quotes, errors)
        projected = replace(project, works=stored_works, resources={**project.resources, **resources})  # the project the writes give
        try:
            store.validate_records(project.settings, project.taxonomy, projected.works, projected.resources)
        except ValueError as error:
            errors.append(str(error))
        else:  # only records that pass give their PDF folders (a cluster outside the taxonomy has none)
            written = [entry.data["metadata"]["pdf"]["name"] for entry in entries if entry.pdf is not None]
            if (problem := pdfs.filing_problem(folder, projected, written)) is not None:
                errors.append(problem)
        # each planned PDF read again before the first write: a changed one refuses the call, the writes file the bytes checked
        planned = [(entry.data["metadata"]["pdf"]["name"], _planned_bytes(*entry.pdf, errors)) for entry in entries if entry.pdf is not None]
        if errors:
            raise _refusal(errors)
        slot = folder / common.paths.SLOT
        common.files.ensure_folders(common.paths.pdfs(folder))
        for name, content in planned:
            common.files.write_new_bytes(common.paths.pdfs(folder) / name, content, temporary=slot)
        for key, work in works.items():
            store.write_record(folder / common.paths.WORKS / f"{key}.yaml", work, temporary=slot)
        for key, resource in resources.items():
            store.write_record(folder / common.paths.RESOURCES / f"{key}.yaml", resource, temporary=slot)
        names = tuple(item.id for item in excluded)
        if excluded:
            kept = [item for item in project.exclusions if item.id not in names]
            store.write_record(folder / common.paths.EXCLUSIONS_FILE, [*kept, *excluded], temporary=slot)
        pdfs.file_pdfs(folder, store.load_project(folder))
    lines = [*(_line(entry.line, entry.gone) for entry in entries), *lines]
    return Stored(tuple(lines), dict(sorted(quotes.statuses.items())), names, (*lookups, *warnings), tuple(quotes.unconfirmed))
