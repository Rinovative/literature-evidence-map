"""The `bib-refresh` command's update of the publication data, split author names and PDF source of every work of a project.

Responsibilities:
  - Look up every work of a project by its stored DOI or, without one, its OpenAlex id (`sources_publication.lookup`)
    and replace its `metadata.publication` where the lookup gives other data, but for the fields corrected by hand
    (`schema.Publication.corrected`), each record written atomically
  - Give a work without split author names those Crossref confirms (`sources_publication.author_names`)
  - Give a journal article the year of its printed issue (`sources_publication.issue_dated`) with its date, in the label too
  - Give a citation label that shows the last words of the first authors' names their split family names (`De Groote`, not
    `Groote`), as a work filed today gets them
  - Give a filed PDF whose source names no address that of its arXiv stamp (`sources_import.arxiv_address`), as a PDF
    filed today gets it, so the outputs say of an older record too that its PDF is the preprint
  - Return one outcome line per work key in key order (module Notes)

Design principles:
  - One writer per project: the refresh holds the project lock (`common.locks.hold_project`) on a project on a supported
    file system and writes through the project's slot (`common.paths.SLOT`), like `store` and `import`
  - A record changes only in its publication data, where the lookup found data that differs, in its split author names,
    where it has none, in the year of its issue, in its label and in its PDF's source, where that is a bare file name; its
    authors and key stay, so a key may name another year than the record. A work without DOI or OpenAlex id, a miss and a
    failed lookup keep the publication data and the split, so a retry with the same cache folder changes nothing it
    already wrote

This module does NOT:
  - Search by title, change any other field, or judge the data against the PDF

Notes:
  Outcome lines (`<key>: <outcome>`):
    `added` (the work had none), `replaced`, `unchanged`, `no DOI or OpenAlex id`, `not found`, and
    `lookup failed: <reason>`, all of the publication data; `, author names added` follows where the split was filled, `, year of
    its issue` where the year changed, `, label corrected` where the label did and `, PDF from arXiv` where the source was.

"""

import os
from collections.abc import Mapping
from pathlib import Path

from literature_evidence_map import common
from literature_evidence_map.sources import sources_http as http
from literature_evidence_map.sources import sources_identify as identify
from literature_evidence_map.sources import sources_import as importer
from literature_evidence_map.sources import sources_publication as publication

from . import project_keys as keys
from . import project_pdfs as pdfs
from . import project_schema as schema
from . import project_store as store

_HELD = "another writer of the project runs"


def _looked_up(client: http.JsonClient, metadata: schema.Metadata) -> tuple[str, dict[str, object]]:
    """Return the outcome of the lookup of the work's publication data and the fields it changes."""
    if not (metadata.doi or metadata.openalex_id):
        return "no DOI or OpenAlex id", {}
    try:
        found = publication.lookup(client, metadata.doi, metadata.openalex_id)
        names = [] if metadata.author_names else publication.author_names(client, metadata.doi, metadata.authors)
        dated = publication.issue_dated(client, metadata.doi, metadata.year)
    except http.SourceError as error:
        return f"lookup failed: {error}", {}
    changes: dict[str, object] = {**dated, **({"author_names": names} if names else {})}
    if found is not None and (held := metadata.publication) is not None:  # what was corrected by hand stays
        found = found.model_copy(update={name: getattr(held, name) for name in ("corrected", *held.corrected)})
    if found is None or found == metadata.publication:
        return "not found" if found is None else "unchanged", changes
    return "added" if metadata.publication is None else "replaced", changes | {"publication": found}


def _relabelled(metadata: schema.Metadata, year: int | None) -> dict[str, object]:
    """Return the label with the work's year in place of the earlier `year` and the split family names in place of their last words.

    Nothing is returned where neither changes the label.
    """
    label = metadata.citation_label.replace(f"({keys.NO_YEAR_LABEL if year is None else year}", f"({metadata.year or keys.NO_YEAR_LABEL}")
    shown = ", ".join(keys.display_families(metadata.authors)[:2])
    split = ", ".join(name.family for name in metadata.author_names[:2])
    if split and label.startswith(f"{shown} "):
        label = split + label.removeprefix(shown)
    return {} if label == metadata.citation_label else {"citation_label": label}


def _stamped(metadata: schema.Metadata, files: Mapping[str, Path], cache: Path) -> dict[str, object]:
    """Return the PDF record with the address of its arXiv stamp as its source, nothing when it names an address or has no readable stamp."""
    pdf = metadata.pdf
    if pdf is None or pdf.name not in files or "://" in (pdf.source or ""):
        return {}
    try:
        address = importer.arxiv_address(files[pdf.name], cache)
    except ValueError:  # a PDF that cannot be read shows no stamp
        return {}
    return {"pdf": pdf.model_copy(update={"source": address})} if address else {}


def refresh(folder: Path, cache: Path, *, env: Mapping[str, str] = os.environ, transport: http.Transport = http.fetch) -> tuple[str, ...]:
    """Refresh the publication data, missing author names and PDF sources of a project's works under its lock and return one outcome line per work.

    Parameters
    ----------
    folder : Path
        The project folder, on a supported file system.
    cache : Path
        Existing cache folder outside every project (`sources_identify.cache_client`).
    env : Mapping[str, str]
        The environment; it may hold `OPENALEX_API_KEY`.
    transport : http.Transport
        The request function of the lookups.

    Raises
    ------
    ValueError
        If the project does not load, a cache file is refused or two files below `pdfs/` share a name.
    common.locks.LockError
        If the project lies on no supported file system, another writer holds its lock, or the cache folder lies inside a
        project.

    """
    common.locks.require_supported(folder)
    client = identify.cache_client(cache, env, transport)
    lines: list[str] = []
    with common.locks.hold_project(folder, _HELD):
        files = pdfs.pdf_files(folder)
        for key, work in store.load_project(folder).works.items():
            outcome, changes = _looked_up(client, work.metadata)
            changes |= _stamped(work.metadata, files, cache)
            changes |= _relabelled(work.metadata.model_copy(update=changes), work.metadata.year)
            if changes:
                record = work.model_copy(update={"metadata": work.metadata.model_copy(update=changes)})
                store.write_record(folder / common.paths.WORKS / f"{key}.yaml", record, temporary=folder / common.paths.SLOT)
            added = {
                "author_names": ", author names added",
                "year": ", year of its issue",
                "citation_label": ", label corrected",
                "pdf": ", PDF from arXiv",
            }
            lines.append(f"{key}: {outcome}{''.join(note for name, note in added.items() if name in changes)}")
    return tuple(lines)
