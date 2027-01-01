"""The project's own texts in its second language: the open ones listed for agents, their answers checked and filed, the project translated.

Responsibilities:
  - Find the texts a project wrote in its own language: every field its models mark (`project_schema.OwnText`) and, in the
    figures and the lane diagram, the content of each text element and each accessible label; each distinct text once, with
    the stored titles and citation labels in it as placeholders (`{t1}`, `{t2}`), which the translation gets back; a filed pair
    from before a work was added gets that work's placeholder (`_Stored.moved`)
  - Run one step of a translation (`translate`): file the answers that pass the checks, drop the pairs whose source text the
    project no longer holds, and list what is open: first the names with the recurring words of the texts, then the texts
  - Check a translation: not blank, the same numbers (`evidence.numbers`, read in both directions), markup tags and
    `{…}` placeholders as its source, no more lines than its source in a drawing, and no broken rule of a field or a
    reference once the project is translated (the models and `project_store.validate_records`); a pair edited in the table
    by hand passes the same checks
  - Name the filed texts whose translation uses no word of a term's translation (a hint, never a refusal), those filed by the
    run itself first
  - Give `build` the shown project in the second language (`second_set`), or the number of texts that keep it from being built

Design principles:
  - The same source text has the same translation everywhere, so a name and the references to it stay equal; the texts of
    `records/translations/<language>.json` therefore map source text to translation
  - The names are decided together and before any sentence, which then carries the filed ones that occur in it
  - A text without three lower-case letters in a row is a code: it is never listed and stays as it is
  - An agent writes only answers: the mark of a text (`outputs_agent_files.marks`) and its translation
  - No answer is lost: a refused one stands in the next open file with its problem, a line no text belongs to stays in its
    answer file, and the new files are written before the old ones go; an open file nobody has answered stays as it is
  - Only the shown project (`outputs_checks.shown_project`) has to be translated; the pairs of an excluded record stay
  - Nothing outside `records/translations/` is changed

This module does NOT:
  - Translate a text, render an output or decide where an output is written

Notes:
  Table:
    `<language>.json`: `terms` (recurring words, each optional) and `texts` (every other pair, the names among them).
  Open files:
    `open/table.txt` and `open/texts_<n>.txt`: a head for the agent, `## Table` with the filed names and terms that occur
    in the file as `source = translation`, `## Texts` with a line `<mark><TAB><text>` per text below the heading of its
    work or part of the project, a line break as `⏎`; below a refused text `! <problem> · was: <translation>`.
  Answer files:
    `open/<name>.answer.txt`: a line `<mark><TAB><translation>` per text of `<name>.txt`.

"""

import dataclasses
import html
import itertools
import json
import os
import re
from collections import Counter, defaultdict
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType, NoneType, UnionType
from typing import Annotated, Any, Union, get_args, get_origin

from pydantic import BaseModel, ConfigDict, ValidationError

from literature_evidence_map import common, evidence
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

from . import outputs_agent_files as agent_files
from . import outputs_checks as checks

type _Change = Callable[[str, str, str], str]  # the text, the heading it is listed under and its field to the text that takes its place

LANGUAGES: Mapping[schema.Language, str] = MappingProxyType({"de": "German", "en": "English"})
TABLE = "table.txt"  # the open file of the names, which is answered before any other is written
_OTHER: Mapping[schema.Language, schema.Language] = MappingProxyType({"de": "en", "en": "de"})
_HELD = "another writer of the project runs"
_OPEN = common.paths.TRANSLATIONS / "open"
_FILE_WORDS = 8000  # words of texts in an open file, what one agent translates in one go
_NAMES, _WORDS = "Names", "Recurring words"  # the headings of the table file
_RECURRING, _WORD_TEXTS = 150, 10  # recurring words asked at most, and the texts each stands in at least
_DRAWING = "drawing"  # the field name given to the texts of the drawings, which are in no field of their own
# The marked fields that hold sentences; every other one holds a name, which the sentences use.
_SENTENCES = frozenset(
    {
        *("text", "description", "task", "meaning", "detail", "gist", "note", "reason", "configuration", "access_note", _DRAWING),
        *("purpose", "guidance", "project", "question", "important_when", "copy_text", "basis"),
    }
)
_WORD = re.compile(r"[a-zß-öø-ÿ]{3}")  # what a code (GNN, K1) lacks
_LONG_WORD = re.compile(r"[^\W\d_]{7,}")
_WHOLE = 6  # a term whose last word is shorter stands in a text only as it is, any other also inflected
_STEM = 3  # letters a word keeps at least when its ending is left out
_PLACEHOLDER = re.compile(r"\{t[0-9]+\}")  # of a stored title or label; a formula in a text may hold `{2}`
_MARKUP = re.compile(r"""</?[A-Za-z][\w-]*(?:\s+[\w:-]+\s*=\s*(?:"[^"]*"|'[^']*'))*\s*/?>|\{[^{}]*\}""")
_INSIDE = r"""(?:[^<>"']|"[^"]*"|'[^']*')*"""  # what stands in an SVG tag: a quoted value may hold any character
_TEXT_ELEMENT = re.compile(rf"(<text\b{_INSIDE}(?<!/)>)(.*?)(</text\s*>)", re.DOTALL)
_TAG = re.compile(rf"(<{_INSIDE}>)")
_LABEL = re.compile(r"""(\saria-label\s*=\s*)(?:"([^"]*)"|'([^']*)')""")
_BREAK, _WAS, _TEXTS = "⏎", " · was: ", "## Texts"
_HEAD = """\
Translate the texts below from {source} into {target}, as an expert of the field would write them.
Write no {source} in {target} words: before a line goes into the answer, read it alone, without its source, as an engineer whose first language is
{target}, and put right what they would not write so: the word order, a verb or adverb taken over word for word, a missing article. The meaning stays.
Each text stands behind a mark of a few letters and a tab; a line with `#` only names the work or part the texts below it belong to.
Write only answers, into `{answer}` beside this file: per text one line with its mark, copied, a tab and the translation, never the source text.
{purpose}
{spelling}
Keep numbers, abbreviations, formulas, markup tags and placeholders in braces {{…}} as they are; a placeholder may move within its text. Only a
thousands separator falls away (6,439 becomes 6439), since the other language reads it as a decimal.
`⏎` is a line break: write it as `⏎`, with no more lines than the text has and each about as short, since most stand in drawings.
A line `! …` below a text says why its last translation was refused: write a better one.
"""
_TABLE_PURPOSE = (
    "They are the project's names, which every later text uses: different names stay different and short ones short. "
    "Leave out a recurring word that is no term of the field."
)
_TEXTS_PURPOSE = "Use the translations of `## Table` for its terms, inflected as the sentence needs."
_SPELLING: Mapping[schema.Language, str] = MappingProxyType(
    {
        "de": "Write ss, never ß, as the outputs' own words do.",
        "en": "Use the spelling of the table and British spelling throughout.",
    },
)


class _Table(BaseModel):
    """Content of `<language>.json` (module notes)."""

    model_config = ConfigDict(extra="forbid")

    terms: dict[str, str] = {}
    texts: dict[str, str] = {}


@dataclass(frozen=True, slots=True)
class Translation:
    """What a run of `translate` left.

    `files` gives each open file its number of texts and words, `unused` each answer file its lines no text belongs to,
    `refused` each refused text its problem, and `hints` holds (term, its translation, text) where a filed translation
    uses no word of the term's, the texts filed by the run first. `translated`, `open` and `same` (a translation that
    equals its text) count the texts of the shown project.
    """

    language: schema.Language
    files: Mapping[Path, tuple[int, int]]
    unused: Mapping[Path, Sequence[str]]
    refused: Mapping[str, str]
    hints: Sequence[tuple[str, str, str]]
    translated: int
    open: int
    same: int


@dataclass(frozen=True, slots=True)
class SecondSet:
    """The shown project in its second language, None while `open` texts have no usable translation."""

    language: schema.Language
    project: store.Project | None
    open: int


@dataclass(frozen=True, slots=True)
class _Place:
    """The heading a text is listed under, whether any of its places takes it as a name and whether one is a drawing."""

    heading: str
    name: bool
    drawn: bool


@dataclass(frozen=True, slots=True)
class _Entry:
    """A text of an open file with its heading and, after a refusal, the problem and the refused translation."""

    text: str
    heading: str
    problem: str = ""
    was: str = ""


@dataclass(frozen=True, slots=True)
class _Folder:
    """The open folder as `translate` finds it: the entries of each open file by mark, and the filled lines of each answer file."""

    files: Mapping[Path, Mapping[str, _Entry]]
    answers: Mapping[Path, Sequence[str]]


# ---------------------------------------------------------------- the own texts of a project
class _Stored:
    """The stored titles and citation labels of a project's works, which no translation touches: placeholders stand for them."""

    def __init__(self, project: store.Project) -> None:
        found = {text for work in project.works.values() for text in (work.metadata.title, work.metadata.citation_label) if text.strip()}
        longest_first = "|".join(re.escape(text) for text in sorted(found, key=lambda text: (-len(text), text)))
        self.pattern = re.compile(rf"(?<!\w)(?:{longest_first})(?!\w)" if found else r"(?!)")
        self.known: dict[str, tuple[str, dict[str, str]]] = {}  # each text is asked for several times

    def taken_out(self, text: str) -> tuple[str, dict[str, str]]:
        """Return the text with a placeholder per stored string, numbered in order beside those it has, and the strings."""
        if text not in self.known:
            free = (mark for number in itertools.count(1) if (mark := f"{{t{number}}}") not in text)
            strings: dict[str, str] = {}

            def out(match: re.Match[str]) -> str:
                mark = next(free)
                strings[mark] = match[0]
                return mark

            self.known[text] = self.pattern.sub(out, text), strings
        return self.known[text]

    def moved(self, text: str, translation: str) -> tuple[str, str]:
        """Return a filed pair with every stored string in it, also of a work added since, as the placeholder `taken_out` gives it."""
        marks: defaultdict[str, list[str]] = defaultdict(list)
        numbers = itertools.count(1)

        def out(match: re.Match[str]) -> str:
            marks[match[0]].append(f"{{t{next(numbers)}}}")
            return marks[match[0]][-1]

        source = re.sub(rf"{self.pattern.pattern}|{_PLACEHOLDER.pattern}", out, text)
        whole = (
            string if _PLACEHOLDER.fullmatch(string) else rf"(?<!\w){re.escape(string)}(?!\w)" for string in sorted(marks, key=len, reverse=True)
        )
        found = re.compile("|".join(whole) or r"(?!)")
        return source, found.sub(lambda match: marks[match[0]].pop(0) if marks[match[0]] else match[0], translation)


def _mapped(value: Any, hint: Any, change: _Change, heading: str, name: str = "") -> Any:  # noqa: ANN401 - any value of a model field with its annotation
    """Return the value of the field `name` with every marked text in it changed, the value itself when none is."""
    if value is None:
        return None
    if isinstance(value, BaseModel):
        old = {key: getattr(value, key) for key in type(value).model_fields}
        new = {key: _mapped(old[key], info.rebuild_annotation(), change, heading, key) for key, info in type(value).model_fields.items()}
        changed = {key: item for key, item in new.items() if item is not old[key]}
        return value.model_copy(update=changed) if changed else value
    if get_origin(hint) is Annotated:
        inner, *marks = get_args(hint)
        if isinstance(value, str):
            return change(value, heading, name) if schema.OwnText() in marks else value
        return _mapped(value, inner, change, heading, name)
    if get_origin(hint) in (Union, UnionType):  # a field is optional, never of several types
        return _mapped(value, next(kind for kind in get_args(hint) if kind is not NoneType), change, heading, name)
    if isinstance(value, dict):
        pairs = {key: _mapped(item, get_args(hint)[1], change, heading, name) for key, item in value.items()}
        return value if all(pairs[key] is item for key, item in value.items()) else pairs
    if isinstance(value, list | tuple):
        kinds = get_args(hint)
        kinds = kinds[:1] * len(value) if isinstance(value, list) or kinds[-1] is Ellipsis else kinds
        items = [_mapped(item, kind, change, heading, name) for item, kind in zip(value, kinds, strict=True)]
        return value if all(new is item for new, item in zip(items, value, strict=True)) else type(value)(items)
    return value


def _drawing(svg: str, change: _Change, heading: str) -> str:
    """Return the drawing with its lettering and accessible labels changed: a text element is one text, a line per part between its tags."""

    def label(match: re.Match[str]) -> str:
        source = html.unescape(match[2] if match[2] is not None else match[3])
        new = change(source, heading, _DRAWING)
        return match[0] if new == source else f'{match[1]}"{html.escape(new)}"'

    def text(match: re.Match[str]) -> str:
        parts = _TAG.split(match[2])  # the texts at the even places, the tags between them
        places = [place for place in range(0, len(parts), 2) if parts[place].strip()]
        source = "\n".join(" ".join(html.unescape(parts[place]).split()) for place in places)
        new = change(source, heading, _DRAWING)
        if new == source:
            return match[0]
        lines = new.split("\n")
        for index, place in enumerate(places):
            parts[place] = html.escape(lines[index], quote=False) if index < len(lines) else ""
        return f"{match[1]}{''.join(parts)}{match[3]}"

    return _TEXT_ELEMENT.sub(text, _LABEL.sub(label, svg))


def _changed(project: store.Project, change: _Change) -> store.Project:
    """Return the project with every own text changed; nothing is validated."""
    taxonomy = {
        item.name: tuple(_mapped(entry, None, change, item.name.replace("_", " ").capitalize()) for entry in getattr(project.taxonomy, item.name))
        for item in dataclasses.fields(project.taxonomy)
    }
    extension = project.architecture
    if extension is not None:
        extension = dataclasses.replace(
            extension,
            document=_mapped(extension.document, None, change, "Architecture"),
            figures={key: _drawing(svg, change, "Drawings of the architecture") for key, svg in extension.figures.items()},
            lanes=_drawing(extension.lanes, change, "Drawings of the architecture"),
        )
    return dataclasses.replace(
        project,
        settings=_mapped(project.settings, None, change, "Project"),
        taxonomy=dataclasses.replace(project.taxonomy, **taxonomy),
        works=MappingProxyType({key: _mapped(work, None, change, work.display.title) for key, work in project.works.items()}),
        resources=MappingProxyType({key: _mapped(item, None, change, item.name) for key, item in project.resources.items()}),
        architecture=extension,
    )


def _texts(project: store.Project, strings: _Stored) -> dict[str, _Place]:
    """Return every own text of the project that is no code, its stored strings taken out, in the order of its first place."""
    found: dict[str, _Place] = {}

    def note(full: str, heading: str, name: str) -> str:
        text, _ = strings.taken_out(full)
        if _WORD.search(text):
            named, drawn = name not in _SENTENCES, name == _DRAWING
            first = found.get(text)
            found[text] = _Place(heading, named, drawn) if first is None else _Place(first.heading, first.name or named, first.drawn or drawn)
        return full

    _changed(project, note)
    return found


def _translated(project: store.Project, strings: _Stored, texts: Mapping[str, str]) -> tuple[store.Project, dict[str, set[str]]]:
    """Return the project in its other language, a text without a pair as it is, and the source texts behind each translated value."""
    sources: defaultdict[str, set[str]] = defaultdict(set)

    def exchange(full: str, _heading: str, _name: str) -> str:
        text, taken = strings.taken_out(full)
        if text not in texts:
            return full
        new = _PLACEHOLDER.sub(lambda mark: taken.get(mark[0], mark[0]), texts[text])
        sources[new].add(text)
        return new

    changed = _changed(project, exchange)
    return dataclasses.replace(changed, settings=changed.settings.model_copy(update={"language": _OTHER[project.settings.language]})), sources


# ---------------------------------------------------------------- checks
def _problem(text: str, translation: str, *, drawn: bool) -> str:
    """Return why the translation of a text is refused by itself, empty when it is not."""
    if not translation.strip():
        return "the translation is blank"
    numbers = evidence.numbers.missing_numbers
    if lost := numbers(text, [translation], small=True):
        return f"the translation lacks the numbers {', '.join(lost)}"
    if added := numbers(translation, [text], small=True):
        return f"the text does not hold the numbers {', '.join(added)}"
    source, target = Counter(_MARKUP.findall(text)), Counter(_MARKUP.findall(translation))
    if source != target:
        return f"markup tags or placeholders differ from the text's: {', '.join(sorted({*(source - target), *(target - source)}))}"
    if drawn and translation.count("\n") > text.count("\n"):
        return "the translation has more lines than the drawing"
    return ""


def _broken(translated: store.Project, sources: Mapping[str, set[str]]) -> dict[str, str]:
    """Return the source texts whose translations break a rule of their field or of the project, each with the rule.

    Raises
    ------
    ValueError
        If the translated project breaks a rule that no translation explains.

    """
    found: dict[str, str] = {}
    extension = translated.architecture
    entries = (entry for item in dataclasses.fields(translated.taxonomy) for entry in getattr(translated.taxonomy, item.name))
    documents = () if extension is None else (extension.document,)
    for record in (translated.settings, *entries, *translated.works.values(), *translated.resources.values(), *documents):
        try:
            type(record).model_validate(record.model_dump(by_alias=True))
        except ValidationError as error:
            for item in error.errors(include_url=False):
                value = item["input"]
                if not isinstance(value, str) or value not in sources:
                    raise
                found |= dict.fromkeys(sorted(sources[value]), item["msg"])
    try:
        store.validate_records(translated.settings, translated.taxonomy, translated.works, translated.resources)
    except ValueError as error:
        for line in str(error).splitlines()[1:]:
            blamed = [text for value, texts in sources.items() if repr(value) in line for text in sorted(texts)]  # a rule names its value so
            if not blamed:
                raise
            found |= dict.fromkeys(blamed, line.removeprefix("- "))
    return found


def _spotted(pairs: Mapping[str, str]) -> list[tuple[str, str, str, re.Pattern[str]]]:
    """Return each term with its translation, the letters it is found by, without case and ending, and their pattern."""
    found = []
    for term, translation in pairs.items():
        folded = term.casefold()
        whole = len(folded.split()[-1]) < _WHOLE
        stem = folded if whole else folded[:-2]
        found.append((term, translation, stem, re.compile(rf"(?<!\w){re.escape(stem)}{r'(?!\w)' if whole else ''}")))
    return found


def _drift(pairs: Mapping[str, str], texts: Mapping[str, str]) -> list[tuple[str, str, str]]:
    """Return (term, translation, text) for each filed text that holds the term while its translation holds no word of the term's."""
    terms = [
        (term, translation, stem, pattern, [word[: max(_STEM, len(word) - 2)] for word in re.findall(r"\w{3,}", translation.casefold())])
        for term, translation, stem, pattern in _spotted(pairs)
    ]
    hints = []
    for text, translated in texts.items():
        source, target = text.casefold(), translated.casefold()
        hints += [
            (term, translation, text)
            for term, translation, stem, pattern, words in terms
            if stem in source and words and pattern.search(source) and not any(word in target for word in words)
        ]
    return hints


# ---------------------------------------------------------------- files
def _read_table(path: Path) -> _Table:
    """Return the filed pairs, none without the file."""
    try:
        return _Table.model_validate_json(path.read_bytes())
    except FileNotFoundError:
        return _Table()
    except ValueError as error:
        msg = f"{path} is no table of translations: {' '.join(str(error).split())}"
        raise ValueError(msg) from error


def _read_open(path: Path) -> dict[str, _Entry]:
    """Return the entries of an open file by mark."""
    lines, heading, last = agent_files.read_lines(path), "", ""
    entries: dict[str, _Entry] = {}
    for line in lines[lines.index(_TEXTS) + 1 :] if _TEXTS in lines else ():
        mark, tab, text = line.partition("\t")
        if line.startswith("# "):
            heading = line[2:]
        elif line.startswith("! ") and last:
            problem, _, was = line[2:].partition(_WAS)
            entries[last] = dataclasses.replace(entries[last], problem=problem, was=was.replace(_BREAK, "\n"))
        elif tab:
            last = mark
            entries[last] = _Entry(text.replace(_BREAK, "\n"), heading)
    return entries


def _answered(found: _Folder, held: Mapping[str, _Place]) -> tuple[list[tuple[_Entry, str]], dict[Path, list[str]]]:
    """Return each answer with the entry its mark names, and by answer file the lines that belong to no text of the project."""
    answers: list[tuple[_Entry, str]] = []
    unused: dict[Path, list[str]] = {}
    entries_of = {agent_files.answer_path(path): entries for path, entries in found.files.items()}
    for path, lines in found.answers.items():
        for line in lines:
            mark, _, answer = line.partition("\t")
            entry = entries_of.get(path, {}).get(mark.strip())
            if entry is None or (entry.heading != _WORDS and entry.text not in held):
                unused.setdefault(path, []).append(line)
            elif answer.strip() or entry.heading != _WORDS:  # a recurring word may stay without a translation
                answers.append((entry, "\n".join(part.strip() for part in answer.strip().split(_BREAK))))
    return answers, unused


def _word_count(entries: Iterable[_Entry]) -> int:
    return sum(len(entry.text.split()) for entry in entries)


def _batches(entries: Iterable[_Entry]) -> Iterator[list[_Entry]]:
    """Yield the entries in lists of about `_FILE_WORDS` words, those of one heading together and never cut."""
    grouped: dict[str, list[_Entry]] = {}
    for entry in entries:
        grouped.setdefault(entry.heading, []).append(entry)
    batch: list[_Entry] = []
    for group in grouped.values():
        if batch and _word_count(batch) + _word_count(group) > _FILE_WORDS:
            yield batch
            batch = []
        batch += group
    if batch:
        yield batch


def _rendered(path: Path, source: schema.Language, pairs: Mapping[str, str], entries: Sequence[_Entry]) -> str:
    """Return the content of an open file (module notes)."""
    purpose, target = _TABLE_PURPOSE if path.name == TABLE else _TEXTS_PURPOSE, _OTHER[source]
    words = {"source": LANGUAGES[source], "target": LANGUAGES[target], "spelling": _SPELLING[target]}
    lines = [_HEAD.format(answer=agent_files.answer_path(path).name, purpose=purpose, **words)]
    body = "\n".join(entry.text for entry in entries).casefold()
    if known := [f"{term} = {translation}" for term, translation, stem, pattern in _spotted(pairs) if stem in body and pattern.search(body)]:
        lines += ["## Table", *(line.replace("\n", _BREAK) for line in known), ""]
    lines.append(_TEXTS)
    heading = ""
    for mark, entry in zip(agent_files.marks(entry.text for entry in entries), entries, strict=True):
        if entry.heading != heading:
            heading = entry.heading
            lines.append(f"# {' '.join(heading.split())}")
        lines.append(f"{mark}\t{entry.text}".replace("\n", _BREAK))
        if entry.problem:
            lines.append(f"! {entry.problem}{_WAS}{entry.was}".replace("\n", _BREAK))
    return "\n".join([*lines, ""])


def _write_open(
    folder: Path, found: _Folder, due: Mapping[str, _Entry], stay: Collection[str], render: Callable[[Path, Sequence[_Entry]], str]
) -> dict[Path, list[_Entry]]:
    """Write the due entries no open file lists and return every open file that is in force with its entries.

    An unanswered file whose texts may all `stay` listed remains; the table file is written as a whole when it lacks a name.
    """
    home, table = folder / _OPEN, folder / _OPEN / TABLE
    left = {
        path: list(entries.values())
        for path, entries in found.files.items()
        if entries and agent_files.answer_path(path) not in found.answers and all(entry.text in stay for entry in entries.values())
    }
    listed = {entry.text for entries in left.values() for entry in entries}
    names = [entry for entry in due.values() if entry.heading in (_NAMES, _WORDS)]
    rest = [entry for entry in due.values() if entry.heading not in (_NAMES, _WORDS) and entry.text not in listed]
    used = [int(match[1]) for path in (*found.files, *found.answers) if (match := re.match(r"texts_([0-9]+)\.", path.name))]
    new = {home / f"texts_{number:02d}.txt": batch for number, batch in enumerate(_batches(rest), max(used, default=0) + 1)}
    if any(entry.text not in listed for entry in names):
        new = {table: names} | new
    for path, entries in new.items():
        common.files.replace_text(path, render(path, entries), temporary=folder / common.paths.SLOT)
    return left | new


# ---------------------------------------------------------------- the two steps
def _recurring(shown: Mapping[str, _Place]) -> list[str]:
    """Return the long words that stand in many of the sentences and in no name, the most frequent first."""
    named = {word.casefold() for text, place in shown.items() if place.name for word in _LONG_WORD.findall(text)}
    written: dict[str, str] = {}
    counts: Counter[str] = Counter()
    for text, place in shown.items():
        if not place.name:
            words = {word.casefold(): word for word in _LONG_WORD.findall(text)}
            counts.update(words.keys() - named)
            for folded, word in words.items():
                written.setdefault(folded, word)
    ranked = sorted((-count, word) for word, count in counts.items() if count >= _WORD_TEXTS)
    return [written[word] for _, word in ranked[:_RECURRING]]


def _filed(
    project: store.Project, strings: _Stored, held: Mapping[str, _Place], stored: _Table, answers: Iterable[tuple[_Entry, str]]
) -> tuple[_Table, dict[str, _Entry]]:
    """Return the table with every pair of the stored one and of the answers that passes the checks, and the refused ones by text."""
    terms: dict[str, str] = {}
    texts: dict[str, str] = {}
    new: dict[str, str] = {}
    refused: dict[str, _Entry] = {}

    def heading(text: str) -> str:
        return _NAMES if held[text].name else held[text].heading

    def check(text: str, translation: str, target: dict[str, str]) -> None:
        word = target is terms
        if problem := _problem(text, translation, drawn=not word and held[text].drawn):
            refused[text] = _Entry(text, _WORDS if word else heading(text), problem, translation)
        else:
            target[text] = translation
            refused.pop(text, None)

    for text, translation in stored.terms.items():
        check(text, translation, terms)
    for text, translation in itertools.starmap(strings.moved, stored.texts.items()):
        if text in held:
            check(text, translation, texts)
    for entry, translation in answers:
        check(entry.text, translation, terms if entry.heading == _WORDS else new)
    while broken := _broken(*_translated(project, strings, texts | new)):
        for text in [text for text in broken if text in new] or list(broken):  # a filed pair goes only when no answer explains the rule
            refused[text] = _Entry(text, heading(text), broken[text], (new if text in new else texts).pop(text))
    return _Table(terms=dict(sorted(terms.items())), texts=dict(sorted((texts | new).items()))), refused


def translate(project: Path) -> Translation:
    """File the answers to the open files and list what is still open, under the project lock (module Responsibilities).

    Parameters
    ----------
    project : Path
        Project folder on a supported file system.

    Returns
    -------
    Translation
        The open files, the unused lines, the refusals, the hints and the counts; `build` writes the second set once
        `open` is 0.

    Raises
    ------
    ValueError
        If the project does not load, or the table or a file of `open/` is unreadable; nothing is changed then.
    common.locks.LockError
        If another writer holds the project lock or the project lies on no supported file system.

    """
    folder = Path(os.path.realpath(project))
    common.locks.require_supported(folder)
    with common.locks.hold_project(folder, _HELD):
        loaded = store.load_project(folder)
        strings = _Stored(loaded)
        held, shown = _texts(loaded, strings), _texts(checks.shown_project(loaded), strings)
        source, language = loaded.settings.language, _OTHER[loaded.settings.language]
        table_path, slot = folder / common.paths.TRANSLATIONS / f"{language}.json", folder / common.paths.SLOT
        stored, home = _read_table(table_path), folder / _OPEN
        files = sorted(home.glob("*.txt"))
        found = _Folder(
            {path: _read_open(path) for path in files if not path.name.endswith(agent_files.ANSWER)},
            {path: [line for line in agent_files.read_lines(path) if line.strip()] for path in files if path.name.endswith(agent_files.ANSWER)},
        )
        answers, unused = _answered(found, held)
        table, refused = _filed(loaded, strings, held, stored, answers)
        common.files.ensure_folders(home)
        if table != stored:
            common.files.replace_text(table_path, json.dumps(table.model_dump(), ensure_ascii=False, indent=1) + "\n", temporary=slot)
        missing = {text: _Entry(text, _NAMES if shown[text].name else shown[text].heading) for text in shown if text not in table.texts}
        missing |= {entry.text: entry for entries in found.files.values() for entry in entries.values() if entry.problem and entry.text in missing}
        names = any(entry.heading == _NAMES for entry in missing.values())  # no sentence is listed before every name is filed
        due = {text: entry for text, entry in missing.items() if not names or entry.heading == _NAMES or entry.problem} | refused
        if not table_path.is_file():  # the recurring words are asked with the first table only
            due |= {word: _Entry(word, _WORDS) for word in _recurring(shown)}
        pairs = table.terms | {text: table.texts[text] for text, place in held.items() if place.name and text in table.texts}
        stay = {*missing, *due} - refused.keys()
        in_force = _write_open(folder, found, due, stay, lambda path, entries: _rendered(path, source, pairs, entries))
        for path, lines in found.answers.items():  # only now: until here every answer stands in a file
            if path not in unused:
                path.unlink()
            elif len(unused[path]) < len(lines):
                common.files.replace_text(path, "\n".join([*unused[path], ""]), temporary=slot)
        for path in found.files.keys() - in_force.keys():
            path.unlink()
    return Translation(
        language,
        {path: (len(entries), _word_count(entries)) for path, entries in sorted(in_force.items())},
        unused,
        {text: entry.problem for text, entry in refused.items()},
        _drift(pairs, {text: new for text, new in table.texts.items() if stored.texts.get(text) != new} | table.texts),
        len(shown) - len(missing),
        len(missing),
        sum(table.texts.get(text) == text for text in shown),
    )


def second_set(folder: Path, project: store.Project) -> SecondSet | None:
    """Return the shown project in its second language, None when nothing was translated yet (no table).

    Parameters
    ----------
    folder : Path
        The project folder; the caller holds its lock.
    project : store.Project
        The loaded project.

    Raises
    ------
    ValueError
        If the table of filed pairs is unreadable.

    """
    language = _OTHER[project.settings.language]
    path = folder / common.paths.TRANSLATIONS / f"{language}.json"
    if not path.is_file():
        return None
    texts, strings, shown = _read_table(path).texts, _Stored(project), checks.shown_project(project)
    translated, sources = _translated(shown, strings, texts)
    left = sum(text not in texts for text in _texts(shown, strings)) or len(_broken(translated, sources))
    return SecondSet(language, None if left else translated, left)
