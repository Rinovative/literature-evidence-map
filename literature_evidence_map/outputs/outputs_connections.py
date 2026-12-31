"""The words of the deck's diagrams: the connections without them listed for an agent, its answers checked and written into the records.

Responsibilities:
  - Find the connections the diagrams draw (`outputs_foundations.foundations`) that have no few words (`Relation.gist`) or,
    under a foundation on which more than `outputs_foundations.MANY` works build, no group (`Relation.group`); a comparison
    needs none
  - Run one step (`connect`): write the answers that pass the checks into the works' records, then list what is open under
    its foundation, each with its kind, the work's name and the sentence that says what is extended, taken over or compared
  - Check an answer: not blank, no longer than its field allows (the record model), no number that neither the sentence nor
    the quote nor a name of the two works holds, a group where one is asked; only a comparison may stand without words
    (`project_schema.NO_GIST`)
  - Count what a project that has diagrams still lacks (`missing`), which `build` names

Design principles:
  - The agent writes words only: which works are connected and by what kind stands in the records, each with its quote, and
    no answer can add, drop or turn a connection
  - An answer counts only while the list holds its mark on the very line the connection has now, so a late one, or one to a
    sentence changed since, reaches its own connection or none, and words once filed stay
  - The groups given before stand with their foundation, so a work added later joins them

This module does NOT:
  - Start an agent, choose the words or draw (`outputs_diagrams`)

Notes:
  `records/connections.txt` holds the instructions, then a line `# name` per foundation and below it a line
  `<mark><TAB><+, - or => <work><TAB><sentence>` per connection, below a refused one `! <reason> · was: <answer>`. The answers
  stand in `records/connections.answer.txt` as `<mark><TAB><words>[<TAB><group>]`. The list goes once nothing is open, the
  answer file once every line of it met a listed connection; the others stay.

"""

import os
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError

from literature_evidence_map import common, evidence
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

from . import outputs_agent_files as agent_files
from . import outputs_checks as checks
from . import outputs_foundations as foundations
from . import outputs_slide_texts as texts

_HELD = "another writer of the project runs"
_SIGNS = {"extends": "+", foundations.COMPARES: "="}  # of the kinds of a connection, `-` of the others
_HEAD = """\
A diagram draws how works connect: a box per work and an arrow to its foundation. Write the few words that stand on each arrow.
Below, a line with `#` names a foundation. Under it stand the works that build on it or compare with it: a mark, a tab, `+` (extends it),
`-` (takes something over) or `=` (compares with it) with the work's name, a tab, and a sentence on what exactly.

Words: two to five, at most 40 characters, in the language and spelling of the sentence. Say what of the foundation is added to or taken
over, not what the work then does with it, as concretely as the sentence does («irregular grids», «CylinderFlow dataset», «encoder and
decoder», «as baseline», «one of three methods»), for `=` on what or in what the two are compared («2D Darcy flow», «runtime and memory»):
a noun phrase in its basic form, without a full stop and without a verb such as «extends», «uses» or «compares», which the diagram shows.
Only from the sentence, nothing of your own knowledge and no number it does not hold. Name neither the work nor its foundation unless
nothing else is left. A sentence with `=` that says no more than that the one is compared with the other, or in which table, gets a single
`-` as its words.
Groups, only where the foundation's line ends with `[groups]` and never for `=`: sort its other works into three to six groups that do
something similar with it, at best four to ten works each and none with one work, each group named in at most 30 characters in the same
language («Other geometries», «Benchmarks»). Where the line names groups, `[groups: …]`, use these and add one only for a work that fits
none.

Write only answers, into `{answer}` beside this file, a line per connection and nothing else: its mark, copied, a tab,
the words and, where groups are asked, a tab and the group.
A line `! …` below a connection says why its last answer was refused: write a better one.
"""


@dataclass(frozen=True, slots=True)
class Connected:
    """What a run of `connect` left.

    `file` is the list for the agent, None when nothing is open; `open` and `filed` count connections, `refused` gives each
    refused answer, after its mark, its reason and `unused` holds the answer lines no connection has the mark of.
    """

    file: Path | None
    open: int
    filed: int
    refused: Mapping[str, str]
    unused: Sequence[str]


@dataclass(frozen=True, slots=True)
class _Entry:
    """A connection of the diagrams: the work that follows `base`, its relation and whether it needs a group."""

    work: schema.Work
    relation: schema.Relation
    base: schema.Work
    grouped: bool

    @property
    def open(self) -> bool:
        """Whether the connection lacks its words or the group it needs."""
        return self.relation.gist is None or (self.grouped and self.relation.group is None)


def _entries(project: store.Project) -> dict[str, _Entry]:
    """Return the connections of a shown project by mark, in the order of the diagrams."""
    found = [
        _Entry(link.work, link.relation, item.work, link in item.builders and len(item.builders) > foundations.MANY)
        for item in foundations.foundations(project.works)
        for link in item.followers
    ]
    found_by = {f"{entry.work.key} {entry.relation.id}": entry for entry in found}
    ordered = sorted(found_by)  # whatever is open, a connection keeps its mark
    asked = (f"{name} {(held := found_by[name].relation).role} {held.target} {held.detail}" for name in ordered)
    marks = dict(zip(ordered, agent_files.marks(asked), strict=True))
    return {marks[name]: entry for name, entry in found_by.items()}


def _answered(entry: _Entry, names: Mapping[str, foundations.Name], answer: str) -> schema.Relation | str:
    """Return the relation with the answer's words, those filed before kept, or why the answer is refused."""
    gist, _, group = (part.strip() for part in answer.partition("\t"))
    gist, group = entry.relation.gist or gist, entry.relation.group or group
    if entry.grouped and not group:
        return "the group is missing"
    told = [
        entry.relation.detail,
        entry.relation.citing.quote,
        *(f"{names[work.key].short} {names[work.key].what}" for work in (entry.work, entry.base)),
    ]
    if added := evidence.numbers.missing_numbers(gist, told, small=True):
        return f"the sentence does not hold the numbers {', '.join(added)}"
    try:
        return schema.Relation.model_validate(entry.relation.model_dump() | {"gist": gist, "group": group if entry.grouped else entry.relation.group})
    except ValidationError as error:
        return "; ".join(f"{'group' if 'group' in item['loc'] else 'words'}: {item['msg']}" for item in error.errors(include_url=False))


def _line(mark: str, entry: _Entry, names: Mapping[str, foundations.Name]) -> str:
    """Return the line of a connection in the open file."""
    return f"{mark}\t{_SIGNS.get(entry.relation.role, '-')} {names[entry.work.key].short}\t{' '.join(entry.relation.detail.split())}"


def _listed(entries: Mapping[str, _Entry], names: Mapping[str, foundations.Name], refused: Mapping[str, tuple[str, str]], answer: Path) -> str:
    """Return the content of the open file (module notes)."""
    groups: defaultdict[str, dict[str, None]] = defaultdict(dict)
    for entry in entries.values():
        if entry.relation.group:
            groups[entry.base.key][entry.relation.group] = None
    lines, base = [_HEAD.format(answer=answer.name)], ""
    for mark, entry in entries.items():
        if not entry.open:
            continue
        if entry.base.key != base:
            base = entry.base.key
            grouped = any(other.grouped for other in entries.values() if other.base.key == base)
            asked = f" [groups{': ' if groups[base] else ''}{' | '.join(groups[base])}]" if grouped else ""
            lines.append(f"# {texts.DOT.join(part for part in (names[base].short, names[base].what) if part)}{asked}")
        lines.append(_line(mark, entry, names))
        if mark in refused:
            lines.append("! {} \N{MIDDLE DOT} was: {}".format(*refused[mark]))
    return "\n".join([*lines, ""])


def missing(project: store.Project) -> int:
    """Return the connections without their words in a project that has diagrams, 0 for one without (`outputs_foundations.labelled`)."""
    shown = checks.shown_project(project)
    return sum(entry.open for entry in _entries(shown).values()) if foundations.labelled(shown.works.values()) else 0


def connect(project: Path) -> Connected:
    """File the answers to the listed connections and list what is open, under the project lock (module Responsibilities).

    Parameters
    ----------
    project : Path
        Project folder on a supported file system.

    Returns
    -------
    Connected
        The list for the agent, the counts, the refusals and the unused lines; `build` draws the diagrams once a
        connection has its words.

    Raises
    ------
    ValueError
        If the project does not load or the list or its answer file is no UTF-8 text; nothing is changed then.
    common.locks.LockError
        If another writer holds the project lock or the project lies on no supported file system.

    """
    folder = Path(os.path.realpath(project))
    common.locks.require_supported(folder)
    path, slot = folder / common.paths.CONNECTIONS, folder / common.paths.SLOT
    answers = agent_files.answer_path(path)
    with common.locks.hold_project(folder, _HELD):
        loaded = store.load_project(folder)
        entries = _entries(checks.shown_project(loaded))
        names = foundations.names([*loaded.works.values()])
        listed = {*agent_files.read_lines(path)} if path.is_file() else set()
        given: dict[str, str] = {}  # of two answers to one connection the later one
        unused = []
        for line in filter(str.strip, agent_files.read_lines(answers) if answers.is_file() else ()):
            mark, _, answer = line.partition("\t")
            if (entry := entries.get(mark.strip())) is None or _line(mark.strip(), entry, names) not in listed:
                unused.append(line)
            elif entry.open:  # else a run that was interrupted filed it already
                given[mark.strip()] = answer
        changed: defaultdict[str, dict[str, schema.Relation]] = defaultdict(dict)
        refused: dict[str, tuple[str, str]] = {}
        for mark, answer in given.items():
            if isinstance(relation := _answered(entries[mark], names, answer), str):
                refused[mark] = relation, " ".join(answer.split())
            else:
                changed[entries[mark].work.key][relation.id] = relation
        for key, relations in changed.items():
            work = loaded.works[key]
            record = work.model_copy(update={"relations": [relations.get(item.id, item) for item in work.relations]})
            store.write_record(folder / common.paths.WORKS / f"{key}.yaml", record, temporary=slot)
        entries = {
            mark: _Entry(entry.work, changed[entry.work.key].get(entry.relation.id, entry.relation), entry.base, entry.grouped)
            for mark, entry in entries.items()
        }
        left = sum(entry.open for entry in entries.values())
        if left:
            common.files.replace_text(path, _listed(entries, names, refused, answers), temporary=slot)
        else:
            path.unlink(missing_ok=True)
        if unused:
            common.files.replace_text(answers, "\n".join([*unused, ""]), temporary=slot)
        else:
            answers.unlink(missing_ok=True)
    reasons = {f"{mark} {answer}": reason for mark, (reason, answer) in refused.items()}
    return Connected(path if left else None, left, sum(map(len, changed.values())), reasons, unused)
