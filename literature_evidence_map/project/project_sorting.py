"""The one sorting of a project's works: topic clusters with their sub-themes, the sections of deck, workbook and PDF folders.

Responsibilities:
  - List the sections of a taxonomy (`sections`): each topic cluster, directly followed by its sub-themes (the entries of
    `topic_clusters.yaml` whose `parent` names it), with its numbers, deck heading, cell text and PDF folder
  - Return the section of a work by its `classification.cluster` (`section_of`)
  - Group and order the works as deck and workbook list them (`chapters`): a chapter per tier, then the works without a
    tier; inside a chapter the sections in their order, then the works without cluster; inside a section the newest first
  - Return the folder below `pdfs/` a work's PDF belongs in (`pdf_folder`): its section's folder, a subfolder per tier
    that is not core, named by the tier's key
  - Return the method families of a work as page and workbook group it (`work_families`)

Design principles:
  - Pure: no files, the same taxonomy, settings and works always give the same sections, order and folders
  - Clusters and sub-themes are numbered from 1 in the order of `topic_clusters.yaml`, sub-themes per cluster; folder
    numbers have two digits, so `02.10` sorts after `02.09`
  - Folder names come from the entries' `short` names and the tiers' keys through `project_keys.folder_name`, at most
    `project_keys.MAX_PART` characters for a section and `_TIER_CHARS` for a tier, so that the paths of the PDFs keep
    within what Windows opens (`project_keys.pdf_name_limit`); the number prefix keeps two sections apart whose names agree

This module does NOT:
  - Move, list or read PDFs (`project_pdfs`) or check the parents of sub-themes (`project_store` does on load)
  - Order the workbook's outline and implementations sheets (`outputs_xlsx`)
"""

from dataclasses import dataclass
from pathlib import PurePosixPath

from . import project_keys as keys
from . import project_schema as schema
from . import project_store as store

_TIER_CHARS = 4  # characters of a tier's folder name, as `project_keys.pdf_name_limit` counts them
_TEXT_JOIN = " \N{SINGLE RIGHT-POINTING ANGLE QUOTATION MARK} "  # between a cluster's and its sub-theme's label in a cell


@dataclass(frozen=True, slots=True)
class Section:
    """A topic cluster or sub-theme with its place in the sorting.

    Attributes
    ----------
    key : str
        The cluster's or sub-theme's key.
    root : str
        The key of its cluster; equal to `key` for a cluster.
    numbers : tuple[int, ...]
        `(2,)` for the second cluster, `(2, 3)` for that cluster's third sub-theme.
    name : str
        The numbered label of its own: `2 <cluster label>`, `2.3 <sub-theme label>`.
    title : str
        Deck heading: `2 <cluster label>`, `2.3 <cluster short> · <sub-theme label>`.
    text : str
        Cell text: `<cluster label>`, or for a sub-theme the cluster label and its own joined by `_TEXT_JOIN`.
    folder : PurePosixPath
        Folder below `pdfs/`: `02_<cluster short>`, `02_<cluster short>/02.03_<sub-theme short>` (folder names).

    """

    key: str
    root: str
    numbers: tuple[int, ...]
    name: str
    title: str
    text: str
    folder: PurePosixPath


def sections(taxonomy: store.Taxonomy) -> tuple[Section, ...]:
    """Return each topic cluster, directly followed by its sub-themes, in the order of `topic_clusters.yaml`.

    Raises
    ------
    ValueError
        When a `short` name leaves no ASCII letter or digit for a folder name (`project_keys.folder_name`).

    """
    found: list[Section] = []
    clusters = [cluster for cluster in taxonomy.topic_clusters if cluster.parent is None]
    for number, cluster in enumerate(clusters, start=1):
        folder = PurePosixPath(f"{number:02d}_{keys.folder_name(cluster.short)}")
        heading = f"{number} {cluster.label}"
        found.append(Section(cluster.key, cluster.key, (number,), heading, heading, cluster.label, folder))
        subthemes = [entry for entry in taxonomy.topic_clusters if entry.parent == cluster.key]
        for place, sub in enumerate(subthemes, start=1):
            name, title = f"{number}.{place} {sub.label}", f"{number}.{place} {cluster.short} · {sub.label}"
            subfolder = folder / f"{number:02d}.{place:02d}_{keys.folder_name(sub.short)}"
            found.append(Section(sub.key, cluster.key, (number, place), name, title, f"{cluster.label}{_TEXT_JOIN}{sub.label}", subfolder))
    return tuple(found)


def section_of(taxonomy: store.Taxonomy, work: schema.Work) -> Section | None:
    """Return the section of the work's `classification.cluster`, None without one.

    Raises
    ------
    KeyError
        When the cluster is no key of the taxonomy (a loaded project never holds one).

    """
    cluster = work.classification.cluster
    return None if cluster is None else {section.key: section for section in sections(taxonomy)}[cluster]


@dataclass(frozen=True, slots=True)
class Chapter:
    """The works of one tier in the order deck and workbook list them.

    Attributes
    ----------
    tier : schema.Tier | None
        The tier, None for the works without one (every work of a project without tiers).
    groups : tuple[tuple[Section | None, tuple[schema.Work, ...]], ...]
        The works by section in the order of `sections`, those without cluster last under None; no empty group.

    """

    tier: schema.Tier | None
    groups: tuple[tuple[Section | None, tuple[schema.Work, ...]], ...]

    @property
    def works(self) -> tuple[schema.Work, ...]:
        """Return the works of every group in order."""
        return tuple(work for _, works in self.groups for work in works)


def chapters(project: store.Project) -> tuple[Chapter, ...]:
    """Return the works by tier in the order of the settings, then those without a tier of them: the one order of deck and workbook; no empty chapter.

    Inside a chapter the works follow the sections; inside a section the newest first, a work without year last, then
    citation label, then key.
    """
    places: dict[str | None, Section | None] = {**{section.key: section for section in sections(project.taxonomy)}, None: None}
    tiers = {tier.key for tier in project.settings.tiers}
    grouped: dict[str | None, dict[str | None, list[schema.Work]]] = {}
    for work in sorted(project.works.values(), key=lambda work: (-(work.metadata.year or 0), work.metadata.citation_label, work.key)):
        tier = work.classification.tier if work.classification.tier in tiers else None
        grouped.setdefault(tier, {}).setdefault(work.classification.cluster, []).append(work)
    return tuple(
        Chapter(tier, tuple((place, tuple(found[key])) for key, place in places.items() if key in found))
        for tier in (*project.settings.tiers, None)
        if (found := grouped.get(tier.key if tier else None))
    )


def work_families(taxonomy: store.Taxonomy, work: schema.Work) -> tuple[str, ...]:
    """Return the codes of the work's method families: its `method_tags`, then the family its method names, each once."""
    named = (method.family for method in taxonomy.methods if method.name == work.classification.method and method.family is not None)
    return tuple(dict.fromkeys([*work.classification.method_tags, *named]))


def pdf_folder(project: store.Project, work: schema.Work) -> PurePosixPath:
    """Return the folder below `pdfs/` of the work's PDF; the empty path for a work without cluster.

    The section's folder (`section_of`); inside it, for a project with tiers and a work of a tier that is not core, the
    subfolder of the tier's key (a folder name). A work of a core tier or without tier lies in the section's folder.
    """
    section = section_of(project.taxonomy, work)
    if section is None:
        return PurePosixPath()
    tier = next((tier for tier in project.settings.tiers if tier.key == work.classification.tier), None)
    if tier is None or tier.core:
        return section.folder
    return section.folder / keys.folder_name(tier.key, limit=_TIER_CHARS)
