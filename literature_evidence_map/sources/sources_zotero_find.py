"""One round of finding the PDFs of a project's works through the user's Zotero library: take, clear, put.

Responsibilities:
  - Take: file the PDFs the project's collection holds for the works one is wanted for (`Project.wanted`), through the matching
    and the download of `sources_collect` and the filing of `project_update.store_files`, and remove from `inbox/zotero/` what
    the project holds; a PDF that does not show its work's title on its first pages is held there and named, for the caller to
    look at
  - Clear: delete the entries of works that hold their PDF now from the collection, which frees the group's storage, and those
    of works the project left out since for another reason than the missing PDF (module Notes)
  - Put: create an item for further wanted works that the collection and its sub-collections do not hold yet until enough
    entries wait for a search, and the collection first where the library has none, so that the collection is the one list of
    the PDFs the project misses
  - Mark the entries, so that the user sees in Zotero which PDFs are worth getting: the tag `WORTH` on a work that stays in
    the project without its PDF (one left out until its PDF has none), and in the field «Extra» how many works of the project
    cite it and its tier; each call brings the marks up to date (module Notes)
  - Remove the collections of the tool that hold nothing any more, this project's and those of every other (module Notes)
  - On request (`again`) clear the entries a search found nothing for as well, so that the same call puts their works in anew,
    without the tag, and Zotero searches them once more
  - Give each item the type of the stored publication data (`_kind`), title, authors, date, container, DOI and link
  - Count what the next call depends on: the entries still searched and those a search found nothing for (`NOT_FOUND`), and
    tell whether something else is left, which the notes name (`Round.open`)

Design principles:
  - Files first, deletes after: an interruption leaves at worst an entry whose PDF is filed already, which the next call clears
  - A file in Zotero goes only when it is accounted for by the closed list of the module Notes; any other one keeps its entry
  - An entry names the works it shares an id with, else each it matches alone (`sources_collect.matches`): one that
    names several is neither taken nor deleted, and a work an entry names is not put in again
  - A second call right after the first adds, files and deletes nothing
  - A search can find another paper, and `store` replaces no PDF: one without the title is filed only by the caller's own
    `store`, and the next call clears its entry; a PDF `store` refuses is named and does not keep the others from being filed
  - The project lock is held while the project's files and the library are worked on, and released for `store_files`, which
    takes it itself; every part reads the project anew
  - Every item type used has the field `DOI` (the templates of `api.zotero.org/items/new`, seen 2026-12-23)

This module does NOT:
  - Search for a PDF (Zotero does, on the user's computer), set or remove the tag `NOT_FOUND`, or wait for a result
  - Add a work to the project or look one up (`sources_collect`)

Notes:
  Deleted entries:
    only in a group library, never in the personal one; only in the collection whose name is exactly `<project title> - PDFs to
    find`, with an en dash, at the version the deletion carries; only an entry that names exactly one work of the project,
    that work's PDF lies in `pdfs/`, and the entry lies in no other collection, not even a sub-collection. Every file on
    the entry is that PDF (the same md5, stored in Zotero), a web page the browser connector saved or a link without a
    file. Also an entry without a file and without a note of the user whose work has no PDF and is excluded for good (not
    `until_pdf`), or, with `again`, whose entry has the tag `NOT_FOUND`. A note names each entry that another file or a PDF missing in `pdfs/`
    keeps, and in every library each that stays with a PDF or a note though its work is excluded without a PDF, since
    the user may want that work back. Zotero deletes the notes and attachments of an
    entry with it. When the library changes between the reading and the deletion, the collection's name and its entries are
    read again and it is tried once more.
  Changed entries:
    only in a group library, only the tag `WORTH` and the one line of «Extra» that begins with `_STANDING`, and only of an entry
    that names exactly one work of the project and lies in no other collection; every other tag and line stays. An entry the user
    changes meanwhile is left for the next call.
  Deleted collections:
    only in a group library, and only one whose name ends as the tool names its collections and that holds no item and no
    sub-collection; a library that changes meanwhile keeps them until the next call. A call that needs one makes it anew.

"""

import hashlib
import os
import tempfile
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any

import yaml

from literature_evidence_map import common, evidence
from literature_evidence_map.project import project_candidates as candidates
from literature_evidence_map.project import project_keys as keys
from literature_evidence_map.project import project_pdfs
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store
from literature_evidence_map.project import project_update as update

from . import sources_collect as collect
from . import sources_fetch as fetch
from . import sources_http as http
from . import sources_identify as identify
from . import sources_import as importer
from . import sources_zotero as zotero

NOT_FOUND = "no-pdf-found"  # the tag the Zotero plugin gives an entry its search finds nothing for
WORTH = "worth getting"  # the tag of a work that stays in the project without its PDF
AT_ONCE = 40  # entries that wait for a search at a time; a group's free storage holds about 60 PDFs
_ATTEMPTS = 2  # readings of a library that changes while its entries are deleted
_COLLECTION = "{} \N{EN DASH} PDFs to find"  # the name of the tool's collection by the project's title
_STANDING = "In the project: cited by "  # begins the tool's own line in the field «Extra» of an entry
_HELD = "another writer of the project runs"
_KINDS: Mapping[str, str] = MappingProxyType(  # by the types of Crossref and OpenAlex; OpenAlex's `article` depends on its container
    {
        "journal-article": "journalArticle",
        "proceedings-article": "conferencePaper",
        "proceedings": "book",
        "book": "book",
        "monograph": "book",
        "edited-book": "book",
        "reference-book": "book",
        "book-chapter": "bookSection",
        "book-section": "bookSection",
        "book-part": "bookSection",
        "reference-entry": "bookSection",
        "dissertation": "thesis",
        "masters-thesis": "thesis",  # only given by hand (`schema.CORRECTED_TYPES`)
        "report": "report",
        "posted-content": "preprint",
        "preprint": "preprint",
    }
)
_CONTAINERS: Mapping[str, str] = MappingProxyType(  # the field of the container's title by item type; the others have none
    {
        "journalArticle": "publicationTitle",
        "conferencePaper": "proceedingsTitle",
        "bookSection": "bookTitle",
        "book": "series",
        "report": "seriesTitle",
        "preprint": "repository",
    }
)


@dataclass(frozen=True, slots=True)
class Round:
    """The outcome of a call: what it filed, deleted and added, what the collection then holds, and what it could not do."""

    collection: str
    filed: tuple[str, ...]  # the keys of the works
    deleted: int
    added: int
    searching: int  # entries without a file and without the tag `NOT_FOUND`
    not_found: int  # entries without a PDF, with the tag
    left: int  # works without a PDF and without an entry
    open: bool  # an entry has a file but its work no PDF, or `_clear` left an entry or a PDF for a reason the notes give
    notes: tuple[str, ...]


# ---------------------------------------------------------------- the new items
def _kind(publication: schema.Publication | None) -> str:
    """Return the Zotero item type of the stored publication type, `document` for an unknown or a missing one."""
    if publication is None:
        return "document"
    if "type" not in publication.corrected and publication.providers[:1] != ["crossref"]:  # OpenAlex calls a proceedings paper an article
        if publication.container_kind == "proceedings":
            return "conferencePaper"
        if (publication.type, publication.container_kind) == ("article", "journal"):
            return "journalArticle"
    return _KINDS.get(publication.type or "", "document")


def _creators(metadata: schema.Metadata) -> list[dict[str, str]]:
    """Return the authors with family and given names: the stored split names, else each display name split before its last word."""
    if metadata.author_names:
        names = [(name.family, name.given or "") for name in metadata.author_names]
    else:
        families = keys.display_families(metadata.authors)
        names = [(family, name.strip().removesuffix(family).strip()) for name, family in zip(metadata.authors, families, strict=True) if family]
    return [{"creatorType": "author", "firstName": given, "lastName": family} for family, given in names]


def _marks(project: store.Project) -> dict[str, tuple[bool, str]]:
    """Return for each work whether its PDF is missing and worth getting, and the line on its standing (module Responsibilities)."""
    excluded = {exclusion.id for exclusion in project.exclusions}
    tiers = {tier.key: tier.label for tier in project.settings.tiers}
    linked = ({link.target for link in work.relations if link.role != "uses_block"} for key, work in project.works.items() if key not in excluded)
    citing = Counter(target for targets in linked for target in targets)
    marks: dict[str, tuple[bool, str]] = {}
    for key, work in project.works.items():
        cited = f"{_STANDING}{citing[key]} work{'' if citing[key] == 1 else 's'}"
        marks[key] = work.metadata.pdf is None and key not in excluded, ", ".join(filter(None, (cited, tiers.get(work.classification.tier or ""))))
    return marks


def _marked(tags: Sequence[Mapping[str, Any]], extra: str, mark: tuple[bool, str]) -> dict[str, Any]:
    """Return the tags and the field «Extra» of an entry with the marks of its work, all else in them as it is."""
    (worth, standing), lines = mark, extra.splitlines()
    others = [tag for tag in tags if tag.get("tag") != WORTH]
    own = [line for line in lines if line.startswith(_STANDING)]
    return {
        "tags": list(tags) if worth == (len(others) < len(tags)) else [*others, *([{"tag": WORTH}] if worth else [])],
        "extra": extra if own == [standing] else "\n".join([standing, *(line for line in lines if line not in own)]),
    }


def _item(work: schema.Work, collection: str, pages: Mapping[str, str], mark: tuple[bool, str]) -> dict[str, Any]:
    """Return the new Zotero item of a work, in the collection with this key; `pages` as `candidates.hit_pages` gives them.

    Zotero opens and searches its address, so that is a page of the work or none, never a web search.
    """
    metadata, publication = work.metadata, work.metadata.publication
    kind = _kind(publication)
    fields: dict[str, str | None] = {
        "title": metadata.title,
        "date": metadata.publication_date or str(metadata.year or ""),
        "DOI": schema.normalize_doi(metadata.doi or ""),
        "url": candidates.address(work, pages),
    }
    if publication is not None and kind in _CONTAINERS:
        fields[_CONTAINERS[kind]] = publication.container
    filled = {name: value for name, value in fields.items() if value}
    return {"itemType": kind, **filled, "creators": _creators(metadata), **_marked([], "", mark), "collections": [collection], "relations": {}}


# ---------------------------------------------------------------- the parts of a round
def _matched(project: store.Project, items: Sequence[zotero.Item]) -> list[tuple[zotero.Item, str]]:
    """Return the items that name exactly one work of the project, each with its key."""
    return [(item, min(names)) for item, names in collect.matches(project.works, items) if len(names) == 1]


def _take(folder: Path, project: store.Project, library: zotero.Library, items: Sequence[zotero.Item]) -> tuple[dict[str, Path], list[str]]:
    """Download a PDF for each work one is wanted for that an item has; return them by work key and why others are not taken."""
    wanted = project.wanted
    works: dict[str, collect.Entry] = {}
    for item, key in _matched(project, [item for item in items if item.attachments]):
        if key in wanted:
            work = works.setdefault(key, collect.Entry([0], wanted[key].metadata.title, []))
            work.attachments += [(0, attachment) for attachment in item.attachments]
    source = collect.Source(Path())
    collect._download_pdfs(folder, library, works.values(), [source])  # noqa: SLF001 - the one download of a work's PDF from Zotero
    held = {pdf.sha256: work.metadata.title for work in project.works.values() if (pdf := work.metadata.pdf) and pdf.sha256}
    collect._assign_pdfs(works.values(), held, [source])  # noqa: SLF001 - as above: a PDF another work has is not filed twice
    return {key: work.pdf for key, work in works.items() if work.pdf is not None}, source.notes


def _checked(cache: Path, project: store.Project, pdfs: Mapping[str, Path]) -> tuple[dict[str, Path], list[str]]:
    """Return the PDFs that show their work's title on the first pages, and a note for each other one."""
    sure: dict[str, Path] = {}
    notes: list[str] = []
    for key, pdf in pdfs.items():
        try:
            pages = evidence.text.usable_pages(identify.load_texts(pdf, cache))
            problem = importer.title_problem(project.works[key].metadata.title, pages)
        except ValueError as error:  # an unreadable PDF
            problem = " ".join(str(error).split())
        if problem:
            notes.append(
                f"the PDF of {key} is not filed, {problem}: look at {pdf}; if it is this work, file it by `store` with its key and this path"
            )
        else:
            sure[key] = pdf
    return sure, notes


def _file(folder: Path, cache: Path, pdfs: Mapping[str, Path], env: Mapping[str, str], transport: http.Transport) -> list[str]:
    """File the PDFs with their works through `store_files`, one by one where it refuses them together; return its warnings and refusals."""
    if not pdfs:
        return []
    with tempfile.TemporaryDirectory(dir=common.locks.temporary_folder()) as scratch:
        path = Path(scratch) / "zotero-find.yaml"
        entries = [{"key": key, "pdf": str(pdf)} for key, pdf in pdfs.items()]
        path.write_text(yaml.safe_dump({"works": entries}, allow_unicode=True), encoding="utf-8")
        try:
            return list(update.store_files(folder, cache, [path], env=env, transport=transport).warnings)
        except ValueError as error:
            if len(pdfs) == 1:
                return [f"the PDF of {', '.join(pdfs)} is not filed: {' '.join(str(error).split())}"]
    return [note for key, pdf in pdfs.items() for note in _file(folder, cache, {key: pdf}, env, transport)]


def _filed(folder: Path, project: store.Project, taken: Mapping[str, Path]) -> list[str]:
    """Return the works that hold a PDF now of those one was taken for, and remove the copies in `inbox/zotero/` of the PDFs the project holds."""
    files = project_pdfs.pdf_files(folder)
    held = {pdf.sha256: files.get(pdf.name) for work in project.works.values() if (pdf := work.metadata.pdf)}
    for path in (folder / common.paths.ZOTERO).glob("*.pdf"):
        content = path.read_bytes()
        filed = held.get(hashlib.sha256(content).hexdigest())
        if filed is not None and filed.read_bytes() == content:  # the record alone proves no file
            path.unlink()
    return [key for key in taken if project.works[key].metadata.pdf is not None]


def _is_accounted(file: Mapping[str, Any], digest: str) -> bool:
    """Return whether a file of an entry may go with it: a link, a web page the browser connector saved, or the PDF with this md5."""
    match file.get("linkMode"), file.get("contentType"):
        case ("linked_url", _) | ("imported_url", "text/html"):
            return True
        case ("imported_file" | "imported_url", "application/pdf"):
            return file.get("md5") == digest
    return False


def _clearable(folder: Path, project: store.Project, items: Sequence[zotero.Item], collection: str, *, again: bool) -> tuple[list[str], list[str]]:
    """Return the keys of the entries to delete (module Notes: deleted entries), and a note for each that a file or a missing PDF keeps."""
    files, wanted = project_pdfs.pdf_files(folder), project.wanted
    gone: list[str] = []
    notes: list[str] = []
    for item, key in _matched(project, items):
        pdf = project.works[key].metadata.pdf
        if item.data.get("collections") != [collection]:
            continue
        if pdf is None:
            if not (item.has_file or item.has_note) and (key not in wanted or (again and _is_tagged(item))):
                gone.append(item.data["key"])
            continue
        path = files.get(pdf.name)
        digest = hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest() if path else ""
        others = [str(file.get("title") or file.get("filename")) for file in item.files if not _is_accounted(file, digest)]
        if path and not others:
            gone.append(item.data["key"])
            continue
        lost = f"{pdf.name}, the PDF of {key}, is missing in {common.paths.PDFS}/"
        foreign = f"its PDF is not the one {key} holds, or it has another file ({'; '.join(others)}); delete in Zotero what is not needed"
        notes.append(f"the entry «{item.data.get('title')}» stays: {foreign if path else lost}")
    return gone, notes


def _clear(
    folder: Path, project: store.Project, library: zotero.Library, name: str, *, again: bool
) -> tuple[int, tuple[str, ...], list[zotero.Item], list[str]]:
    """Delete the entries that are done; return their number, the collection of this name with its sub-collections, the items left and the notes."""
    deleted = 0
    for attempt in range(1, _ATTEMPTS + 1):
        version = library.version()  # before the name and the entries are read, so a change of either stops the deletion too
        collections = library.collection(name, exact=True)
        items, loose = library.items(collections)
        gone, notes = _clearable(folder, project, items, collections[0], again=again) if items and library.is_group else ([], [])
        count = library.delete("items", gone, version) if gone else 0
        deleted += count
        if count == len(gone) or attempt == _ATTEMPTS:
            break
    if count < len(gone):
        notes.append(f"the library changed again while entries were deleted: {len(gone) - count} of them stay until the next call")
    if loose:
        notes.append(f"PDFs without an item are left out («Create Parent Item» in Zotero gives them one): {'; '.join(loose)}")
    return deleted, collections, [item for item in items if item.data["key"] not in gone[:count]], notes


def _mark(library: zotero.Library, named: Sequence[tuple[zotero.Item, set[str]]], collection: str, marks: Mapping[str, tuple[bool, str]]) -> None:
    """Bring the marks of the entries, each with the works it names, up to date (module Notes: changed entries)."""
    changes: list[dict[str, Any]] = []
    for item, names in named:
        if len(names) == 1 and item.data.get("collections") == [collection]:
            held: dict[str, Any] = {"tags": item.data.get("tags") or [], "extra": item.data.get("extra") or ""}
            if (fields := _marked(held["tags"], held["extra"], marks[min(names)])) != held:
                changes.append({"key": item.data["key"], "version": item.data["version"], **fields})
    library.update(changes)


def _remove_empty(library: zotero.Library) -> list[str]:
    """Delete the empty collections of the tool (module Notes: deleted collections) and return a note that names them."""
    version = library.version()
    empty = library.empty_collections(_COLLECTION.format(""))
    count = library.delete("collections", list(empty), version) if empty else 0
    return [f"collections deleted, since nothing is left in them: {'; '.join(list(empty.values())[:count])}"] if count else []


def _is_tagged(item: zotero.Item) -> bool:
    return any(tag.get("tag") == NOT_FOUND for tag in item.data.get("tags") or [])


# ---------------------------------------------------------------- the round
def find(  # noqa: PLR0913 - the project, the cache, the bound, the keys' environment and the two transports
    folder: Path,
    cache: Path,
    *,
    at_once: int = AT_ONCE,
    again: bool = False,
    env: Mapping[str, str] = os.environ,
    transport: http.Transport = http.fetch,
    zotero_transport: zotero.Transport = fetch.send,
) -> Round:
    """Take the PDFs Zotero found, clear their entries and put further works in (module Responsibilities).

    Parameters
    ----------
    folder : Path
        Project folder on a supported file system.
    cache : Path
        Existing cache folder outside every project folder, for the page texts of the filed PDFs.
    at_once : int
        Entries that wait for a search at most; those found nothing for do not count.
    again : bool
        Whether the works a search found nothing for are searched once more; only in a group library.
    env : Mapping[str, str]
        Environment that holds `ZOTERO_API_KEY`, a key with write access.
    transport, zotero_transport : http.Transport, zotero.Transport
        The request functions of `store_files` and of Zotero; tests inject fakes.

    Raises
    ------
    ValueError
        If the project does not load, the key is refused or several collections have the name.
    RuntimeError
        If the project lock is held or a folder is refused (`common.locks`), or a request fails (`http.SourceError`); what
        was filed, deleted and added before stays, and a further call goes on from there.

    """
    common.locks.require_supported(folder)
    identify.cache_client(cache, env, transport)  # makes the folder of the page texts, or refuses the cache before a PDF is taken
    with common.locks.hold_project(folder, _HELD):
        project = store.load_project(folder)
        library = zotero.open_library(env, write=True, transport=zotero_transport)
        collections = library.collection(_COLLECTION.format(project.settings.title), exact=True)
        taken, notes = _take(folder, project, library, library.items(collections)[0])
        taken, held = _checked(cache, project, taken)
    notes += held + _file(folder, cache, taken, env, transport)
    with common.locks.hold_project(folder, _HELD):
        project = store.load_project(folder)
        name = _COLLECTION.format(project.settings.title)
        filed = _filed(folder, project, taken)
        deleted, collections, items, kept = _clear(folder, project, library, name, again=again)
        notes += kept
        if not library.is_group:
            notes.append(f"nothing is deleted in {library.name}, only in a group: the entries stay as they are")
        bare = [item for item in items if not item.attachments]
        tagged = sum(map(_is_tagged, bare))
        waiting = sum(not item.has_file and not _is_tagged(item) for item in bare)
        if other := [str(item.data.get("title")) for item in bare if item.has_file and not _is_tagged(item)]:
            notes.append(f"entries with another file than a PDF, which Zotero does not search again: {'; '.join(other)}")
        wanted, named = project.wanted, collect.matches(project.works, items)
        unfiled = [(item, names) for item, names in named if item.has_file and names & wanted.keys()]  # with a file, their work still without PDF
        if several := [f"{item.data.get('title')} ({', '.join(sorted(names))})" for item, names in unfiled if len(names) > 1]:
            notes.append(f"entries that name several works are left alone; file the PDF with the right one by `store`: {'; '.join(several)}")
        left_out = {key for key, work in project.works.items() if work.metadata.pdf is None} - wanted.keys()
        kept_for = [(item, names) for item, names in named if names and names <= left_out and (item.attachments or item.has_note)]
        if back := sorted(f"{item.data.get('title')} ({', '.join(sorted(names))})" for item, names in kept_for):
            notes.append(f"entries with a PDF or a note whose work {common.paths.EXCLUSIONS_FILE} leaves out: {'; '.join(back)}")
        marks = _marks(project)
        if library.is_group and collections:
            _mark(library, named, collections[0], marks)
        new = [work for key, work in wanted.items() if not any(key in names for _, names in named)]
        added = new[: max(0, at_once - waiting)]
        if added:
            target = collections[0] if collections else library.create("collections", [{"name": name}])[0]
            pages = candidates.hit_pages(folder, project)
            library.create("items", [_item(work, target, pages, marks[work.key]) for work in added])
        if library.is_group:
            notes += _remove_empty(library)
    return Round(
        name, tuple(filed), deleted, len(added), waiting + len(added), tagged, len(new) - len(added), bool(unfiled or kept or back), tuple(notes)
    )
