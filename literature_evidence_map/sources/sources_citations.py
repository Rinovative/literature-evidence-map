"""Proposal of the citation links between a project's works, each proven by the citing work's reference list and quoted by the sentence that cites.

Responsibilities:
  - Find the shown works another shown work cites (`match`): their titles and first authors searched in the citing PDF's
    text from its first reference heading on, each hit with a verbatim quote that `evidence.quotes.verify_quote` confirms
  - Find for each proven pair the first sentence before that heading that cites the entry, confirmed by the same check: it
    becomes the relation's quote and the entry its further passage; without a certain one the entry stays the quote
  - Read the references OpenAlex gives for the shown works with an id and set them beside the pairs the PDFs prove
  - Match the stored `cites` relations without a confirmed quote the same way, and give those the PDF does not prove a reason
  - Write `records/reports/cite-links.yaml`, an update file for `store` with one `cites` relation to add per proven pair and
    the quotes of each proven stored one, and the report `records/reports/cite-links.md` (`propose`) under the project lock

Design principles:
  - Nothing is stored: the operating agent reads the list and files it with `store`, which checks each quote again
  - A pair with a stored relation in the same direction is never proposed as a new one; its relations of another role
    than `cites` and those with a confirmed quote (`verified`, `verified_normalized`) stay as they are
  - A proven stored citation gets its quotes under its id (`update_relations`), its detail and further passages stay
  - An entry is cited in the body by its label in square brackets (alone, in a list or a range), or by its first author's
    surname with its year and suffix and only the work's other names between; a round bracket is none
  - A label printed as a superscript cites only where the PDF prints its digits raised (`evidence.layout.read_raised`),
    since a page text glues it to the word before as it does an index or a name's number (`SiO2`, `GSK3`), and only in a
    work whose superscripts cite most of its list (`_cites_most`); there a square bracket is no citation. The PDF is
    read for it only where the numbers glued to words could do so. Measured against the marked citations of 335 open
    papers the rule was not shaped on: 6 of 6509 sentences wrong, none of 61 papers with another style taken for one
  - A wrong citing sentence is worse than none: a group that may be an index, an interval or a power, two entries of one
    surname and year without a suffix, a sentence over a page end, a list of authors with the numbers of their addresses,
    and a sentence a table, a caption, an equation or a footnote cuts give none, and the next place is tried
  - Titles are compared by their letters a to z, so line numbers, hyphenation and control characters inside a printed title
    do not matter; a title starts and ends at word edges, and its numbers stand in the printed one
  - Only one work is cited at a place: a title inside a longer matching one gives way to it, a title the text continues
    with a part marker is another part (open when no longer title matches), and of works with equal titles only the one
    whose year the entry holds counts
  - The first author's surname stands as a whole word before the title with no entry border between (`_BORDER`), at most
    `_AUTHOR_REACH` letters plus those of all the work's author names away: an entry prints the author list between the
    two, so the reach depends on the work and grows with a long list
  - The pair is open when a title of fewer than `_LONG_TITLE` letters has not its year in the entry, or a longer one only
    years more than one off, perhaps another version of the work
  - A pair only OpenAlex names is listed, never proposed: its reference lists hold works the PDF does not cite

This module does NOT:
  - Store a relation, judge what a citation means, read a reference list by OCR or search works outside the project
"""

import functools
import itertools
import re
import unicodedata
from bisect import bisect_right
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import yaml

from literature_evidence_map import common, evidence
from literature_evidence_map.extraction import extraction_inputs as inputs
from literature_evidence_map.project import project_pdfs as pdfs
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

from . import sources_http as http
from . import sources_identify as identify
from . import sources_openalex as openalex
from . import sources_search as search
from . import sources_typography as typography

UPDATE_FILE = common.paths.REPORTS / "cite-links.yaml"
REPORT_FILE = common.paths.REPORTS / "cite-links.md"
_LONG_TITLE = 30  # letters from which a title needs no year beside it
_AUTHOR_REACH = 160  # the letters before a title beside its author names' within which the surname starts; the characters `_same_part` reads
_ENTRY_REACH = 300  # the characters after a title in which a short title's year may stand, up to the entry's border
_MAX_QUOTE = 200  # characters of a quote
_CONFIRMED = ("verified", "verified_normalized")  # the statuses of a quote found in the page texts
_BATCH = 50  # ids per OpenAlex request, as the snowball reads its parents
_HELD = "another writer of the project runs"
_DETAIL = {"de": "Zitiert {}.", "en": "Cites {}."}
# the border of two reference entries: a label opening a line (`[12]`, `12.`), or a line ending with a number and a full stop
_BORDER = re.compile(r"\n[^\S\n]*(?:\[\d{1,3}\]|\d{1,3}\.(?=\s))|\d\.[^\S\n]*\n")
# what may stand between two letters of one word: nothing, combining marks, an apostrophe, or a hyphen with its line break
_MARKS = r"[\N{COMBINING GRAVE ACCENT}-\N{COMBINING LATIN SMALL LETTER X}]*"
_HYPHENS = r"[-\N{HYPHEN}\N{NON-BREAKING HYPHEN}" + chr(0xFFFE) + "]"  # PDFium's mark U+FFFE too
_INSIDE_WORD = re.compile(_MARKS + r"(?:['\N{RIGHT SINGLE QUOTATION MARK}]|" + _HYPHENS + r"(?:\s*\n(?:\d+\s)?)?)?")
_NEXT_NUMBER = re.compile(r"\W*(\d+)")
_NUMBER_BEFORE = re.compile(r"(\d+)\W*\Z")
_BARE_PART = re.compile(r"[^\S\n][2-9](?!\d)|[.:][^\S\n]+[1-9][.:]\s")  # a part number after a title on its line: `Title 2`, `Title: 2. Tests`
_YEAR = re.compile(r"(?<!\d)(?:1[89]|20)\d\d(?!\d)")
_MAX_SENTENCE = 400  # characters of a citing sentence
_SENTENCE_WORDS = 4  # words of two letters or more a citing sentence holds beside the citation
_SHORT_LINE = 0.6  # the part of its neighbours' length below which a line is no line of running text
# the label an entry opens with (`[12]`, `(12)`, `12.`, `12`), then the same up to the entry's author with no digit between
_LABELS = re.compile(r"^[^\S\n]*[\[(]?(\d{1,3})(?:[\].)]|(?=\s))", re.MULTILINE)
_LABEL = re.compile(_LABELS.pattern + r"\D*\Z", re.MULTILINE)
_FIRST_LABEL = re.compile(r"^[^\S\n]*[\[(]?1[\].)\s]", re.MULTILINE)
# a bracket group of labels, its range also between two brackets: `[1, 3-5]`, `[9]-[14]`, but no difference `[9] - [14]`
_GROUP = re.compile(r"\[\s*(\d{1,3}(?:\s*(?:[,;\N{EN DASH}-]|\](?:\s*\N{EN DASH}|-)\s*\[)\s*\d{1,3})*)\s*\]")
# what makes a bracket group an index or an interval: a letter or digit without a space, a mathematical sign, `range` or `x in` before it
_NO_GROUP = re.compile(
    r"(?:[\w+]|(?<![\w+])\+\s*|[=<>≤≥∈×·±*/≈∝|^~\N{MINUS SIGN}-]\s*|\b(?:range|interval)\s+(?:of\s+)?|(?<!\w)\w\s+(?:in|from)\s+)\Z"  # noqa: RUF001
)
_DASHES = r"\N{HYPHEN}\N{NON-BREAKING HYPHEN}\N{FIGURE DASH}\N{EN DASH}\N{EM DASH}\N{MINUS SIGN}-"
_NUMBERS = rf"\d{{1,3}}(?:(?:\s?[,{_DASHES}]\s?| )\d{{1,3}})*"  # a list of labels as superscripts print it: `1,3-5`, `3 4`
_SIGNS = "+*/=<>≤≥≈∼~±×·¼⁻"  # of a formula, one as the PDF text misprints it  # noqa: RUF001
# a list of numbers glued to a word, a mark or a closing bracket as superscripts are: `flow12`, `flow.1,3-5`, `flow.3 4`; none
# behind a sign, an opening bracket or a digit, nor before a letter, a digit or a sign, as `width2 / 3`
_GLUED = re.compile(rf"(?<=[^\s\d{_SIGNS}(\[{{{_DASHES}]){_NUMBERS}(?!\w|,\d|[{_DASHES}]|[^\S\n]?[{_SIGNS}])")
# what a digit, or a decimal with a comma, behind it raises to a power or marks as an orbital: a unit, one letter, a quantity as
# `Re`, a function, `sp`, and 10 where the PDF text has the full stop before its power
_POWER = re.compile(
    r"(?:(?<![^\W\d_])(?:[kcmdn\N{MICRO SIGN}\N{GREEK SMALL LETTER MU}]?m|bohr|[km\N{MICRO SIGN}\N{GREEK SMALL LETTER MU}]?[sg]|min|[mk][LV]"
    r"|[kMG]J|[kM]W|[mk]?eV|mol|in|ft|a0|d?sp|[^\W\d_]|[A-Z][a-z]|(?:sin|cos|tan)h?|log|ln)|(?<![\d.])10\.)\Z"
)
_LIST_ENTRIES = 8  # entries a reference list needs for its citations to show a style
_LABELS_SHARE = 0.9  # the part of the numbers up to a list's last label its text shows: a page's text may lose one
_CITED_SHARE = 0.7  # the part of a list's entries the superscripts of a work printed with them cite
_NAMES_SHARE = 0.6  # the part of capitalised words up to a byline's end above which a sentence lists authors
# two full names in a row, each with its address numbers: `Anna Smith1,2 and JohnBrown3`
_NAME = r"[^\W\d_a-z](?:[^\W\d_]|['’.-]){0,30}"  # noqa: RUF001
_FULL_NAME = rf"(?:{_NAME}(?:\s+(?:{_NAME}|[a-z]{{1,3}})){{0,3}}\s+{_NAME}|[^\W\d_a-z][^\W\d_A-Z]{{1,30}}{_NAME})"
_ADDRESSED = rf"\b{_FULL_NAME}\s?\d{{1,2}}(?:\s?,\s?\d{{1,2}})*(?!\w)"
_BYLINE = re.compile(rf"{_ADDRESSED}[\s,;&*†‡§¶#]*(?:(?:and|und)\s+)?{_ADDRESSED}")
_DATE = re.compile(r"(?<!\d)((?:1[89]|20)\d\d)((?:[a-z](?:\s*,\s*[a-z](?![^\W_]))*)?)(?![^\W_])")  # a year with its suffixes: `2019a`, `2019a, b`
# what stands before the surname that opens an entry: a line that continues no author list, a label, other names or initials
_OPENING = re.compile(r"(?:\A|(?<!\band)(?<!\bund)[^\s,&][^\S\n]*\n)[^\S\n]*(?:\[?\d{1,3}[\].]?\s+)?(?:(?!and\b|und\b)[^\W\d_]+[.\s-]+){0,3}\Z")
_SECOND = re.compile(r"[^\W\d_a-z][\w'’-]+,?\s+(?:and|und|&)\s+(?:[^\W\d_a-z][^\W\d_]*[.\s-]+){0,2}\Z")  # noqa: RUF001 - before a second author's surname
_LISTED = re.compile(r"([^\W\d_a-z][\w'’-]+),\s+(?:[^\W\d_]\.[-,\s]*)*\Z")  # noqa: RUF001 - a name and a comma before a surname
_BETWEEN = re.compile(r"(?:[^\W\d_]|[\s.,&()\[\]'’-])*")  # noqa: RUF001 - between a surname and its year
# a sentence's end, a citation in brackets after it too
_STOP = re.compile(r"[.!?](?:[\"'”’)\]]|\[[\d,;\s\N{EN DASH}-]+\]|(?<=\])\s*[\N{EN DASH}-]\s*(?=\[))*(?=\s|\Z)")  # noqa: RUF001
# the abbreviations and single letters whose full stop ends no sentence
_ABBREVIATION = re.compile(
    r"(?:\b(?:al|figs?|eqs?|eqns?|refs?|secs?|sect|tabs?|chap|vol|no|nos|pp|cf|vs|resp|approx|ca|dr|prof|st|abb|gl|vgl|bzw|kap|nr)"
    r"|(?<!\w)[^\W\d_])\.\Z",
    re.IGNORECASE,
)
_LINE_END = re.compile("[\n" + chr(0xFFFE) + "]")  # PDFium's mark of a wrapped word stands for its line end
_HEADING = re.compile(r"\s*(?:\d+(?:\.\d+)*\.?|[IVX]+\.|[A-Z]\.)\s+[A-Z][^.]{2,80}\Z")
# what a page prints between the lines of a sentence: a caption, a footnote or an address (a page's header) opening a line, a copyright line
_FOREIGN = re.compile(
    r"(?:\A|\n)\s*(?:(?i:fig(?:ure|\.)?|table|tab\.|algorithm|abb(?:ildung|\.)?|tabelle)\s*\d+(?:\s*[.:|]|\s+[A-Z])"
    r"|[*\N{ASTERISK OPERATOR}†‡]|https?:|(?i:doi):)|©"
)
# how a sentence opens: a capital letter, but none alone (a drop capital's rest), or a citation
_SENTENCE = re.compile(r"[\"'“‘«„(\[]*(?:(?![B-HJ-Z]\s)[^\W\d_a-zß-öø-ÿ]|(?<=\[)\d)")  # noqa: RUF001
_letter = functools.cache(identify.letters)  # per character of a text


type _Group = tuple[tuple[int, int], list[list[int]]]


@dataclass(frozen=True, slots=True)
class Link:
    """A pair of a citing and a cited work; a proven one has the page and quote of the reference entry, an open one the reason it is not proven.

    `sentence` holds the page and text of the sentence that cites the entry, None where none is certain; `relations` the
    ids of the citing work's stored `cites` relations to the cited one, none for a new pair.
    """

    citing: str
    cited: str
    page: int = 0
    quote: str = ""
    reason: str = ""
    relations: tuple[str, ...] = ()
    sentence: tuple[int, str] | None = None


@dataclass(frozen=True, slots=True)
class Links:
    """The outcome of a run: the proven and open pairs without a relation, those only OpenAlex names, the stored citations and what was not read.

    A pair only OpenAlex names has a citing work with or without page texts; a stored citation is a pair whose relations
    are `cites` without a confirmed quote.
    """

    proven: tuple[Link, ...]
    open: tuple[Link, ...]
    openalex_only: tuple[Link, ...] = ()
    openalex_without_text: tuple[Link, ...] = ()
    confirmed: int = 0  # the proven pairs OpenAlex names too
    stored_proven: tuple[Link, ...] = ()
    stored_open: tuple[Link, ...] = ()
    headless: tuple[str, ...] = ()  # works with page texts but no reference heading
    notes: tuple[str, ...] = ()  # PDFs without usable text and works OpenAlex did not answer

    def counts(self) -> dict[str, int]:
        """Return the count of each list under the name the command and the report print."""
        return {
            "proposed": len(self.proven),
            "proposed with the citing sentence": sum(link.sentence is not None for link in self.proven),
            "proposed and named by OpenAlex": self.confirmed,
            "open": len(self.open),
            "stored citations proven": len(self.stored_proven),
            "stored citations not proven": len(self.stored_open),
            "only OpenAlex, citing work with page texts": len(self.openalex_only),
            "only OpenAlex, citing work without page texts": len(self.openalex_without_text),
            "works without a reference heading": len(self.headless),
        }


@dataclass(frozen=True, slots=True)
class _Title:
    """What the match compares of a work: the letters of title and first author's names, its year, its title's numbers and its author reach."""

    key: str
    letters: str
    surname: str
    given: frozenset[str]  # the first author's other names and their initials
    year: int | None
    numbers: frozenset[str]
    reach: int  # the letters before the title within which the surname starts
    names: frozenset[str]  # the names of all its authors and their initials


@dataclass(frozen=True, slots=True)
class _Text:
    """A PDF's text before or from its first reference heading on, with its letters, the raw position of each and the raw start of each page.

    `groups` holds what cites by number in the text before: the raw span of each group of labels and its ranges; `closed` that
    text with a quotation mark for each character of a superscript, so that one behind a full stop ends its sentence as a quotation does.
    """

    raw: str
    letters: str
    index: Sequence[int]
    pages: Sequence[int]
    groups: Sequence[_Group] = ()
    closed: str = ""


def _numbers(text: str) -> frozenset[str]:
    return frozenset(re.findall(r"\d+", unicodedata.normalize("NFKC", text)))


def _title(work: schema.Work) -> _Title:
    meta = work.metadata
    reach = _AUTHOR_REACH + sum(len(identify.letters(name)) for name in meta.authors)
    title, surname = identify.title_key(meta.title, meta.authors)
    given = frozenset(part for name in _words(" ".join(meta.authors[:1])) if name != surname for part in (name, name[0]))
    names = frozenset(part for name in _words(" ".join(meta.authors)) for part in (name, name[0]))
    return _Title(work.key, title, surname, given, meta.year, _numbers(typography.clean_title(meta.title)), reach, names)


def _text(parts: Sequence[str]) -> _Text:
    """Return the text of a document's pages, of each the part given."""
    raw = "\n".join(parts)
    found = [(letter, at) for at, char in enumerate(raw) for letter in _letter(char)]
    starts = list(itertools.accumulate((len(part) + 1 for part in parts), initial=0))
    return _Text(raw, "".join(letter for letter, _ in found), [at for _, at in found], starts[:-1])


def _body_and_references(pages: Sequence[str]) -> tuple[_Text, _Text] | None:
    """Return the text of a document before and from its first reference heading on, None without one (the rule of `sources_identify`)."""
    texts = [page.replace("\r\n", "\n") for page in pages]
    heads = identify.before_references(texts)
    tails = [text[len(head) :] for text, head in zip(texts, heads, strict=True)]
    return (_text(heads), _text(tails)) if any(tails) else None


def _edge(text: _Text, at: int) -> bool:
    """Return whether a word starts at the letter `at`, so another one ends before it."""
    return at in (0, len(text.letters)) or not _INSIDE_WORD.fullmatch(text.raw, text.index[at - 1] + 1, text.index[at])


def _spans(text: _Text, letters: str) -> Iterator[tuple[int, int]]:
    """Yield the span of letters of each whole run of words that spells these letters."""
    start = text.letters.find(letters)
    while start >= 0:
        end = start + len(letters)
        if _edge(text, start) and _edge(text, end):
            yield start, end
        start = text.letters.find(letters, start + 1)


def _hits(text: _Text, titles: Iterable[_Title]) -> dict[tuple[int, int], list[_Title]]:
    """Return the titles by the letters they span, each a whole run of words and none inside a longer one."""
    found: dict[tuple[int, int], list[_Title]] = {}
    for title in titles:
        for span in _spans(text, title.letters):
            found.setdefault(span, []).append(title)
    return {
        (start, end): works
        for (start, end), works in found.items()
        if not any(left <= start and end <= right and right - left > end - start for left, right in found)
    }


def _words(raw: str) -> list[str]:
    """Return the letters of a raw text word by word, as `sources_identify.title_words` reads them."""
    plain = unicodedata.normalize("NFKD", typography.fold_accents(raw))
    return [word for run in identify.WORD.findall(plain) if (word := identify.letters(run))]


def _same_part(text: _Text, start: int, end: int, title: _Title) -> bool:
    """Return whether the printed title holds the title's numbers and is not continued by a part marker (raw positions)."""
    after = text.raw[end : end + _AUTHOR_REACH]
    following, before = _NEXT_NUMBER.match(after), _NUMBER_BEFORE.search(text.raw, max(0, start - 10), start)
    printed = _numbers(text.raw[start:end]) | {match[1] for match in (following, before) if match}
    if not title.numbers <= printed or {*_words(after)[:1]} & {*identify.PART_WORDS, "i"}:
        return False
    return not _BARE_PART.match(after) or (following is not None and following[1] in title.numbers)


def _author(text: _Text, start: int, work: _Title) -> int | None:
    """Return the raw position where the work's first author stands before the title's letter `start`, None beyond reach or a border.

    It is the last whole word equal to the surname, or the first of the author's other names printed right before it.
    """
    title, low = text.index[start], text.index[max(0, start - work.reach)]
    last = text.index[start - 1] + 1 if start else 0  # a line ending with the year right before the title is no border
    while low and not text.raw[low - 1].isspace():
        low -= 1
    words, found = _words(text.raw[low:title]), None
    while words and (found is None or words[-1] in work.given):
        word = words.pop()
        start -= len(word)
        if found is not None or word == work.surname:
            if _BORDER.search(text.raw, text.index[start], last):
                break
            found = text.index[start]
    return found


def _years(text: _Text, author: int, end: int) -> set[int]:
    """Return the years the entry prints from its author to its border after the title (raw positions)."""
    border = _BORDER.search(text.raw, end, end + _ENTRY_REACH)
    return {int(year) for year in _YEAR.findall(text.raw[author : border.end() if border else end + _ENTRY_REACH])}


def _quote(text: _Text, author: int, start: int, end: int, pages: Sequence[str]) -> tuple[int, str] | None:
    """Return the page and the quote of the entry around a printed title that the quote check confirms there, None without one.

    The quote runs from the author to the title's end in whole words, on to the length the check needs within the entry; over `_MAX_QUOTE`
    characters it loses words before the title first, then the title's last ones. It keeps the printable part around the
    title alone and is tried with its line-break hyphenation undone, then as printed.
    """
    raw = text.raw
    spans = []
    for at in (author, start):
        while at and not raw[at - 1].isspace():
            at -= 1  # noqa: PLW2901 - moved to its word's start
        spans.append(at)
    border = _BORDER.search(raw, end - 1)  # from the title's last character, a digit of which may belong to the border
    stop, limit = end, raw.index("\n", border.start()) if border else len(raw)
    while stop < limit and (not raw[stop].isspace() or sum(map(str.isalnum, raw[spans[0] : stop])) < evidence.quotes.MIN_QUOTE_CHARS):
        stop += 1
    for read in (evidence.quotes.join_wraps, str):
        before, title = (read(raw[left:right]).split() for left, right in ((spans[0], spans[1]), (spans[1], stop)))
        runs = [list(run) for printable, run in itertools.groupby(title, str.isprintable) if printable]  # no output takes a control character
        whole, title = title, max(runs, key=lambda run: len(" ".join(run)), default=[])
        if len(" ".join(title)) < min(len(" ".join(whole)), evidence.quotes.MIN_QUOTE_CHARS):  # too little of the title to prove it
            continue
        kept = itertools.takewhile(str.isprintable, reversed(before)) if whole[: len(title)] == title else ()
        before = [*kept][::-1]
        while len(" ".join(before + title)) > _MAX_QUOTE:
            (before or title).pop(0 if before else -1)
        quote = " ".join(before + title)
        first = bisect_right(text.pages, spans[0])  # the page the author stands on
        for page in range(first, min(first + 2, len(pages) + 1)):  # the quote may start on the next one after its cut
            if evidence.quotes.verify_quote(quote, pages[page - 1 : page + 1], 1).status in _CONFIRMED:
                return page, quote
    return None


def _ranges(group: str) -> list[list[int]]:
    """Return the ranges of a printed group of labels, a label alone as a range of one."""
    return [[int(end) for end in re.findall(r"\d+", part)] for part in re.split(r"[,;\s]+", re.sub(rf"\s*[{_DASHES}]\s*", "-", group))]


def _bracketed(body: str) -> list[_Group]:
    """Return the bracket groups of a text that are no index and no interval; a 0 cites nothing."""
    groups = ((group.span(), _ranges(group[1])) for group in _GROUP.finditer(body))
    return [(span, ranges) for span, ranges in groups if all(map(all, ranges)) and not _NO_GROUP.search(body, max(0, span[0] - 20), span[0])]


def _superscripts(body: str, raised: Collection[int] | None = None) -> list[_Group]:
    """Return the groups of numbers a text glues to a word as it does superscripts; with `raised` only those printed so (raw positions)."""
    groups = []
    for match in _GLUED.finditer(body):
        first, last = match.span()
        if raised is not None and not all(at in raised for at in range(first, last) if body[at].isdigit()):
            continue
        if raised is not None and (first - 1 in raised or (body[first - 1] in ".," and first - 2 in raised)):  # in `p21Cip1`, or 10 to the 3.7
            continue
        if raised is not None and body[last : last + 1] in {*".:·"} and last + 1 in raised:  # the 3 of 10 to the 3.7
            continue
        if body[first - 1] == ":" and body[first - 2].isdigit():  # a decimal point the PDF text prints as a colon
            continue
        power = body[first:last].partition(" ")[0]
        if re.fullmatch(r"\d(?:,\d+)?", power) and _POWER.search(body, max(0, first - 10), first):
            first += len(power) + 1  # what follows after a space cites: `1 cm2 60,61`
        if first < last and all(map(all, ranges := _ranges(body[first:last]))):
            groups.append(((first, last), ranges))
    return groups


def _cites_most(groups: Iterable[_Group], references: str) -> bool:
    """Return whether the groups cite most entries of a numbered reference list."""
    labels = sorted({int(label[1]) for label in _LABELS.finditer(references)} - {0})
    entries = max((count for count, label in enumerate(labels, 1) if count >= _LABELS_SHARE * label), default=0)
    cited = {number for _, ranges in groups for ends in ranges for number in range(ends[0], min(ends[-1], 999) + 1)}
    return entries >= _LIST_ENTRIES and len(cited.intersection(labels[:entries])) >= _CITED_SHARE * entries


def _with_groups(body: _Text, references: _Text, pages: Sequence[str], raised: Callable[[], Sequence[Collection[int]]]) -> _Text:
    """Return the body with what cites by number in it: its superscripts where they cite most entries, else its bracket groups."""
    if _cites_most(_superscripts(body.raw), references.raw):  # only then is the PDF read
        printed = {low + len(page[:at].replace("\r\n", "\n")) for low, page, found in zip(body.pages, pages, raised(), strict=False) for at in found}
        if _cites_most(groups := _superscripts(body.raw, printed), references.raw):
            closed = [*body.raw]
            for (first, last), _ in groups:
                closed[first:last] = "'" * (last - first)
            return replace(body, groups=groups, closed="".join(closed))
    return replace(body, groups=_bracketed(body.raw), closed=body.raw)


def _by_number(body: _Text, raw: str, author: int) -> Iterator[tuple[int, int]]:
    """Yield the raw span of each group of the body that holds the label of the author's entry.

    None in a list without a label 1 or with an entry before it (the text layer gives each label after its entry), nor for
    an entry of a later list, as a book has one per chapter: the body's label is the first one's.
    """
    label, first = _LABEL.search(raw, max(0, author - _AUTHOR_REACH), author), _FIRST_LABEL.search(raw)
    if label is None or first is None or _YEAR.search(raw, max(0, first.start() - _AUTHOR_REACH), first.start()):
        return
    number, printed = int(label[1]), re.escape(raw[label.start() : label.end(1) + 1].strip())
    if re.search(rf"^[^\S\n]*{printed}\s+[^\W\d_]", raw[: label.start() + 1], re.MULTILINE):
        return
    yield from (span for span, ranges in body.groups if any(ends[0] <= number <= ends[-1] for ends in ranges))


def _date(text: _Text, work: _Title, entry: tuple[int, int, int]) -> tuple[str, str] | None:
    """Return the year and suffix by which the body can cite the entry (raw positions of its author and its title's start and end), else None.

    None without a year, and without a suffix when another entry opening with the same surname holds the year.
    """
    raw, (author, start, stop) = text.raw, entry
    later = (date for date in _DATE.finditer(raw, stop, stop + _ENTRY_REACH) if work.year and abs(int(date[1]) - work.year) <= 1)
    if (date := _DATE.search(raw, author, start) or next(later, None)) is None:
        return None
    count = 1 if date.start() < start else None  # a list with the year before the title has it there in every entry
    for at in (text.index[first] for first, _ in _spans(text, work.surname) if not date[2]):
        own = author <= at < stop or (at < author and not re.search(r"\d", raw[at:author]))  # the name twice in one entry: `Lu Lu`
        dates = itertools.islice(_DATE.finditer(raw, at, at + _ENTRY_REACH), count)
        if not own and _OPENING.search(raw, max(0, at - 60), at) and date[1] in {other[1] for other in dates}:
            return None
    return date[1], date[2]


def _by_year(body: _Text, references: str, work: _Title, date: tuple[str, str]) -> Iterator[tuple[int, int]]:
    """Yield the raw span of each place of the body that names the work's first author and this year and suffix, only its other names between.

    None where an author of the references (a name with an initial) and a comma stand before it: `Keller, Brandt (2015)` cites
    Keller, `However, Brandt (2015)` does not.
    """
    for first, last in _spans(body, work.surname):
        at, end = body.index[first], body.index[last - 1] + 1
        cited = _DATE.search(body.raw, end, end + _AUTHOR_REACH)
        if cited is None or cited[1] != date[0] or date[1] not in re.split(r"[,\s]+", cited[2]) or _SECOND.search(body.raw, max(0, at - 40), at):
            continue
        listed = _LISTED.search(body.raw, max(0, at - 40), at)
        if listed and re.search(rf"\b[^\W\d_]\.\s*{re.escape(listed[1])}\b|\b{re.escape(listed[1])},?\s+[^\W\d_]\.", references):
            continue
        between = body.raw[end : cited.start()]
        if _BETWEEN.fullmatch(between) and {*_words(between)} <= work.names | {"et", "al", "and", "und"}:
            yield at, cited.end()


def _bounds(page: str, start: int, end: int) -> tuple[int, int] | None:
    """Return where the sentence around a citation starts and ends in a page's text, None where a bound is in doubt.

    It starts after a full stop or a heading (numbered, or a short line after a full stop and before a capital letter) and
    ends with a full stop.
    """
    stops = [stop.end() for stop in _STOP.finditer(page) if not _ABBREVIATION.search(page, max(0, stop.start() - 12), stop.start() + 1)]
    begins, at = [*stops], 0
    for line, following in itertools.pairwise(_LINE_END.split(page)):
        short = len(line) < len(following) * _SHORT_LINE and following[:1].isupper() and page[max(0, at - 3) : at].rstrip()[-1:] in {"", *".!?:"}
        at += len(line) + 1
        if short or _HEADING.match(line):
            begins.append(at)
    begin = max((at for at in begins if at <= start), default=None)
    close = next((at for at in stops if at >= end), None)
    if begin is None or close is None or page[close:].lstrip()[:1].islower():  # an abbreviation the list does not hold
        return None
    return begin + len(page[begin:close]) - len(page[begin:close].lstrip()), close


def _sentence(page: str, closed: str, start: int, end: int) -> str | None:
    """Return the sentence of a page's text around a citation (its span) in at most `_MAX_SENTENCE` characters, None where it is in doubt.

    `closed` is the page's part of `_Text.closed`. A line much shorter than the others inside the sentence is the edge of a table, an
    equation or a page header; a sentence on the line a caption opens belongs to the caption; one with a byline lists authors.
    """
    if (bounds := _bounds(closed, start, end)) is None:
        return None
    begin, close = bounds
    lines = page[page.rfind("\n", 0, begin) + 1 : close]
    lengths = [len(line) for line in _LINE_END.split(lines)[:-1]]
    if (lengths and min(lengths) < max(lengths) * _SHORT_LINE) or _FOREIGN.search(lines) or not _SENTENCE.match(page[begin:close]):
        return None
    while start > begin and not page[start - 1].isspace():
        start -= 1
    while end < close and not page[end].isspace():
        end += 1
    if begin == start and page[begin] in "[(" and not page[end:close].lstrip()[:1].islower():  # it belongs to the sentence before
        return None
    before, cited, after = (evidence.quotes.join_wraps(part).split() for part in (page[begin:start], page[start:end], page[end:close]))
    words = [word for word in before + after if sum(map(str.isalpha, word)) > 1]
    if len(words) < max(_SENTENCE_WORDS, len(before + after) / 2):  # the citation alone, or a table's row
        return None
    if bylines := [*_BYLINE.finditer(sentence := " ".join(before + cited + after))]:
        names = re.findall(r"[^\W\d_]{2,}", sentence[: bylines[-1].end()])
        if sum(name[0].isupper() for name in names) > len(names) * _NAMES_SHARE:
            return None
    while len(quote := " ".join(before + cited + after)) > _MAX_SENTENCE:
        longer = after if len(" ".join(after)) > len(" ".join(before)) else before
        if not longer:  # a text without spaces
            return None
        longer.pop(-1 if longer is after else 0)
    return quote if quote.isprintable() else None


def _citing(pages: Sequence[str], body: _Text, text: _Text, work: _Title, entry: tuple[int, int, int]) -> tuple[int, str] | None:
    """Return the page and the first sentence before the references that cites the entry and that the quote check confirms, None without one."""
    date = _date(text, work, entry)
    for first, last in sorted([*_by_number(body, text.raw, entry[0]), *(_by_year(body, text.raw, work, date) if date else ())]):
        page = bisect_right(body.pages, first)
        low, high = body.pages[page - 1], body.pages[page] - 1 if page < len(body.pages) else len(body.raw)
        quote = _sentence(body.raw[low:high], body.closed[low:high], first - low, last - low) if last <= high else None
        if quote and evidence.quotes.verify_quote(quote, pages[page - 1 : page + 1], 1).status in _CONFIRMED:
            return page, quote
    return None


def _cited(citing: str, pages: Sequence[str], body: _Text, text: _Text, titles: Iterable[_Title]) -> dict[str, Link]:
    """Return the link of each work the reference text cites, by its key: proven by the first hit with a quote, else open."""
    links: dict[str, Link] = {}
    for (start, end), works in sorted(_hits(text, titles).items(), key=lambda item: item[0]):
        first, stop = text.index[start], text.index[end - 1] + 1
        page = bisect_right(text.pages, first)
        authors = {title: at for title in works if (at := _author(text, start, title)) is not None}
        parts = {title: at for title, at in authors.items() if _same_part(text, first, stop, title)}
        dated = {title: at for title, at in parts.items() if title.year in _years(text, at, stop)} if len(parts) > 1 else parts
        for title, at in (dated or parts or authors).items():
            if title.key == citing or ((known := links.get(title.key)) and known.quote):
                continue
            years, number = _years(text, at, stop), _NEXT_NUMBER.match(text.raw, stop)
            quoted = number.end() if number and number[1] in title.numbers - _numbers(text.raw[first:stop]) else stop  # `Title 3` with its number
            if not parts:
                reason = "the entry names another part or number than the work's title"
            elif len(dated) != 1:
                reason = "several works have this title and the entry's year does not decide"
            elif len(title.letters) < _LONG_TITLE and title.year not in years:
                reason = "the title is short and the entry does not print the work's year"
            elif title.year and years and min(abs(year - title.year) for year in years) > 1:  # one: online and print year
                reason = "the entry prints another year than the work's, perhaps another version"
            elif (found := _quote(text, at, first, quoted, pages)) is None:
                reason = "the quote check does not confirm the entry"
            else:
                links[title.key] = Link(citing, title.key, *found, sentence=_citing(pages, body, text, title, (at, first, stop)))
                continue
            links[title.key] = Link(citing, title.key, page, reason=reason)
    return links


def match(
    works: Mapping[str, schema.Work],
    pages: Mapping[str, Sequence[str]],
    keys: Collection[str] = (),
    named: Collection[tuple[str, str]] = (),
    raised: Callable[[str], Sequence[Collection[int]]] = lambda _key: (),
) -> Links:
    """Return the citation links between the works that no relation holds yet, and the stored ones without a confirmed quote.

    Parameters
    ----------
    works : Mapping[str, schema.Work]
        The shown works by key.
    pages : Mapping[str, Sequence[str]]
        The usable page texts of the works that have them, by key.
    keys : Collection[str]
        The works one side of each pair must be among; every work when empty.
    named : Collection[tuple[str, str]]
        The pairs (citing, cited) OpenAlex names.
    raised : Callable[[str], Sequence[Collection[int]]]
        Reads per page text of a work, by its key, the positions its PDF prints raised (`evidence.layout.read_raised`); asked only
        for a work whose text looks as if it cites by superscripts. Without it no superscript cites.

    """
    stored: dict[tuple[str, str], list[schema.Relation]] = {}
    for key, work in works.items():
        for relation in work.relations:
            stored.setdefault((key, relation.target), []).append(relation)
    unproven = {  # a block or an excluded work is no target to search
        pair: ids
        for pair, relations in sorted(stored.items())
        if pair[1] in works
        and (ids := tuple(relation.id for relation in relations if relation.role == "cites" and relation.citing.status not in _CONFIRMED))
    }
    titles = [title for title in map(_title, works.values()) if title.letters and len(title.surname) >= identify.SURNAME_LETTERS]
    found: dict[tuple[str, str], Link] = {}
    headless = []
    for key, texts in sorted(pages.items()):
        if (parts := _body_and_references(texts)) is None:
            headless.append(key)
        else:
            body = _with_groups(*parts, texts, functools.partial(raised, key))
            found |= {(key, cited): link for cited, link in _cited(key, texts, body, parts[1], titles).items()}

    def wanted(pair: tuple[str, str]) -> bool:
        return not keys or not set(keys).isdisjoint(pair)

    def missed(citing: str, cited: str) -> Link:
        """Return the stored citation no entry was found for, with the reason."""
        if citing not in pages:
            reason = "the citing work has no page texts"
        elif citing in headless:
            reason = "the citing work has no reference heading"
        elif cited not in {title.key for title in titles}:
            reason = "the cited work's title or first author is missing or too short to search"
        else:
            reason = "no entry with its title and first author"
        return Link(citing, cited, reason=reason)

    def noted(links: Iterable[Link]) -> tuple[Link, ...]:
        """Return the links without a quote, their reason with a word on OpenAlex where it names the pair."""
        word = "; OpenAlex names the pair"
        return tuple(replace(link, reason=link.reason + word * ((link.citing, link.cited) in named)) for link in links if not link.quote)

    links = [link for pair, link in sorted(found.items()) if pair not in stored and wanted(pair)]
    rest = [Link(*pair) for pair in sorted(named) if pair not in found and pair not in stored and wanted(pair)]
    held = [replace(found.get(pair) or missed(*pair), relations=relations) for pair, relations in unproven.items() if wanted(pair)]
    proven = tuple(link for link in links if link.quote)
    return Links(
        proven=proven,
        open=noted(links),
        stored_proven=tuple(link for link in held if link.quote),
        stored_open=noted(held),
        openalex_only=tuple(link for link in rest if link.citing in pages),
        openalex_without_text=tuple(link for link in rest if link.citing not in pages),
        confirmed=sum((link.citing, link.cited) in named for link in proven),
        headless=tuple(headless),
    )


def _named(client: http.JsonClient, works: Mapping[str, schema.Work], notes: list[str]) -> set[tuple[str, str]]:
    """Return the pairs of works whose OpenAlex record names the other as a reference, noting each work OpenAlex does not answer."""
    by_id = {work.metadata.openalex_id: key for key, work in works.items() if work.metadata.openalex_id}
    pairs: set[tuple[str, str]] = set()
    for batch in itertools.batched(by_id, _BATCH):
        params = {"filter": "openalex:" + "|".join(batch), "per_page": str(_BATCH), "select": search.PARENT_SELECT}
        results = (client.get(openalex.HOST, "/works", params) or {}).get("results")
        if not isinstance(results, list):
            client.forget(openalex.HOST, "/works", params)
            msg = f"{http.request_url(openalex.HOST, '/works', params)}: OpenAlex answered without a results list"
            raise http.SourceError(msg)
        answered = {openalex.short_id(item.get("id")): item.get("referenced_works") for item in results if isinstance(item, dict)}
        notes += [f"{by_id[name]}: not answered by OpenAlex" for name in batch if name not in answered]
        cited = ((by_id[name], openalex.short_id(item)) for name in batch for item in answered.get(name) or [])
        pairs |= {(key, by_id[name]) for key, name in cited if name in by_id and by_id[name] != key}
    return pairs


def _shown(project: store.Project) -> dict[str, schema.Work]:
    """Return the works that are not excluded, by key."""
    excluded = {item.id for item in project.exclusions}
    return {key: work for key, work in project.works.items() if key not in excluded}


def _load_pages(folder: Path, cache: Path, works: Mapping[str, schema.Work], notes: list[str]) -> dict[str, tuple[str, ...]]:
    """Return the usable page texts of the works with a PDF, noting each PDF without them."""
    pages: dict[str, tuple[str, ...]] = {}
    for key, work in works.items():
        if work.metadata.pdf is None:
            continue
        try:
            usable = evidence.text.usable_pages(inputs.pdf_pages(folder, work, cache / "pages")[1])
        except (OSError, ValueError, RuntimeError) as error:  # PDFium's error is a RuntimeError
            notes.append(f"{key}: PDF not read: {' '.join(str(error).split())}")
            continue
        if usable:
            pages[key] = usable
        else:
            notes.append(f"{key}: its PDF has no usable text (recover-texts)")
    return pages


def render_update(links: Links, works: Mapping[str, schema.Work], language: schema.Language) -> str:
    """Return the update file for `store`: per citing work the `cites` relations to add and the stored ones to prove, each with its quotes."""

    def located(link: Link, stored: Iterable[schema.Locator] = ()) -> dict[str, Any]:
        """Return the citing sentence with the reference entry as further passage, before the stored ones `store` would replace, else the entry."""
        quote = {"quote": link.quote, "page": link.page, "place": "References"}
        if link.sentence is None:
            return quote
        kept = [passage.model_dump(include={*quote}) for passage in stored if passage.quote != link.quote]
        return {"quote": link.sentence[1], "page": link.sentence[0], "supporting": [quote, *kept]}

    entries: dict[str, dict[str, Any]] = {}
    for link in sorted((*links.proven, *links.stored_proven), key=lambda link: link.citing):
        entry = entries.setdefault(link.citing, {"key": link.citing})
        if link.relations:
            further = {relation.id: relation.supporting for relation in works[link.citing].relations}
            entry.setdefault("update_relations", []).extend({"id": name, **located(link, further.get(name, ()))} for name in link.relations)
        else:
            detail = _DETAIL[language].format(works[link.cited].metadata.citation_label)
            entry.setdefault("add_relations", []).append({"role": "cites", "target": link.cited, "detail": detail, **located(link)})
    return yaml.safe_dump({"works": [*entries.values()]}, sort_keys=False, allow_unicode=True, width=10**9)


def render_report(links: Links) -> str:
    """Return the Markdown report: the counts, the proposed and open pairs, the stored citations, those only OpenAlex names and what was not read."""

    def pair(link: Link) -> str:
        at, reason = link.sentence[0] if link.sentence else link.page, f": {link.reason}" if link.reason else ""
        page = f", page {at}" if at else ""
        return f"{link.citing} → {link.cited}{page}{f' ({", ".join(link.relations)})' if link.relations else ''}{reason}"

    sections: dict[str, Iterable[str]] = {
        "Proposed": map(pair, links.proven),
        "Open": map(pair, links.open),
        "Stored citations proven": map(pair, links.stored_proven),
        "Stored citations not proven": map(pair, links.stored_open),
        "Only OpenAlex, citing work with page texts": map(pair, links.openalex_only),
        "Only OpenAlex, citing work without page texts": map(pair, links.openalex_without_text),
        "Works without a reference heading": links.headless,
        "Notes": links.notes,
    }
    lines = ["# Citation links", "", *(f"- {name}: {count}" for name, count in links.counts().items())]
    for name, items in sections.items():
        lines += ["", f"## {name}", "", *([f"- {item}" for item in items] or ["None."])]
    return "\n".join([*lines, ""])


def propose(folder: Path, cache: Path, keys: Sequence[str], *, env: Mapping[str, str], transport: http.Transport = http.fetch) -> Links:
    """Match the shown works of a project and write the update file and the report into `records/reports/`.

    Parameters
    ----------
    folder : Path
        Project folder; it must lie on a supported file system.
    cache : Path
        Existing cache folder outside every project (API answers and `pages/`).
    keys : Sequence[str]
        Works one side of each pair must be among; every shown work when empty.
    env : Mapping[str, str]
        The environment; it may hold `OPENALEX_API_KEY`.
    transport : http.Transport
        The request function of the OpenAlex lookups.

    Raises
    ------
    ValueError
        If a key names no shown work or the project does not load.
    common.locks.LockError
        If another writer holds the project lock, or the cache folder lies inside a project.
    http.SourceError
        If a request fails; nothing is written.

    """
    common.locks.require_supported(folder)
    client = identify.cache_client(cache, env, transport)
    with common.locks.hold_project(folder, _HELD):
        project = store.load_project(folder)
        works = _shown(project)
        if unknown := [key for key in keys if key not in works]:
            msg = f"no shown work of the project: {', '.join(unknown)}"
            raise ValueError(msg)

        def raised(key: str) -> tuple[frozenset[int], ...]:
            name, texts = inputs.pdf_pages(folder, works[key], cache / "pages")
            return evidence.layout.read_raised(pdfs.pdf_files(folder)[name], texts)

        notes: list[str] = []
        named = _named(client, works, notes)
        links = replace(match(works, _load_pages(folder, cache, works, notes), keys, named, raised), notes=tuple(notes))
        common.files.ensure_folders(folder / common.paths.REPORTS)
        slot = folder / common.paths.SLOT
        common.files.replace_text(folder / UPDATE_FILE, render_update(links, works, project.settings.language), temporary=slot)
        common.files.replace_text(folder / REPORT_FILE, render_report(links), temporary=slot)
    return links
