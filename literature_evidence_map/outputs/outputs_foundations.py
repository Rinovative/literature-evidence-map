"""The foundations of a literature project: the works others build on or compare with, each with what it builds on itself, for the deck's diagrams.

Responsibilities:
  - Tell which work builds on which or compares with it (`foundations`): by a relation of a role in `ROLES`, never with
    itself; of several to one work the strongest counts
  - Give each foundation its bases and its followers with the relation that says so (`Foundation`), in the order shown
  - Name the resources a work uses, introduces or is implemented by (`resources`)
  - Give every work the name a diagram shows it by, all by one rule (`names`)
  - Tell whether the project's connections have the words a diagram needs (`labelled`)

Design principles:
  - A work that compares with another is its follower like one that builds on it; only what a work rests on, its bases and
    the weight of a foundation, counts building alone
  - The same works give the same foundations in the same order: every choice ends at the key

This module does NOT:
  - Leave out excluded works (`outputs_checks.shown_project` does, so every relation of a work names a given one), place or
    draw anything or check a relation's quote

Notes:
  Foundations stand by the number of the works that build on them, then of all their followers, then the newer first, then
  by key; the bases of a work in the same order. Its followers stand by role, those that extend it first and those that
  compare with it last, then by the number of works that build on them, the core ones first, then as the foundations.

"""

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

from literature_evidence_map.project import project_schema as schema

MANY = 12  # followers up to which a diagram gives each its box; with more it shows them in groups
COMPARES = "compares"
ROLES = ("extends", "adopts", "uses", COMPARES)  # the relations a diagram shows, the strongest first; by all but the last a work builds on another
_FIRST_NAME_END = re.compile(r",| et al\.| \(| [0-9]{4}\b")  # what follows the first name of a citation label
_TERM_END = " \N{MIDDLE DOT} "  # what stands between the term and the rest of a work's display title


@dataclass(frozen=True, slots=True)
class Link:
    """A connection of a foundation: the work at its other end, the relation, held by the follower's record, and how many works build on `work`."""

    work: schema.Work
    relation: schema.Relation
    followers: int


@dataclass(frozen=True, slots=True)
class Foundation:
    """A work others build on or compare with (`followers`), with what it builds on itself (`bases`)."""

    work: schema.Work
    bases: tuple[Link, ...]
    followers: tuple[Link, ...]

    @property
    def builders(self) -> tuple[Link, ...]:
        """The followers that build on the work."""
        return tuple(link for link in self.followers if link.relation.role != COMPARES)


@dataclass(frozen=True, slots=True)
class Name:
    """What a diagram calls a work: its term (FNO), first author with year (Li 2021) and what it is; without a term the citation stands for it."""

    term: str
    cited: str
    what: str

    @property
    def short(self) -> str:
        """Return the name in one line: «FNO (Li 2021)»."""
        return f"{self.term} ({self.cited})" if self.cited else self.term


def _follows(work: schema.Work) -> dict[str, schema.Relation]:
    """Return the works the given one builds on or compares with, each with its strongest relation."""
    named: dict[str, schema.Relation] = {}
    for relation in sorted((item for item in work.relations if item.role in ROLES), key=lambda item: ROLES.index(item.role)):
        if relation.target != work.key:
            named.setdefault(relation.target, relation)
    return named


def foundations(works: Mapping[str, schema.Work]) -> tuple[Foundation, ...]:
    """Return the foundations of the shown works in the order of the module notes."""
    named = {key: _follows(work) for key, work in works.items()}
    followers: dict[str, list[str]] = {}
    for key, targets in named.items():
        for target in targets:
            followers.setdefault(target, []).append(key)

    def count(key: str) -> int:
        return sum(named[other][key].role != COMPARES for other in followers.get(key, ()))

    def rank(key: str) -> tuple[int, int, int, str]:
        return -count(key), -len(followers.get(key, ())), -(works[key].metadata.year or 0), key

    def standing(key: str, target: str) -> tuple[int, int, bool, int, int, str]:
        used, whole, newest, _ = rank(key)
        return ROLES.index(named[key][target].role), used, not works[key].classification.core, whole, newest, key

    return tuple(
        Foundation(
            works[key],
            tuple(
                Link(works[base], relation, count(base)) for base in sorted(named[key], key=rank) if (relation := named[key][base]).role != COMPARES
            ),
            tuple(Link(works[other], named[other][key], count(other)) for other in sorted(followers[key], key=lambda other: standing(other, key))),
        )
        for key in sorted(followers, key=rank)
    )


def bases(work: schema.Work) -> tuple[str, ...]:
    """Return the keys of the works the given one builds on, the strongest relation first."""
    return tuple(target for target, relation in _follows(work).items() if relation.role != COMPARES)


def resources(items: Iterable[schema.Resource]) -> dict[str, list[tuple[schema.Resource, schema.ResourceLinkRole, schema.Locator]]]:
    """Return by work the resources linked to it, each with its role and the place that says so, a resource once."""
    linked: dict[str, dict[str, tuple[schema.Resource, schema.ResourceLinkRole, schema.Locator]]] = {}
    for item in items:
        if (told := item.described_by) is not None:
            linked.setdefault(told.work, {})[item.key] = (item, "describes", told.locator)
        for link in item.work_links:
            linked.setdefault(link.work, {}).setdefault(item.key, (item, link.role, link.locator))
    return {key: list(found.values()) for key, found in linked.items()}


def names(works: Sequence[schema.Work]) -> dict[str, Name]:
    """Return what a diagram calls each work: its short method name as term, the rest of its display title as what it is."""
    named = {}
    for work in works:
        first, year, title = _FIRST_NAME_END.split(work.metadata.citation_label)[0], work.metadata.year, work.display.title
        cited = first if year is None else f"{first} {year}"
        if term := (work.classification.method_short or "").strip():
            named[work.key] = Name(term, cited, "" if title == term else title.removeprefix(term + _TERM_END))
        else:
            named[work.key] = Name(cited, "", title)
    return named


def labelled(works: Iterable[schema.Work]) -> bool:
    """Whether any connection has its few words, so the project wants its diagrams (`outputs_connections` files them)."""
    return any(relation.gist is not None for work in works for relation in work.relations)
