"""Tests of the proposal of citation links (`sources_citations`) on invented works, page texts and a fake transport without network.

Responsibilities:
  - Check that a title cut by line numbers, hyphenation and a control character is found on its page with a quote the quote
    check confirms, without the control character and at most 200 characters long
  - Check what is not proposed: a title without its author, one in another author's entry, a title before the references
    or in a PDF without a reference heading (named), a pair with a stored relation of another role
  - Check that a surname far before the title is found within a long author list of the work and not for a short one
  - Check that of titles that start alike the longest wins, that another part or number is open and never proposed, and
    that works with equal titles are told apart by the entry's year, else open
  - Check that a short title without its year, an entry with another year and a hit the quote check does not confirm are open
  - Check that a stored `cites` relation without a confirmed quote is proven under its id, or listed with its reason, that
    a confirmed one and one beside another role keep the pair out, and that `store` files the quote with id and detail kept
  - Check which places of the text cite an entry (label groups, author and year with suffix) and which only look like it, the
    bounds of the citing sentence and where there is none, and that `store` files it with the entry as further passage
  - Check where a superscript cites by its height, which raised numbers are none, and that a run reads the heights from the PDF
  - Check the command's run: the pairs OpenAlex names (proven, with and without page texts), the keys that limit the pairs,
    the files written, the project's works unchanged, and that `store` verifies every quote of the update file

Design principles:
  - `match` is tested on page texts given as strings; the run on a small project whose page texts lie in the cache
  - The mount table is a file of the test naming the root as local, so the project lock is taken on any machine

This module does NOT:
  - Test the quote check, the title letters or the heading rule themselves (their own tests)
"""

import hashlib
import json
import re
import urllib.parse
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
import yaml
from test_evidence_layout import _pdf, _raise

from literature_evidence_map import cli, common, evidence
from literature_evidence_map.common import common_paths as paths
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store
from literature_evidence_map.project import project_update as update
from literature_evidence_map.sources import sources_citations as citations
from literature_evidence_map.sources import sources_http as http

CITING, CITED = "2022_Adler_Survey_of_drifting", "2015_Brandt_Estimating_the_drift"
TITLE = "Estimating the drift of floating markers in shallow channels"
ENTRY = f"[1] Brandt, C., Moser, D.: {TITLE}. J. Flow 3, 2015.\n"
UNVERIFIED = {"status": "unverified", "source": {"artifact": "agent", "ref": "store"}}


def _work(key: str, title: str, author: str, year: int, **metadata: object) -> schema.Work:
    label = f"{author.rsplit(maxsplit=1)[-1]} ({year})"
    data = {"title": title, "citation_label": label, "authors": [author, "Dora Moser"], "year": year, **metadata}
    return schema.Work.model_validate({"key": key, "legacy_id": key, "metadata": data, "classification": {"core": True}, "display": {"title": title}})


def _works(*others: schema.Work) -> dict[str, schema.Work]:
    works = (_work(CITING, "Survey of drifting markers", "Ann Adler", 2022), _work(CITED, TITLE, "Carl Brandt", 2015), *others)
    return {work.key: work for work in works}


def _match(references: str, *others: schema.Work) -> citations.Links:
    return citations.match(_works(*others), {CITING: ("Survey of drifting markers", f"Text.\nReferences\n{references}")})


def _pairs(links: tuple[citations.Link, ...]) -> list[tuple[str, str]]:
    return [(link.citing, link.cited) for link in links]


def test_a_title_cut_by_line_numbers_hyphenation_and_a_control_character_is_proven_on_its_page() -> None:
    cut = "[7] Brandt, C., Moser, D. \x012015. Estimating the drift of float-\r\n412\r\ning markers in shal-\r\nlow channels. J. Flow 3.\r\n"
    pages = ("Survey of drifting markers", "Text.\r\nReferences\r\n[1] Nobody.\r\n", cut)
    (link,) = citations.match(_works(), {CITING: pages}).proven
    assert (link.citing, link.cited, link.page) == (CITING, CITED, 3)
    assert link.quote == "Estimating the drift of float- 412 ing markers in shallow channels."
    assert evidence.quotes.verify_quote(link.quote, pages, 3).status == "verified_normalized"


@pytest.mark.parametrize("printed", ["Carl Brandt", "C. Brandt"])
def test_a_quote_starts_with_the_given_name_printed_before_the_surname(printed: str) -> None:
    (link,) = _match(f"[1] D. Keller: Other work. 2011.\n[2] {printed}, D. Moser: {TITLE}. J. Flow 3, 2015.\n").proven
    assert link.quote == f"{printed}, D. Moser: {TITLE}."


def test_a_long_entry_is_cut_to_200_characters_at_word_ends_and_keeps_its_title() -> None:
    names = ", ".join(f"Partner{letter} X." for letter in "abcdefghijkl")
    (link,) = _match(f"[1] Brandt, C., {names}: {TITLE}. J. Flow 3, 2015.\n").proven
    assert len(link.quote) <= 200
    assert link.quote.endswith(f"X.: {TITLE}.")
    assert link.quote.startswith(("Partner", "X."))


@pytest.mark.parametrize(
    "references",
    [
        f"[1] {TITLE}. J. Flow 3, 2015.\n",
        f"[1] Brandtner, C.: {TITLE}. J. Flow 3, 2015.\n",
        f"[1] Brandt, C.: Other work. J. Flow 1, 2011\n[2] Keller, F.: {TITLE}. J. Flow 3, 2015.\n",
        f"Brandt, C.: Other work. J. Flow 1, 2011.\nKeller, F.: {TITLE}. J. Flow 3, 2015.\n",
    ],
    ids=["author-missing", "longer-surname", "author-of-another-numbered-entry", "author-of-another-entry"],
)
def test_a_title_without_its_first_author_in_the_same_entry_is_not_cited(references: str) -> None:
    links = _match(references)
    assert (links.proven, links.open) == ((), ())


@pytest.mark.parametrize(
    ("entry", "quote"), [("Li, A.: Flow. 2015.", ""), ("Li, A.: Flow. Journal of Sand 3, 2015.", "Li, A.: Flow. Journal of Sand")]
)
def test_a_short_entry_is_quoted_up_to_its_border_and_stays_open_when_that_is_too_little(entry: str, quote: str) -> None:
    links = _match(f"[1] {entry}\n[2] Margaret Keller: Other work. J. Flow 1, 2011.\n", _work("2015_Li_Flow", "Flow", "Ann Li", 2015))
    assert [(link.cited, link.quote or "") for link in (*links.proven, *links.open)] == [("2015_Li_Flow", quote)]


def test_a_year_at_the_line_end_right_before_the_title_is_no_border_of_two_entries() -> None:
    assert _pairs(_match(f"Brandt, C., Moser, D., 2015.\n{TITLE}. J. Flow 3.\n").proven) == [(CITING, CITED)]


def test_a_surname_far_before_the_title_counts_only_within_the_reach_of_the_works_long_author_list() -> None:
    others = [f"Xaver Hollerbach{first}{second}" for first in "abcde" for second in "abcdef"]
    names = ", ".join(f"{name.split()[1]}, X." for name in others)  # about 400 letters between the surname and the title
    pages = {CITING: ("Survey of drifting markers", f"Text.\nReferences\n[1] Brandt, C., {names}: {TITLE}. J. Flow 3, 2015.\n")}
    long = _work(CITED, TITLE, "Carl Brandt", 2015, authors=["Carl Brandt", *others])
    assert _pairs(citations.match(_works() | {CITED: long}, pages).proven) == [(CITING, CITED)]
    assert citations.match(_works(), pages).proven == ()


def test_the_longest_of_titles_that_start_alike_wins_and_another_part_or_number_is_open() -> None:
    first, second = "2016_Brandt_part_one", "2017_Brandt_part_two"
    parts = (_work(first, f"{TITLE}. Part I", "Carl Brandt", 2016), _work(second, f"{TITLE}. Part II: Field tests", "Carl Brandt", 2017))
    links = _match(f"[1] Brandt, C.: {TITLE}. Part II: Field tests. J. Flow 5, 2017.\n", *parts)
    assert (_pairs(links.proven), links.open) == ([(CITING, second)], ())
    links = _match(f"[1] Brandt, C.: {TITLE}. Part III. J. Flow 6, 2018.\n", *parts)
    assert (links.proven, _pairs(links.open)) == ((), [(CITING, CITED)])
    numbered = [_work(f"201{number}_Brandt_part_{name}", f"{TITLE} {number}", "Carl Brandt", 2018) for number, name in ((2, "b"), (3, "c"))]
    links = _match(f"[1] Brandt, C.: {TITLE} 3. J. Flow 7, 2018.\n", *numbered)
    assert [(link.cited, link.quote.endswith(f"{TITLE} 3.")) for link in links.proven] == [("2013_Brandt_part_c", True)]
    links = _match(f"[1] Brandt, C.: {TITLE}: 2. Field tests. J. Flow 7, 2015.\n")
    assert (links.proven, _pairs(links.open)) == ((), [(CITING, CITED)])


def test_works_with_equal_titles_are_told_apart_by_the_year_of_the_entry_else_open() -> None:
    twin = _work("2018_Brandt_Estimating_the_drift", TITLE, "Carl Brandt", 2018)
    assert _pairs(_match(ENTRY, twin).proven) == [(CITING, CITED)]
    links = _match(ENTRY.replace("2015", "in press"), twin)
    assert (links.proven, _pairs(links.open)) == ((), [(CITING, CITED), (CITING, twin.key)])


def test_a_short_title_needs_its_year_in_the_entry_and_a_long_one_with_another_year_is_open() -> None:
    short = _work("2014_Brandt_Drift_maps", "Drift maps", "Carl Brandt", 2014)
    assert _pairs(_match("[1] Brandt, C.: Drift maps. Flow Press, 2014.\n", short).proven) == [(CITING, short.key)]
    links = _match("[1] Brandt, C.: Drift maps. Flow Press, 2011.\n[2] Keller, F.: Waves, 2014.\n", short)
    assert (links.proven, _pairs(links.open)) == ((), [(CITING, short.key)])
    links = _match(ENTRY.replace("2015", "2009"))
    assert (links.proven, _pairs(links.open)) == ((), [(CITING, CITED)])


def test_a_title_outside_the_references_is_not_cited_and_a_work_without_a_reference_heading_is_named() -> None:
    links = citations.match(_works(), {CITING: (ENTRY, "Text.\nReferences\n[1] Nobody.\n"), CITED: ("Text without a list.",)})
    assert (links.proven, links.open, links.headless) == ((), (), (CITED,))


def test_a_pair_with_a_stored_relation_of_another_role_in_the_same_direction_is_neither_proposed_nor_listed() -> None:
    works = _works()
    relation = schema.Relation.model_validate({"id": "r1", "role": "extends", "target": CITED, "detail": "d", "citing": UNVERIFIED})
    works[CITING] = works[CITING].model_copy(update={"relations": [relation]})
    links = citations.match(works, {CITING: (f"References\n{ENTRY}",)}, named={(CITING, CITED), (CITED, CITING)})
    assert (links.proven, links.open, links.openalex_only) == ((), (), ())
    assert _pairs(links.openalex_without_text) == [(CITED, CITING)]  # the other direction stays


def _citing(work: schema.Work, *relations: tuple[str, str, str]) -> schema.Work:
    """Return the work with relations r1, r2, ... of these roles, targets and locator statuses."""
    quoted = UNVERIFIED | {"quote": "q", "page": 1, "place": "Sec. 1"}
    built = [
        {"id": f"r{number}", "role": role, "target": target, "detail": f"d{number}", "citing": quoted | {"status": status}}
        for number, (role, target, status) in enumerate(relations, start=1)
    ]
    return work.model_copy(update={"relations": [schema.Relation.model_validate(item) for item in built]})


def test_a_stored_citation_without_a_confirmed_quote_is_proven_and_every_other_relation_stays() -> None:
    works, pages = _works(), {CITING: ("Survey of drifting markers", f"Text.\nReferences\n{ENTRY}")}
    for relations, proven in (
        ([("cites", CITED, "unverified")], ("r1",)),
        ([("cites", CITED, "needs_review"), ("cites", CITED, "no_text")], ("r1", "r2")),
        ([("cites", CITED, "verified"), ("cites", CITED, "unverified")], ("r2",)),
        ([("cites", CITED, "unverified"), ("uses", CITED, "unverified")], ("r1",)),
        ([("cites", CITED, "verified"), ("uses", CITED, "unverified")], ()),
    ):
        works[CITING] = _citing(works[CITING], *relations)
        links = citations.match(works, pages, named={(CITING, CITED)})
        assert (links.proven, links.open, links.openalex_only, links.stored_open) == ((), (), (), ())
        assert [(link.relations, link.page) for link in links.stored_proven] == ([(proven, 2)] if proven else [])


def test_a_stored_citation_the_pdf_does_not_prove_is_listed_with_its_reason() -> None:
    other = _work("2011_Ernst_Channel_flow", "Channel flow at low speed", "Eva Ernst", 2011)
    nameless = _work("2010_Nobody_Tide_tables", "Tide tables of the northern shore", "X", 2010)
    texts = {CITING: (f"References\n{ENTRY.replace('2015', '2009')}",), other.key: ("Text without a list.",)}
    works = _works(other, nameless)
    works[CITING] = _citing(works[CITING], *(("cites", key, "unverified") for key in (CITED, other.key, nameless.key)))
    works[CITED] = _citing(works[CITED], ("cites", other.key, "unverified"))
    works[other.key] = _citing(works[other.key], ("cites", CITED, "unverified"))
    links = citations.match(works, texts, named={(CITING, other.key)})
    assert (links.open, links.stored_proven, links.openalex_only) == ((), (), ())
    reasons = {(link.citing, link.cited): link.reason for link in links.stored_open}
    assert list(reasons) == sorted(reasons)
    assert "another year" in reasons[CITING, CITED]
    assert reasons[CITING, other.key] == "no entry with its title and first author; OpenAlex names the pair"
    assert "too short" in reasons[CITING, nameless.key]
    assert reasons[CITED, other.key] == "the citing work has no page texts"
    assert reasons[other.key, CITED] == "the citing work has no reference heading"
    assert [link.citing for link in citations.match(works, texts, [nameless.key]).stored_open] == [CITING]


def test_a_hit_whose_quote_the_check_does_not_confirm_is_open(monkeypatch: pytest.MonkeyPatch) -> None:
    refused = evidence.quotes.QuoteCheck("unverified", None, 0.0, "no match")
    monkeypatch.setattr(evidence.quotes, "verify_quote", lambda *_: refused)
    links = _match(ENTRY)
    assert (links.proven, [(link.cited, link.page) for link in links.open]) == ((), [(CITED, 2)])


def _said(body: str, references: str = ENTRY) -> str | None:
    """Return the citing sentence found for the pair in a body text of page 2, checked to stand there."""
    (link,) = citations.match(_works(), {CITING: ("Survey of drifting markers", f"Text.\n{body}\nReferences\n{references}")}).proven
    assert link.sentence is None or link.sentence[0] == 2
    return link.sentence and link.sentence[1]


NUMBERED = "[1] Keller, F.: Waves. 2011.\n" + ENTRY.replace("[1]", "[2]") + "[3] Nobody: Sand. 2012.\n"


@pytest.mark.parametrize(
    ("body", "cited"),
    [
        ("Drift was estimated before [2].", True),
        ("Drift was estimated before [3, 2].", True),
        ("Drift was estimated before [1–3].", True),  # noqa: RUF001
        ("Drift was estimated before [1]–[3].", True),  # noqa: RUF001
        ("Drift was estimated as the difference [1] - [3].", False),
        ("A long chain." + "[1]" * 60 + "x and the drift was estimated before [2].", True),  # read in linear time
        ("Drift was estimated before [1, 3].", False),
        ("Drift was estimated before (2).", False),
        ("The drift of all markers lies in the range [2, 3].", False),
        ("The drift of the markers is taken from a[2].", False),
        ("The drift of the markers is x = [2].", False),
        ("The drift of all the markers covers [0, 2].", False),
    ],
)
def test_a_numbered_entry_is_cited_by_a_bracket_group_with_its_label_and_never_by_an_index_or_interval(body: str, *, cited: bool) -> None:
    assert _said(body, NUMBERED) == (body if cited else None)


@pytest.mark.parametrize(
    "before", ["[1] Keller, F.: Waves. 2011.\nReferences\n", "Keller, F.: Waves. 2011.\n"], ids=["earlier-list", "labels-after-entries"]
)
def test_a_label_that_belongs_to_another_entry_cites_none(before: str) -> None:
    assert _said("Drift was estimated before [1].", before + ENTRY) is None


OPEN_ENTRY = ENTRY.removeprefix("[1] ")
SUFFIXED = f"Brandt, C., Ernst, E., 2015a. Other work. J. Flow 1.\nBrandt, C., Moser, D., 2015b. {TITLE}. J. Flow 3.\n"


@pytest.mark.parametrize(
    ("body", "references", "cited"),
    [
        ("Drift was estimated by Brandt and Moser (2015).", OPEN_ENTRY, True),
        ("Drift was estimated before (Keller, 2011; Brandt et al., 2015).", OPEN_ENTRY, True),
        ("Drift was estimated by Brandt and Keller (2015).", OPEN_ENTRY, False),
        ("Drift was estimated by Keller and Carl Brandt (2015).", OPEN_ENTRY, False),
        ("Drift was estimated by Brandtner et al. (2015).", OPEN_ENTRY, False),
        ("Drift was estimated by Keller, Brandt (2015).", OPEN_ENTRY + "Keller, F., 2011. Waves. J. Flow 1.\n", False),
        ("However, Brandt et al. (2015) estimated the drift.", OPEN_ENTRY, True),
        ("Drift was estimated by Brandt et al. (2016).", OPEN_ENTRY, False),
        ("Drift was estimated by Brandt et al. (2015a, b).", SUFFIXED, True),
        ("Drift was estimated by Brandt et al. (2015a).", SUFFIXED, False),
        ("Drift was estimated by Brandt et al. (2015).", SUFFIXED.replace("5a", "5").replace("5b", "5"), False),
    ],
)
def test_an_entry_is_cited_by_its_first_author_and_year_and_by_the_suffix_where_another_entry_shares_both(
    body: str, references: str, *, cited: bool
) -> None:
    assert _said(body, references) == (body if cited else None)


@pytest.mark.parametrize(
    ("body", "sentence"),
    [
        ("Waves. Moser et al. show in Fig. 3 that 2.5 markers drift [1]. Sand.", "Moser et al. show in Fig. 3 that 2.5 markers drift [1]."),
        ("2.1 Related work\nThe small mark\ufffeers drift in shal-\nlow channels [1].", "The small markers drift in shallow channels [1]."),
        ("Table 2: Markers that drift in channels [1].\nLater the markers were seen to drift [1].", "Later the markers were seen to drift [1]."),
        ("Figure 2. The markers drift through the channel [1].", None),
        ("The markers drift by Brandt et al. (2015). The markers drift in channels [1].", "The markers drift by Brandt et al. (2015)."),
        (f"The markers drift in {'x' * 400}[1].", None),
        ("The markers drift in every shallow channel and\n0.3 1.2\nthey stay in all of the deeper channels here [1].", None),
        ("Markers drift. [1] The channels are shallow and long.", None),
        ("The drift of the markers\x02 was estimated before [1].", None),
        ("markers that drift through a shallow channel [1].", None),
        ("Methods Alpha1, Beta2 and Gamma3 follow the drift [1].", "Methods Alpha1, Beta2 and Gamma3 follow the drift [1]."),
    ],
    ids=[
        "abbreviations",
        "heading-and-wraps",
        "caption",
        "in-a-caption",
        "both-forms",
        "no-spaces",
        "cut-by-a-table",
        "of-the-sentence-before",
        "control-character",
        "lower-case-start",
        "numbered-names",
    ],
)
def test_the_first_whole_sentence_around_the_citation_is_taken_and_none_where_its_bounds_are_in_doubt(body: str, sentence: str | None) -> None:
    assert _said(body) == sentence


def test_a_long_citing_sentence_is_cut_at_word_borders_around_the_citation() -> None:
    said = _said(f"Channels {'carry the markers ' * 30}as shown [1] and {'then drift further ' * 30}away.")
    assert said is not None
    assert 380 < len(said) <= 400
    assert " as shown [1] and " in said
    assert {*said.split()} <= {"carry", "the", "markers", "as", "shown", "[1]", "and", "then", "drift", "further"}


def _listed(label: int, entries: int = 8, form: str = "[{}]") -> str:
    """Return a numbered reference list with the cited work's entry at `label`."""
    other = "Keller, F.: Waves. 2011.\n"
    return "".join(f"{form.format(n)} {ENTRY.removeprefix('[1] ') if n == label else other}" for n in range(1, entries + 1))


def _raised_said(body: str, label: int = 2, elsewhere: str = "", *, references: str = "", heights: bool = True) -> str | None:
    """Return the citing sentence where the parts in braces are printed raised, after one citing `elsewhere` (the other entries of 8)."""
    elsewhere = elsewhere or ",".join(str(number) for number in range(1, 9) if number != label)
    page, raised = "", set()
    for part in re.split(r"(\{[^}]*\})", f"Text.\r\nOthers studied sand{{{elsewhere}}}.\r\n{body}\r\nReferences\r\n"):
        shown = part.strip("{}")
        if shown != part:
            raised.update(range(len(page), len(page) + len(shown)))
        page += shown
    pages = {CITING: ("Survey of drifting markers", page + (references or _listed(label)))}
    found = (lambda _: (frozenset(), frozenset(raised))) if heights else (lambda _: ())
    (link,) = citations.match(_works(), pages, raised=found).proven
    return link.sentence and link.sentence[1]


@pytest.mark.parametrize(
    ("body", "label", "sentence"),
    [
        ("Drift was estimated long before{2}.", 2, "Drift was estimated long before2."),
        ("Drift was estimated before [2].", 2, None),  # brackets cite nothing in a work that cites by superscripts
        ("The drift was measured in SiO2 layers.", 2, None),  # glued, not raised
        ("The drift covers one cm{2} of the channel.", 2, None),  # a unit's power
        ("The drift grows with r{5} in the channel.", 5, None),  # a letter's power
        ("The drift grows with Re{2} in the channel.", 2, None),  # a quantity's
        ("The drift grows with depth{2,5} / 3 in the channel.", 2, None),  # a power in a formula, no part of it
        ("The drift grows by a factor of 10.{6} The channels are shallow.", 6, None),  # 10 to the 6, the full stop before it
        ("The drift follows the sp{2} bonds of the sand.", 2, None),  # an orbital
        ("The drift covers 1 cm{2 5,6} of the channel.", 5, "The drift covers 1 cm2 5,6 of the channel."),
        ("The protein p21{Cip1} halts the drift of markers.", 1, None),  # in a raised name
        ("The drag grows as depth{0.7} in the channel.", 7, None),  # a raised decimal
        ("The drag grows as depth{2.3} in the channel.", 2, None),
        ("The drag grows as Re{1,5} in the channel.", 5, None),
        ("The drag was about 0:{7} in the channel.", 7, None),  # a decimal point read as a colon
        ("The markers drift in rivers.{2} The channels are shallow.", 2, "The markers drift in rivers.2"),
        ("The markers drifted in 2020.{2} The channels are shallow.", 2, "The markers drifted in 2020.2"),
        ("The markers of Moser et al.{2} drift in shallow channels.", 2, "The markers of Moser et al.2 drift in shallow channels."),
        ("Anna Keller{1} and Bert Lang{2}, University of the Channel.", 2, None),  # authors with their addresses
        ("AnnaKeller{1} & BertLang{2} of the University of Drift.", 2, None),
        ("The drift in the tools Ada{1}, Bob{2} and Cyd{3} was compared.", 2, "The drift in the tools Ada1, Bob2 and Cyd3 was compared."),
        ("Drift was estimated by drifting markers in the\r\nDOI: 10.1000/drift, Journal of Flow, volume 3\r\nof the river before{2}.", 2, None),
    ],
)
def test_a_superscript_cites_by_its_height_and_never_as_a_power_a_name_a_decimal_or_an_address(body: str, label: int, sentence: str | None) -> None:
    assert _raised_said(body, label) == sentence


@pytest.mark.parametrize(
    ("entries", "elsewhere", "cited"),
    [(8, "1,3-6", True), (8, "1,3-5", False), (7, "1,3-7", False), (20, "1,3-15", True), (20, "1,3-6", False)],
)
def test_superscripts_cite_only_in_a_work_where_they_cite_most_of_a_long_enough_list(entries: int, elsewhere: str, *, cited: bool) -> None:
    references = _listed(2, entries).replace("[9] ", "")  # a label the page's text has lost ends no list
    said = _raised_said("Drift was estimated long before{2}.", elsewhere=elsewhere, references=references)
    assert (said is not None) is cited


def test_two_digits_behind_one_letter_cite() -> None:
    assert _raised_said("The drift was modelled in R{12}.", 12, "1-11", references=_listed(12, 12)) == "The drift was modelled in R12."


def test_a_superscript_cites_a_label_in_round_brackets_and_none_without_the_heights() -> None:
    assert _raised_said("Drift was estimated long before{2}.", references=_listed(2, form="({})")) is not None
    assert _raised_said("Drift was estimated long before{2}.", heights=False) is None


def test_a_pdf_is_asked_only_where_glued_numbers_could_cite_and_brackets_cite_where_none_is_raised() -> None:
    asked: list[str] = []

    def raised(key: str) -> tuple[frozenset[int], ...]:
        asked.append(key)
        return (frozenset(), frozenset())

    for filler, expected in (("sand2.", []), ("sand1-8.", [CITING])):
        asked.clear()
        page = f"Text.\nOthers studied {filler}\nDrift was estimated before [2].\nReferences\n{_listed(2)}"
        (link,) = citations.match(_works(), {CITING: ("Survey of drifting markers", page)}, raised=raised).proven
        assert (asked, link.sentence) == (expected, (2, "Drift was estimated before [2]."))


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return a project of five works, one excluded: Adler cites Brandt in its PDF, whose page texts lie in the cache beside the project."""
    mounts = tmp_path / "mounts"
    mounts.write_text("rootfs / ext4 rw 0 0\n", encoding="utf-8")
    monkeypatch.setattr(common.locks, "MOUNTS", mounts)
    folder, records = tmp_path / "project", tmp_path / "project" / "records"
    for path in (records / "taxonomy", records / "works", records / "resources", paths.pdfs(folder), tmp_path / "cache" / "pages"):
        path.mkdir(parents=True)
    weights = dict.fromkeys(("cites", "compares", "uses", "extends", "hierarchy", "block", "describes", "refers"), 1)
    settings = {"schema_version": 3, "title": "Demo", "language": "de", "search_allowed": False, "edge_type_weights": weights}
    store.write_record(records / "project.yaml", schema.ProjectSettings.model_validate(settings))
    store.write_record(records / "exclusions.yaml", [schema.Exclusion(id="2012_Falk_Left_out", reason="off topic")])
    for name in ("guiding_questions", "topic_clusters", "method_groups", "building_blocks", "method_families", "aspects", "keywords"):
        (records / "taxonomy" / f"{name}.yaml").write_text("[]\n", encoding="utf-8")
    data = b"%PDF-1.4 invented"
    pages = ["Survey of drifting markers", f"Text.\nReferences\n{ENTRY}"]
    texts = evidence.text.PageTexts(hashlib.sha256(data).hexdigest(), tuple(pages), evidence.text.TEXT_LAYER, evidence.text._pages_sha256(pages))
    (tmp_path / "cache" / "pages" / f"{texts.sha256}.json").write_text(evidence.text._record(texts), encoding="utf-8")
    (paths.pdfs(folder) / f"{CITING}.pdf").write_bytes(data)
    for work in (
        _work(CITING, "Survey of drifting markers", "Ann Adler", 2022, openalex_id="W1", pdf={"name": f"{CITING}.pdf", "sha256": texts.sha256}),
        _work(CITED, TITLE, "Carl Brandt", 2015, openalex_id="W2"),
        _work("2011_Ernst_Channel_flow", "Channel flow at low speed", "Eva Ernst", 2011, openalex_id="W3"),
        _work("2012_Falk_Left_out", "Left out of the project", "Finn Falk", 2012, openalex_id="W4"),
        _work("2010_Gerber_Unknown_there", "Unknown there", "Gina Gerber", 2010, openalex_id="W5"),
    ):
        store.write_record(records / "works" / f"{work.key}.yaml", work)
    return folder


def _openalex(url: str) -> tuple[int, bytes]:
    """Answer the batch of the shown works: W1 names W2, W3, the excluded W4 and a foreign work, W2 names W3, W5 is not known."""
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
    assert query["filter"] == ["openalex:W5|W3|W2|W1"]
    references = {"W1": ["W2", "W3", "W4", "W9"], "W2": ["W3"], "W3": None}
    results = [
        {"id": f"https://openalex.org/{key}", "referenced_works": cited and [f"https://openalex.org/{name}" for name in cited]}
        for key, cited in references.items()
    ]
    return 200, json.dumps({"results": results}).encode()


def _works_on_disk(project: Path) -> Mapping[str, bytes]:
    return {path.name: path.read_bytes() for path in (project / "records" / "works").iterdir()}


def test_a_run_sets_openalex_beside_the_pdf_and_writes_an_update_file_that_store_verifies(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    before, cache = _works_on_disk(project), project.parent / "cache"
    links = citations.propose(project, cache, [], env={}, transport=_openalex)
    assert cli.main(["cite-links", "--project", str(project), "--cache", str(cache)]) == 0  # answered from the cache of the run before
    printed = capsys.readouterr().out
    assert "proposed: 1\n" in printed
    assert f"store --project {project} --cache {cache} {project / citations.UPDATE_FILE}\n" in printed
    assert _pairs(links.proven) == [(CITING, CITED)]
    assert links.confirmed == 1
    assert _pairs(links.openalex_only) == [(CITING, "2011_Ernst_Channel_flow")]
    assert _pairs(links.openalex_without_text) == [(CITED, "2011_Ernst_Channel_flow")]
    assert links.notes == ("2010_Gerber_Unknown_there: not answered by OpenAlex",)
    assert _works_on_disk(project) == before  # nothing is stored
    report = (project / citations.REPORT_FILE).read_text(encoding="utf-8")
    assert f"- {CITING} → {CITED}, page 2\n" in report
    data: Any = yaml.safe_load((project / citations.UPDATE_FILE).read_text(encoding="utf-8"))
    (entry,) = data["works"]
    (relation,) = entry["add_relations"]
    assert (entry["key"], relation["role"], relation["detail"], relation["place"]) == (CITING, "cites", "Zitiert Brandt (2015).", "References")
    assert update.store_files(project, cache, [project / citations.UPDATE_FILE], env={}, transport=_openalex).statuses == {"verified": 1}


def test_a_run_writes_the_quote_of_a_stored_citation_which_store_files_with_its_id_and_detail_kept(
    project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cache, path = project.parent / "cache", project / "records" / "works" / f"{CITING}.yaml"
    store.write_record(path, _citing(store.load_project(project).works[CITING], ("cites", CITED, "unverified")))
    before = _works_on_disk(project)
    citations.propose(project, cache, [], env={}, transport=_openalex)
    assert cli.main(["cite-links", "--project", str(project), "--cache", str(cache)]) == 0
    printed = capsys.readouterr().out
    assert "proposed: 0\n" in printed
    assert "stored citations proven: 1\n" in printed
    assert "literature-evidence-map store " in printed  # also without a new pair
    assert _works_on_disk(project) == before
    report = (project / citations.REPORT_FILE).read_text(encoding="utf-8")
    assert f"## Stored citations proven\n\n- {CITING} → {CITED}, page 2 (r1)\n" in report
    (entry,) = yaml.safe_load((project / citations.UPDATE_FILE).read_text(encoding="utf-8"))["works"]
    (change,) = entry.pop("update_relations")
    assert (entry, sorted(change)) == ({"key": CITING}, ["id", "page", "place", "quote"])
    assert update.store_files(project, cache, [project / citations.UPDATE_FILE], env={}, transport=_openalex).statuses == {"verified": 1}
    (relation,) = store.load_project(project).works[CITING].relations
    assert (relation.id, relation.detail, relation.citing.status, relation.citing.place) == ("r1", "d1", "verified", "References")
    links = citations.propose(project, cache, [], env={}, transport=_openalex)
    assert (links.proven, links.stored_proven, links.stored_open) == ((), (), ())  # a confirmed one is not matched again


def test_the_update_file_holds_the_new_and_the_stored_citations_of_a_work_in_one_entry() -> None:
    works = _works()
    links = citations.Links(
        proven=(citations.Link(CITING, CITED, 1, "q"), citations.Link(CITED, CITING, 1, "q")),
        open=(),
        stored_proven=(citations.Link(CITING, "other", 2, "p", relations=("r1", "r4")),),
    )
    entries = yaml.safe_load(citations.render_update(links, works, "en"))["works"]
    assert [(entry["key"], len(entry.get("add_relations", [])), len(entry.get("update_relations", []))) for entry in entries] == [
        (CITED, 1, 0),
        (CITING, 1, 2),
    ]


def test_the_citing_sentence_is_the_quote_the_entry_a_further_passage_and_store_verifies_both_beside_the_stored_ones(project: Path) -> None:
    cache, path = project.parent / "cache", project / "records" / "works" / f"{CITING}.yaml"
    said, own = "Drift was estimated by drifting markers [1].", "Another passage that a reader has chosen before."
    pages = ["Survey of drifting markers", f"{own}\n{said}\nReferences\n{ENTRY}"]
    work = store.load_project(project).works[CITING]
    assert work.metadata.pdf is not None
    texts = evidence.text.PageTexts(work.metadata.pdf.sha256, tuple(pages), evidence.text.TEXT_LAYER, evidence.text._pages_sha256(pages))
    (cache / "pages" / f"{texts.sha256}.json").write_text(evidence.text._record(texts), encoding="utf-8")
    citations.propose(project, cache, [], env={}, transport=_openalex)
    assert "- proposed with the citing sentence: 1\n" in (project / citations.REPORT_FILE).read_text(encoding="utf-8")
    (entry,) = yaml.safe_load((project / citations.UPDATE_FILE).read_text(encoding="utf-8"))["works"]
    (added,) = entry["add_relations"]
    assert (added["quote"], added["page"], [passage["place"] for passage in added["supporting"]]) == (said, 2, ["References"])

    (relation,) = _citing(work, ("cites", CITED, "unverified")).relations
    held = schema.Locator.model_validate(UNVERIFIED | {"quote": own, "page": 2, "place": "Sec. 1"})
    store.write_record(path, work.model_copy(update={"relations": [relation.model_copy(update={"supporting": [held]})]}))
    citations.propose(project, cache, [], env={}, transport=_openalex)
    assert update.store_files(project, cache, [project / citations.UPDATE_FILE], env={}, transport=_openalex).statuses == {"verified": 3}
    (relation,) = store.load_project(project).works[CITING].relations
    assert (relation.citing.quote, relation.citing.place) == (said, "page 2")
    assert [(passage.quote == own, passage.place) for passage in relation.supporting] == [(False, "References"), (True, "Sec. 1")]


def test_a_run_reads_the_heights_of_superscripts_from_the_citing_works_own_pdf(project: Path) -> None:
    said = f"Drift was estimated long before{_raise('2', 2.5, 4, 6)} by others."  # PDFium would part it from a full stop behind
    lines = ["Text.", f"Others studied sand{_raise('1,3-8', 2.5, 4, 6)}.", said, "References", *_listed(2).splitlines()]
    data = _pdf([[("F1", 6, 20, 280, "Survey of drifting markers")], [("F1", 6, 20, 270 - 15 * at, line) for at, line in enumerate(lines)]])
    (paths.pdfs(project) / f"{CITING}.pdf").write_bytes(data)
    pdf = {"name": f"{CITING}.pdf", "sha256": hashlib.sha256(data).hexdigest()}
    work = _work(CITING, "Survey of drifting markers", "Ann Adler", 2022, openalex_id="W1", pdf=pdf)
    store.write_record(project / "records" / "works" / f"{CITING}.yaml", work)
    (link,) = citations.propose(project, project.parent / "cache", [], env={}, transport=_openalex).proven
    assert link.sentence == (2, "Drift was estimated long before2 by others.")


def test_keys_limit_the_pairs_to_those_with_one_of_them_and_an_unknown_or_excluded_key_is_refused(project: Path) -> None:
    cache = project.parent / "cache"
    links = citations.propose(project, cache, ["2011_Ernst_Channel_flow"], env={}, transport=_openalex)
    assert (links.proven, len(links.openalex_only), len(links.openalex_without_text)) == ((), 1, 1)
    with pytest.raises(ValueError, match="no shown work of the project: 2012_Falk_Left_out, nowhere"):
        citations.propose(project, cache, [CITED, "2012_Falk_Left_out", "nowhere"], env={}, transport=_openalex)


def test_an_answer_without_a_results_list_ends_the_run_before_anything_is_written(project: Path) -> None:
    with pytest.raises(http.SourceError, match="without a results list"):
        citations.propose(project, project.parent / "cache", [], env={}, transport=lambda _: (200, b"{}"))
    assert not (project / citations.UPDATE_FILE).exists()
