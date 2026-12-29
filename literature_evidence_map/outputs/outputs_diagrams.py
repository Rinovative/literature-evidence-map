"""The slides of the deck's diagrams of the connections: which works each one shows, and where its boxes, arrows and texts stand.

Responsibilities:
  - Lay out every foundation of the project (`outputs_foundations.foundations`) with the works that build on it or compare
    with it above or right of it, what it builds on itself and its resources below or left of it, and on every arrow the kind
    of the connection, its few words (`Relation.gist`) and the page (`layout`)
  - Give a foundation the room its connections need: one with at least `_OWN` followers a slide of its own, one with more than
    `outputs_foundations.MANY` that build on it an overview of the most used of these with their own, then its other followers
    in their groups (`Relation.group`), the others share slides
  - Tell which slide shows a work best (`places`)

Design principles:
  - Every kind of connection is drawn alike, in a colour of its own; only where the works that build on a foundation have boxes
    and those that compare with it make more than `outputs_foundations.MANY`, the latter share one box as a list
  - A foundation's box says how many connections it has of each kind only where they stand on several slides
  - A connection is drawn as the project's records hold it, with its quote's page and, when the quote is not confirmed, marked;
    one without words shows its kind and page alone
  - Nothing overlaps: every height is what the measured lines of the texts need (`outputs_slide_texts.line_count`), a text on
    an arrow has its own room beside or above it, and an arrow runs in a lane no box stands in
  - A diagram's own slide takes the largest letters of `_SCALES` that fit; followers that fit at none stand in groups
  - No slide number changes the layout, so it is laid out once without and once with the links

This module does NOT:
  - Draw a shape or choose a colour (`outputs_slides`), or choose the words of a connection (`outputs_connections`)

Notes:
  Geometry in cm on the content of a slide, from `_TOP` down to `_BOTTOM`. An arrow points to what is built on, from a work
  down to its foundation, on the shared slides to the left.

"""

import dataclasses
import itertools
from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Literal

from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

from . import outputs_checks as checks
from . import outputs_foundations as foundations
from . import outputs_slide_texts as texts

type Look = Literal["foundation", "work", "compared", "list", "resource"]  # what a box shows, which its colours tell
type _Paragraphs = Sequence[Sequence[texts.Text]]
type _Point = tuple[float, float]

LEFT, WIDTH = 2.24, 30.58  # the content column of a slide
_TOP, _BOTTOM = 3.2, 16.8
_OWN = 6  # followers from which a foundation has a slide of its own
_USED, _KEY = 2, 5  # followers a work needs to stand in an overview, and the most works that do
_LEAST_KEY = 3  # works an overview needs, else every follower stands in its group
_SCALES = (1.3, 1.2, 1.1, 1.0, 0.9, 0.8)
_BELOW = 6  # boxes in the row below a foundation, the last one a list when there are more
_NAME, _INFO, _SAID, _GROUP = 14, 10, 10.5, 12  # points at scale 1: a name, what the work is, the words of a connection, a group
_SHARED_NAME, _SHARED_INFO, _SHARED_SAID = 12, 9.5, 10
_PADDING = (0.2, 0.12)  # at the sides and at the top and bottom of a box's text
_GAP, _LANE = 0.5, 0.75  # between two boxes, and the lane an arrow of the row above runs in
_FOOT = 0.35  # from a box's left edge to its arrow
_CLEAR = 0.2  # between a text and its arrow
_BETWEEN, _APART = 0.2, 0.45  # between two boxes of a foundation and between two foundations on a shared slide
_RISE = 0.8  # of the arrow from a list, of the works that build on one of an overview or that compare with a foundation
_LISTED = 7  # boxes left of a foundation on a shared slide, the last one a list when there are more or when they are taller than a slide
_COLUMN = 7.6  # width of the list of the works that compare with a foundation beside the boxes of those that build on it
_CITED = 6  # names in such a list, the others counted alone
_TERM, _WHAT = 40, 90  # characters shown of a work's term and of what it is or a resource's name, cut by words
_SPARE = 0.6  # by how much a box on a shared slide is at most taller than its text needs
_TITLE = 24  # points of a slide's title, one line
_COLOURS: Mapping[str, texts.Role] = {"extends": "accent", "adopts": "second", "uses": "second", "compares": "grey"}  # by the kind of a connection
_STUB = 0.8  # how far above its lower edge a group's box is joined to the arrow beside it


@dataclass(frozen=True, slots=True)
class Box:
    """A box with its paragraphs, each of texts one after the other; `keys` are the works it names."""

    area: tuple[float, float, float, float]
    paragraphs: _Paragraphs
    look: Look
    keys: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Arrow:
    """A line through the points, with a head at the last one or none."""

    points: Sequence[_Point]
    role: texts.Role
    head: bool = True


@dataclass(frozen=True, slots=True)
class Label:
    """The texts beside or above an arrow."""

    area: tuple[float, float, float, float]
    texts: Sequence[texts.Text]
    centred: bool = False


@dataclass(slots=True)
class Page:
    """One slide of the diagrams: the end of its title and what stands on it."""

    title: str
    boxes: list[Box] = field(default_factory=list)
    arrows: list[Arrow] = field(default_factory=list)
    labels: list[Label] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class Jumps:
    """Where the names lead: the slide of a work in the deck and of its diagram; empty while the layout decides them."""

    works: Mapping[str, int] = field(default_factory=dict)
    diagrams: Mapping[str, int] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class _Item:
    """What stands at the other end of an arrow: its box, the texts of the arrow and whether the arrow leads to it."""

    keys: tuple[str, ...]
    paragraphs: _Paragraphs
    look: Look
    said: Sequence[texts.Text]
    to: bool


def _height(paragraphs: _Paragraphs, width: float) -> float:
    """Return the height of a box of the width with the paragraphs."""
    lines = (texts.line_count(line, width - 2 * _PADDING[0]) * max(text.size for text in line) for line in paragraphs)
    return sum(lines) * texts.PT_CM * texts.LINE + 2 * _PADDING[1]


def _said_height(said: Sequence[texts.Text], width: float) -> float:
    """Return the height of the texts of an arrow in the width, 0 without one."""
    return texts.line_count(said, width) * said[0].size * texts.PT_CM * texts.LINE if said else 0.0


def _fitted(said: Sequence[texts.Text], width: float) -> Sequence[texts.Text]:
    """Return the texts of an arrow at the size at which their longest word stands on one line of the width."""
    words = [(text, word) for text in said for word in text.text.replace("-", "- ").split(" ")]
    longest = max((texts.advance(word, text.size) for text, word in words), default=0.0) * 1.1
    if longest <= width:
        return said
    return [dataclasses.replace(text, size=max(7.0, int(2 * text.size * width / longest) / 2)) for text in said]


def places(pages: Sequence[Page], first: int) -> dict[str, int]:
    """Return the slide of each work in the diagrams, from slide `first` on: that of its own, else the first with its box, else with its name."""
    found: dict[str, int] = {}
    for look in ("foundation", "work", "compared", "list"):
        for number, page in enumerate(pages, first):
            for box in page.boxes:
                if box.look == look:
                    found |= {key: number for key in box.keys if key not in found}
    return found


def _cut(text: str, most: int) -> str:
    """Return the text, one longer than `most` characters cut there after a word with an ellipsis."""
    return text if len(text) <= most else (text[: most + 1].rpartition(" ")[0] or text[:most]).rstrip(" ,:;-") + texts.ELLIPSIS


def _fits(page: Page) -> bool:
    """Whether no box stands above the content of the slide."""
    return min(box.area[1] for box in page.boxes) >= _TOP


def _look(link: foundations.Link) -> Look:
    """Return the look of a follower's box."""
    return "compared" if link.relation.role == foundations.COMPARES else "work"


class _Drawing:
    """The diagrams of one project while they are laid out."""

    def __init__(self, project: store.Project, words: Mapping[str, str], jumps: Jumps, pdf: Callable[[schema.Work], str | None]) -> None:
        self.words, self.jumps, self.pdf = words, jumps, pdf
        self.statuses = checks.STATUS_LABELS[project.settings.language]
        self.found = foundations.foundations(project.works)
        self.of = {item.work.key: item for item in self.found}
        named = foundations.names([*project.works.values()])
        self.names = {key: foundations.Name(_cut(name.term, _TERM), _cut(name.cited, _TERM), _cut(name.what, _WHAT)) for key, name in named.items()}
        self.resources = foundations.resources(project.resources.values())

    def many(self, number: int, name: str) -> str:
        """Return the words for a number of works."""
        return self.words[f"one_{name}"] if number == 1 else self.words[f"{name}s" if name == "follower" else name].format(count=number)

    def builders(self, key: str) -> Sequence[foundations.Link]:
        """Return the connections of the works that build on the work."""
        return self.of[key].builders if key in self.of else ()

    # ------------------------------------------------------------ texts
    def named(self, work: schema.Work, size: float, info: float) -> list[Sequence[texts.Text]]:
        """Return the paragraphs of a work's box: its term, then author, year and what it is."""
        name = self.names[work.key]
        rows: list[Sequence[texts.Text]] = [[texts.Text(name.term, size, size, bold=True, link=self.jumps.works.get(work.key))]]
        if rest := texts.DOT.join(part for part in (name.cited, name.what) if part):
            rows.append([texts.Text(rest, info, info, color="grey")])
        return rows

    def page(self, page: int | None, link: texts.Link) -> list[texts.Text]:
        """Return the page a connection stands on as a text that opens the PDF, none without a page."""
        return [texts.Text(" "), texts.Text(f"({self.words['page']}\N{NO-BREAK SPACE}{page})", link=link)] if page else []

    def unconfirmed(self, owner: schema.Work, relation: schema.Relation) -> str:
        """Return the mark behind a connection held by the record of `owner` whose quote is not confirmed, else an empty text."""
        status = checks.item_status(owner, f"relations[{relation.id}]")
        return "" if status in (None, "verified") else f" [{self.statuses[status]}]"

    def said(self, owner: schema.Work, relation: schema.Relation, size: float) -> list[texts.Text]:
        """Return the texts of a connection held by the record of `owner`: its kind, its few words and its page, marked when unconfirmed."""
        kind = texts.Text(self.words[relation.role], bold=True, color=_COLOURS[relation.role])
        open_ = self.unconfirmed(owner, relation)
        words = f"{f' {relation.gist}' if relation.gist not in (None, schema.NO_GIST) else ''}{open_}"
        found = [kind, *([texts.Text(words, marked=bool(open_))] if words else []), *self.page(relation.citing.page, self.pdf(owner))]
        return [dataclasses.replace(text, size=size, floor=size) for text in found]

    def cited(self, link: foundations.Link, owner: schema.Work, size: float) -> texts.Text:
        """Return the name of a connection's other work for a list, marked when the connection is unconfirmed."""
        open_, key = self.unconfirmed(owner, link.relation), link.work.key
        return texts.Text(f"{self.names[key].short}{open_}", size, size, marked=bool(open_), link=self.jumps.works.get(key))

    def below(self, item: foundations.Foundation, name: float, info: float, said: float, most: int) -> list[_Item]:
        """Return what a foundation builds on and its resources, at most `most` boxes, the last one then a list of the others."""
        key, owner = item.work.key, item.work
        items = [
            _Item((link.work.key,), self.named(link.work, name, info), "work", self.said(owner, link.relation, said), to=True) for link in item.bases
        ]
        for resource, role, locator in self.resources.get(key, ()):
            title = texts.Text(_cut(resource.name, _WHAT), name, name, bold=True, link=resource.links[0].url if resource.links else None)
            facts = texts.DOT.join(str(fact) for fact in (self.words[resource.kind], resource.year) if fact)
            kind = texts.Text(self.words[f"resource_{role}"], said, said, bold=True, color="third")
            page = [dataclasses.replace(text, size=said, floor=said) for text in self.page(locator.page, self.pdf(owner))]
            rows = [[title], [texts.Text(facts, info, info, color="grey")]]
            items.append(_Item((), rows, "resource", [kind, *page], to=role != "implements"))
        if len(items) <= most:
            return items
        rest = items[most - 1 :]
        shown = [[texts.Text(self.words["more"].format(count=len(rest)), said, said, bold=True)]]
        told = [self.cited(link, owner, info) for link in item.bases]
        titles = [row.paragraphs[0][0] for row in items[len(told) :]]
        told += [dataclasses.replace(title, text=_cut(title.text, _TERM), size=info, floor=info, bold=False) for title in titles]
        shown += [[text] for text in told[most - 1 :][:_CITED]]
        shown += [[texts.Text(texts.ELLIPSIS, info, info)]] * (len(rest) > _CITED)
        return [*items[: most - 1], _Item(tuple(key for row in rest for key in row.keys), shown, "list", [], to=True)]

    def bar(self, item: foundations.Foundation, scale: float, *, counted: bool) -> list[Sequence[texts.Text]]:
        """Return the paragraphs of a foundation's bar: its name, then its followers by kind when `counted`, its code and its data."""
        name, size = self.names[item.work.key], round(16 * scale)
        rest = texts.DOT.join(part for part in (name.cited, name.what) if part)
        extending = sum(link.relation.role == "extends" for link in item.builders)
        comparing = len(item.followers) - len(item.builders)
        counts = ((extending, "extend"), (len(item.builders) - extending, "use"), (comparing, "compare")) if counted else ()
        links = item.work.links
        facts: list[tuple[str, texts.Link]] = [(self.many(number, kind), None) for number, kind in counts if number]
        facts += [
            (self.words[kind], found[0].url)
            for kind, found in (("own_code", links.code), ("own_weights", links.weights), ("own_data", links.access))
            if found
        ]
        told = [texts.Text(text, round(11 * scale), 8, color="grey", link=link) for text, link in facts]
        dot = texts.Text(texts.DOT, round(11 * scale), 8, color="grey")
        title = [
            texts.Text(name.term, size, size, bold=True, link=self.jumps.works.get(item.work.key)),
            texts.Text(f"  {rest}" if rest else "", size - 4, size - 4),
        ]
        return [title, *([[part for text in told for part in (dot, text)][1:]] if told else [])]

    def row(self, link: foundations.Link, size: float) -> Sequence[texts.Text]:
        """Return the line of a follower in a list; one that compares stands under a heading that says so."""
        kind, *told = self.said(link.work, link.relation, size)
        term = texts.Text(self.names[link.work.key].short, size, size, bold=True, link=self.jumps.works.get(link.work.key))
        return [term, *([] if link.relation.role == foundations.COMPARES else [texts.Text(" ", size, size), kind]), *told]

    # ------------------------------------------------------------ a foundation with slides of its own
    def ground(self, page: Page, item: foundations.Foundation, scale: float, *, below: bool = True, counted: bool = True) -> float:
        """Add the bar of a foundation (`bar`) and, below it, what it builds on; return the top of the bar."""
        items = self.below(item, round(12 * scale), 9.5 * scale, 10 * scale, _BELOW) if below else []
        edge = _BOTTOM
        if items:
            width = min(9.0, (WIDTH - _GAP * (len(items) - 1)) / len(items))
            room = width - _FOOT - _CLEAR
            said = [_fitted(entry.said, room) for entry in items]
            tall, gap = max(_height(entry.paragraphs, width) for entry in items), max(0.7, *(_said_height(text, room) + 0.3 for text in said))
            edge = _BOTTOM - tall - gap
            for index, (entry, text) in enumerate(zip(items, said, strict=True)):
                left = LEFT + index * (width + _GAP)
                page.boxes.append(Box((left, _BOTTOM - tall, width, tall), entry.paragraphs, entry.look, entry.keys))
                ends = ((left + _FOOT, edge), (left + _FOOT, _BOTTOM - tall))
                page.arrows.append(Arrow(ends if entry.to else ends[::-1], text[0].color if text else "grey"))
                page.labels.append(Label((left + _FOOT + _CLEAR, edge, room, gap), text))
        bar = self.bar(item, scale, counted=counted)
        height = _height(bar, WIDTH)
        page.boxes.append(Box((LEFT, edge - height, WIDTH, height), bar, "foundation", (item.work.key,)))
        return edge - height

    def single(self, item: foundations.Foundation) -> Page:
        """Return the one slide of a foundation with its followers as boxes in two rows above its bar.

        With more than `outputs_foundations.MANY` followers those that compare with it stand beside them as one list.
        """
        boxed = item.followers if len(item.followers) <= foundations.MANY else item.builders
        listed = item.followers[len(boxed) :]
        count, across = len(boxed), WIDTH - (_COLUMN + _GAP if listed else 0)
        columns = max(2 if listed else 3, -(-count // 2))
        full = (across - _GAP * (columns - 1)) / columns
        page = Page("")
        for scale in _SCALES:
            page = Page(self.names[item.work.key].term)
            base = top = self.ground(page, item, scale, counted=False)
            crossing: list[Arrow] = []
            for row, links in enumerate(itertools.batched(boxed, columns)):
                left = [LEFT + place * (full + _GAP) + (_LANE if not row and place + columns < count else 0) for place in range(len(links))]
                width = [LEFT + place * (full + _GAP) + full - start for place, start in enumerate(left)]
                rooms = [wide - _FOOT - _CLEAR for wide in width]
                said = [_fitted(self.said(link.work, link.relation, _SAID * scale), room) for link, room in zip(links, rooms, strict=True)]
                named = [self.named(link.work, round(_NAME * scale), _INFO * scale) for link in links]
                gap = max(0.8, *(_said_height(text, room) + 0.35 for text, room in zip(said, rooms, strict=True)))
                tall = max(_height(rows, wide) for rows, wide in zip(named, width, strict=True))
                for link, start, wide, text, rows in zip(links, left, width, said, named, strict=True):
                    page.boxes.append(Box((start, top - gap - tall, wide, tall), rows, _look(link), (link.work.key,)))
                    crossing.append(Arrow(((start + _FOOT, top - gap), (start + _FOOT, base)), text[0].color))
                    page.labels.append(Label((start + _FOOT + _CLEAR, top - gap, wide - _FOOT - _CLEAR, gap), text))
                top -= gap + tall
            page.arrows += crossing
            if listed:
                heading = texts.Text(self.words[f"group_{foundations.COMPARES}"], _GROUP * scale, _GROUP * scale, bold=True, color="accent")
                rows = [[heading], *(self.row(link, _INFO * scale) for link in listed)]
                left_, height = LEFT + WIDTH - _COLUMN, _height(rows, _COLUMN)
                page.boxes.append(Box((left_, base - _RISE - height, _COLUMN, height), rows, "list", tuple(link.work.key for link in listed)))
                page.arrows.append(Arrow(((left_ + _FOOT, base - _RISE), (left_ + _FOOT, base)), "grey"))
            if _fits(page):
                break
        return page

    def between(self, keys: Sequence[str]) -> dict[frozenset[str], tuple[str, schema.Relation]]:
        """Return the connection of each pair of the works that has one, with the work that builds on the other."""
        return {
            frozenset((key, link.work.key)): (link.work.key, link.relation) for key in keys for link in self.builders(key) if link.work.key in keys
        }

    def overview(self, item: foundations.Foundation, shown: Sequence[foundations.Link], scale: float) -> Page:
        """Return the slide of a foundation's most used followers, with the works that build on them above and their own connections between them."""
        page, of = Page(self.names[item.work.key].term), {link.work.key: link for link in shown}
        base, joined = self.ground(page, item, scale), self.between([*of])
        order = max(itertools.permutations(of), key=lambda keys: sum(frozenset(pair) in joined for pair in itertools.pairwise(keys)))
        gaps = [3.0 if frozenset(pair) in joined else 0.7 for pair in itertools.pairwise(order)]
        width = (WIDTH - sum(gaps)) / len(order)
        room = width - _FOOT - _CLEAR
        said = {key: _fitted(self.said(of[key].work, of[key].relation, _SAID * scale), room) for key in order}
        gap = max(0.8, *(_said_height(text, room) + 0.35 for text in said.values()))
        named = {key: self.named(of[key].work, round(_NAME * scale), _INFO * scale) for key in order}
        tall = max(1.6, *(_height(rows, width) for rows in named.values()))
        top, left = base - gap - tall, LEFT
        for key, after in itertools.zip_longest(order, gaps):
            page.boxes.append(Box((left, top, width, tall), named[key], "work", (key,)))
            page.arrows.append(Arrow(((left + _FOOT, base - gap), (left + _FOOT, base)), said[key][0].color))
            page.labels.append(Label((left + _FOOT + _CLEAR, base - gap, room, gap), said[key]))
            self.upon(page, key, (left, top - _RISE, width))
            if after and after > 1:
                other = order[order.index(key) + 1]
                owner, relation = joined[frozenset((key, other))]
                text = _fitted(self.said(of[owner].work, relation, _SHARED_SAID), after - 0.3)
                ends = ((left + width, top + tall - 0.3), (left + width + after, top + tall - 0.3))
                page.arrows.append(Arrow(ends if owner == key else ends[::-1], text[0].color))
                height = _said_height(text, after - 0.3) + 0.05
                page.labels.append(Label((left + width + 0.15, ends[0][1] - 0.08 - height, after - 0.3, height), text, centred=True))
            left += width + (after or 0)
        return page

    def upon(self, page: Page, key: str, place: tuple[float, float, float]) -> None:
        """Add the list of the works that build on one of an overview, as many as fit above it, with its arrow."""
        left, bottom, width = place
        links = self.builders(key)
        rows = [[texts.Text(self.many(len(links), "follower"), _SAID, _SAID, bold=True, link=self.jumps.diagrams.get(key))]]
        for number, link in enumerate(links):
            row = [self.cited(link, link.work, _INFO)]
            rest = [texts.Text(self.words["more"].format(count=len(links) - number), _INFO, _INFO, color="grey", link=self.jumps.diagrams.get(key))]
            if _height([*rows, row, *([rest] if number < len(links) - 1 else [])], width) > bottom - _TOP:
                rows.append(rest)
                break
            rows.append(row)
        height = _height(rows, width)
        page.boxes.append(Box((left, bottom - height, width, height), rows, "list", tuple(link.work.key for link in links)))
        page.arrows.append(Arrow(((left + _FOOT, bottom), (left + _FOOT, bottom + _RISE)), "grey"))

    def grouped(self, item: foundations.Foundation, links: Sequence[foundations.Link], *, first: bool) -> list[Page]:
        """Return the slides of a foundation's followers by group, balanced over the columns they need; the first one shows what it builds on."""
        columns, gap = 4, _GAP + 0.05
        width = (WIDTH - gap * columns) / columns
        name = self.names[item.work.key].term
        groups: dict[tuple[str, bool], list[foundations.Link]] = defaultdict(list)
        for link in links:
            compares = link.relation.role == foundations.COMPARES
            named = None if compares else link.relation.group
            groups[named or self.words[f"group_{link.relation.role}"], compares].append(link)

        def head(title: str) -> Sequence[texts.Text]:
            return [texts.Text(title, _GROUP, _GROUP, bold=True, color="accent")]

        alone = max(_height([head(f"{title} (99/99)"), self.row(link, _INFO)], width) for (title, _), members in groups.items() for link in members)
        scale, room = 1.0, 0.0
        for scale in (scale for scale in _SCALES if scale <= 1):  # the letters below the lists give way before a list does
            room = self.ground(Page(name), item, scale, below=first) - 0.7 - _TOP
            if room >= alone:
                break

        cards: list[tuple[_Paragraphs, tuple[str, ...]]] = []
        for (title, _), members in sorted(groups.items(), key=lambda entry: -len(entry[1])):
            for count in itertools.count(1):
                parts = [members[part * len(members) // count : (part + 1) * len(members) // count] for part in range(count)]
                heads = [title if count == 1 else f"{title} ({part}/{count})" for part in range(1, count + 1)]
                rows = [[head(name), *(self.row(link, _INFO) for link in part)] for name, part in zip(heads, parts, strict=True)]
                if count == len(members) or max(_height(card, width) for card in rows) <= room:
                    break
            cards += [(card, tuple(link.work.key for link in part)) for card, part in zip(rows, parts, strict=True)]
        heights = [_height(card, width) for card, _ in cards]
        needed = max(1, -(-sum(heights) // (columns * room)))
        while True:
            stacks: list[list[int]] = [[] for _ in range(int(needed) * columns)]
            for index in sorted(range(len(cards)), key=lambda index: -heights[index]):
                min(stacks, key=lambda stack: sum(heights[place] + 0.4 for place in stack)).append(index)
            if needed >= len(cards) or max(sum(heights[place] + 0.4 for place in stack) - 0.4 for stack in stacks) <= room:
                break
            needed += 1
        stacks = sorted((sorted(stack) for stack in stacks if stack), key=lambda stack: stack[0])
        per_page = -(-len(stacks) // int(needed))
        pages = []
        for number, shown in enumerate(itertools.batched(stacks, per_page)):
            page = Page(name)
            base = self.ground(page, item, scale, below=first and not number)
            wide = (WIDTH - gap * per_page) / per_page
            for place, stack in enumerate(shown):
                left, bottom = LEFT + gap + place * (wide + gap), base - 0.7
                highest = bottom
                for index in reversed(stack):
                    card, keys = cards[index]
                    height = _height(card, wide)
                    page.boxes.append(Box((left, bottom - height, wide, height), card, "list", keys))
                    highest = bottom - min(height / 2, _STUB)
                    page.arrows.append(Arrow(((left, highest), (left - gap / 2, highest)), "grey", head=False))
                    bottom -= height + 0.4
                page.arrows.append(Arrow(((left - gap / 2, highest), (left - gap / 2, base)), "grey"))
            pages.append(page)
        return pages

    def own(self, item: foundations.Foundation) -> list[Page]:
        """Return the slides of a foundation that has its own."""
        if len(item.builders) <= foundations.MANY and _fits(page := self.single(item)):
            return [page]
        used = [link for link in item.builders if link.followers >= _USED]
        shown = sorted(used, key=lambda link: (-link.followers, link.work.key))[:_KEY]
        if len(shown) < _LEAST_KEY:
            return self.grouped(item, item.followers, first=True)
        keys = {link.work.key for link in shown}
        rest = [link for link in item.followers if link.work.key not in keys]
        overview = next((page for scale in _SCALES if scale <= 1 and _fits(page := self.overview(item, shown, scale))), None)
        if overview is None:
            return self.grouped(item, item.followers, first=True)
        return [overview, *(self.grouped(item, rest, first=False) if rest else [])]

    # ------------------------------------------------------------ foundations that share a slide
    def block(self, page: Page, item: foundations.Foundation, place: tuple[float, float], widths: Sequence[float], *, draw: bool = True) -> float:
        """Add a foundation between what it builds on and what builds on it, or only with the latter, at the left and top edge; return its height.

        `widths` are those of its boxes and arrows from left to right, five or three.
        """
        left, top = place
        edges = [left + sum(widths[:index]) for index in range(len(widths))]
        middle = len(widths) - 3
        right = []
        for link in item.followers:
            named, told = self.named(link.work, _SHARED_NAME, _SHARED_INFO), self.said(link.work, link.relation, _SHARED_SAID)
            right.append(_Item((link.work.key,), named, _look(link), told, to=False))
        own = self.named(item.work, _SHARED_NAME, _SHARED_INFO)
        rows: list[tuple[Sequence[_Item], int, int, list[Sequence[texts.Text]], list[float], list[float]]] = []
        tall = 0.0
        for most in range(_LISTED, 0, -1):  # until they fit a slide
            others = self.below(item, _SHARED_NAME, _SHARED_INFO, _SHARED_SAID, most) if middle else []
            left_side, right_side = [entry for entry in others if entry.to], [*right, *(entry for entry in others if not entry.to)]
            rows, tall = [], _height(own, widths[middle])
            for entries, box, arrow in ((left_side, 0, 1), (right_side, middle + 2, middle + 1)):
                said = [_fitted(entry.said, widths[arrow] - 2 * _CLEAR) for entry in entries]
                words = [_said_height(text, widths[arrow] - 2 * _CLEAR) for text in said]
                heights = [max(_height(entry.paragraphs, widths[box]), word + 0.35) for entry, word in zip(entries, words, strict=True)]
                rows.append((entries, box, arrow, said, words, heights))
                tall = max(tall, sum(heights) + _BETWEEN * (len(heights) - 1))
            if tall <= _BOTTOM - _TOP:
                break
        if not draw:
            return tall
        page.boxes.append(Box((edges[middle], top, widths[middle], tall), own, "foundation", (item.work.key,)))
        for shown, box, arrow, said, words, heights in rows:
            spare = (tall - sum(heights) - _BETWEEN * (len(heights) - 1)) / len(heights) if heights else 0.0
            edge = top
            for entry, text, word, height in zip(shown, said, words, heights, strict=True):
                high = height + spare
                drawn = height + min(spare, _SPARE)
                page.boxes.append(Box((edges[box], edge + (high - drawn) / 2, widths[box], drawn), entry.paragraphs, entry.look, entry.keys))
                line = edge + (high + word) / 2 + 0.05
                ends = ((edges[arrow] + widths[arrow], line), (edges[arrow], line))
                page.arrows.append(Arrow(ends, text[0].color if text else "grey"))
                if text:
                    page.labels.append(Label((edges[arrow] + _CLEAR, line - word - 0.1, widths[arrow] - 2 * _CLEAR, word), text, centred=True))
                edge += high + _BETWEEN
        return tall

    def title(self, page: Page) -> str:
        """Return the names of the foundations on a shared slide, as many as fit its title's line."""
        terms = list(dict.fromkeys(self.names[key].term for box in page.boxes if box.look == "foundation" for key in box.keys))
        for count in range(len(terms), 0, -1):
            shown = ", ".join(terms[:count]) + (f" {self.words['more'].format(count=len(terms) - count)}" if count < len(terms) else "")
            if texts.advance(f"{self.words['foundations']}: {shown}", _TITLE) * 1.1 <= WIDTH:
                return shown
        return terms[0]

    def shared(self, items: Sequence[foundations.Foundation], widths: Sequence[float], columns: int) -> list[Page]:
        """Return the slides of the foundations in columns of blocks of the widths, each where it fits first."""
        pages: list[Page] = []
        free: list[tuple[Page, float, float]] = []
        step = (WIDTH + 1.0) / columns
        for item in items:
            height = self.block(Page(""), item, (0, 0), widths, draw=False)
            index = next((index for index, (_, _, top) in enumerate(free) if top + height <= _BOTTOM), None)
            if index is None:
                pages.append(Page(""))
                index = len(free)
                free += [(pages[-1], LEFT + column * step, _TOP) for column in range(columns)]
            page, left, top = free[index]
            self.block(page, item, (left, top), widths)
            free[index] = (page, left, top + height + _APART)
        for page in pages:
            page.title = self.title(page)
        return pages


def layout(project: store.Project, words: Mapping[str, str], jumps: Jumps, pdf: Callable[[schema.Work], str | None]) -> list[Page]:
    """Return the slides of the diagrams of a shown project, none when its connections have no words (`outputs_foundations.labelled`).

    Parameters
    ----------
    project : store.Project
        The shown project.
    words : Mapping[str, str]
        The deck's labels in the project's language (`outputs_slides`).
    jumps : Jumps
        Where the names lead; empty for the layout that decides the slide numbers.
    pdf : Callable[[schema.Work], str | None]
        The link to a work's filed PDF.

    Returns
    -------
    list[Page]
        First the foundations with slides of their own, then those that build on something or have resources, then the others,
        in two columns where that needs fewer slides.

    """
    if not foundations.labelled(project.works.values()):
        return []
    drawing = _Drawing(project, words, jumps, pdf)
    wide = (6.8, 5.1, 6.78, 5.1, 6.8)
    own, rest = list[foundations.Foundation](), list[foundations.Foundation]()
    for item in drawing.found:
        alone = len(item.followers) >= _OWN or drawing.block(Page(""), item, (0, 0), wide, draw=False) > _BOTTOM - _TOP
        (own if alone else rest).append(item)
    chained, plain = list[foundations.Foundation](), list[foundations.Foundation]()
    for item in rest:
        (chained if item.bases or drawing.resources.get(item.work.key) else plain).append(item)
    pages = [page for item in own for page in drawing.own(item)]
    apart = [*drawing.shared(chained, wide, 1), *drawing.shared(plain, (4.8, 5.0, 4.99), 2)]
    return pages + min(apart, drawing.shared([*chained, *plain], wide, 1), key=len)
