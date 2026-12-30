"""Tests of the publication data lookup and the `bib-refresh` command, with a fake API and no network request.

Responsibilities:
  - Check each outcome of the lookup: Crossref alone, an agreeing OpenAlex supplement (also by the work title where
    Crossref has no container, its JATS markup cleaned), a supplement blocked by another venue or type, an OpenAlex
    answer for another DOI or id refused (no supplement beside Crossref, a failure without it), OpenAlex alone on a
    confirmed Crossref miss and for a work without DOI by its OpenAlex id, nothing on a miss of both, and a failed
    request that leaves a new work without publication data and with a warning
  - Check the refresh of a project: a changed value replaced and an added one, a work without id, a miss and a failed
    lookup kept byte for byte, fields corrected by hand kept beside renewed ones, a retry with the same cache that
    changes nothing, and the command's refusal on a project where the lock cannot exclude a writer
  - Check the split author names: a family name of two words found without case and accents, none for another count,
    another person, a part of a word, an organisation, a name without given part or a comma; filled by the refresh with
    the citation label that follows them, beside unchanged authors and key, and a stored split kept
  - Check the year of the printed issue: taken with its date for a journal article, new or refreshed (label included, key
    kept), and not for a conference paper or an issue of the same year
  - Check that the refresh gives a filed PDF the address of its arXiv stamp only where its source names none

Design principles:
  - The answers are small dictionaries by URL and the project is written by `write_record`, so no fixture file and no
    real content is versioned; the mount table is a file of the test

This module does NOT:
  - Test the providers' parsing (test_sources_openalex, test_sources_identify) or the enrichment inside `store` and
    `import` (test_project_update, test_sources_import)
"""

from pathlib import Path
from typing import Any

import pytest
from test_sources_identify import CROSSREF, OPENALEX, SETTINGS, TAXONOMY, FakeApi, _pdf, _work, oa_work

from literature_evidence_map import cli, common
from literature_evidence_map.project import project_bib_refresh as bib_refresh
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store
from literature_evidence_map.sources import sources_http as http
from literature_evidence_map.sources import sources_openalex as openalex
from literature_evidence_map.sources import sources_publication as publication

DOI = "10.1000/flow"
MESSAGE = {"DOI": DOI, "type": "journal-article", "title": ["Latent Flow"], "container-title": ["Journal of Flow"], "volume": "5"}
SOURCE = {"display_name": "Journal  of FLOW", "type": "journal", "host_organization_name": "Flow Press"}
BIBLIO = {"volume": "6", "issue": "2", "first_page": "1", "last_page": "9"}
CROSSREF_ONLY = schema.Publication(providers=["crossref"], type="journal-article", container="Journal of Flow", volume="5")


def _openalex(doi: str = DOI, **changes: object) -> dict[str, Any]:
    """Return the OpenAlex answer W2 of the DOI: an article in the journal of `SOURCE` with the numbering of `BIBLIO`."""
    return (
        oa_work(2, "Latent Flow", 2020)
        | {"doi": f"https://doi.org/{doi}", "type": "article", "primary_location": {"source": SOURCE}, "biblio": BIBLIO}
        | changes
    )


def _lookup(tmp_path: Path, answers: dict[str, tuple[int, Any]], doi: str | None = DOI, openalex_id: str | None = None) -> schema.Publication | None:
    (tmp_path / "cache").mkdir(parents=True, exist_ok=True)
    return publication.lookup(http.JsonClient(tmp_path / "cache", transport=FakeApi(answers)), doi, openalex_id)


@pytest.fixture(autouse=True)
def local_mounts(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Point the mount table at a file of the test naming the root as ext4, so the project lock is taken on any machine."""
    mounts = tmp_path / "mounts"
    mounts.write_text("rootfs / ext4 rw 0 0\n", encoding="utf-8")
    monkeypatch.setattr(common.locks, "MOUNTS", mounts)


def test_crossref_alone_gives_its_values_as_strings(tmp_path: Path) -> None:
    assert _lookup(tmp_path, {f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE})}) == CROSSREF_ONLY


def test_an_agreeing_openalex_answer_fills_only_the_fields_crossref_leaves_empty(tmp_path: Path) -> None:
    found = _lookup(tmp_path, {f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE}), f"{OPENALEX}/doi:{DOI}": (200, _openalex())})
    assert found == CROSSREF_ONLY.model_copy(
        update={"providers": ["crossref", "openalex"], "container_kind": "journal", "issue": "2", "pages": "1-9", "publisher": "Flow Press"}
    )


@pytest.mark.parametrize(
    "changes",
    [{"primary_location": {"source": SOURCE | {"display_name": "Journal of Haze"}}}, {"type": "book-chapter"}],
    ids=["other-venue", "other-type"],
)
def test_a_conflicting_openalex_answer_supplements_nothing(tmp_path: Path, changes: dict[str, Any]) -> None:
    assert (
        _lookup(tmp_path, {f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE}), f"{OPENALEX}/doi:{DOI}": (200, _openalex(**changes))}) == CROSSREF_ONLY
    )


def test_without_a_crossref_container_a_marked_up_crossref_title_agrees_with_the_plain_openalex_one(tmp_path: Path) -> None:
    message = {name: value for name, value in MESSAGE.items() if name != "container-title"}
    message["title"] = ["Latent <jats:italic>Flow</jats:italic>"]
    found = _lookup(tmp_path, {f"{CROSSREF}/{DOI}": (200, {"message": message}), f"{OPENALEX}/doi:{DOI}": (200, _openalex())})
    assert found is not None
    assert (found.providers, found.container, found.volume, found.issue) == (["crossref", "openalex"], "Journal  of FLOW", "5", "2")


def test_an_openalex_answer_for_another_doi_or_id_is_refused(tmp_path: Path) -> None:
    alias = {f"{OPENALEX}/doi:{DOI}": (200, _openalex("10.1000/preprint"))}
    assert _lookup(tmp_path / "alias", {f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE})} | alias) == CROSSREF_ONLY
    both = {f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE}), f"{OPENALEX}/doi:{DOI}": (200, _openalex())}
    assert _lookup(tmp_path / "other-id", both, openalex_id="W9") == CROSSREF_ONLY
    with pytest.raises(http.SourceError, match="another identity"):  # OpenAlex alone, but for another DOI: no miss
        _lookup(tmp_path / "alias-alone", alias)


def test_openalex_alone_supplies_the_data_on_a_crossref_miss_and_for_a_work_without_doi(tmp_path: Path) -> None:
    alone = schema.Publication(
        providers=["openalex"],
        type="article",
        container="Journal  of FLOW",
        container_kind="journal",
        volume="6",
        issue="2",
        pages="1-9",
        publisher="Flow Press",
    )
    assert _lookup(tmp_path / "miss", {f"{OPENALEX}/doi:{DOI}": (200, _openalex())}) == alone
    assert _lookup(tmp_path / "id", {f"{OPENALEX}/W2": (200, _openalex())}, doi=None, openalex_id="W2") == alone
    assert _lookup(tmp_path / "none", {}) is None


def test_a_failed_request_leaves_a_new_work_without_publication_data_and_warns(tmp_path: Path) -> None:
    def failing(url: str) -> tuple[int, bytes]:
        raise TimeoutError(url)

    found = openalex.SourceWork("openalex", "W2", DOI, "Latent Flow", (), 2020, None, None, (), type="article")
    data, warning = publication.enrich(http.JsonClient(tmp_path, transport=failing), found, {"title": "Latent Flow", "year": 2020})
    assert data == {"title": "Latent Flow", "year": 2020, "publication": None}
    assert warning.startswith("no publication data, the lookup failed: ")
    assert "TimeoutError" in warning


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ({"published-print": {"date-parts": [[2021, 3]]}}, (2021, "2021-03")),
        ({"published-print": {"date-parts": [[2020, 11]]}}, (2020, "2020-06-01")),
        ({"published-print": {"date-parts": [[2021, 3]]}, "type": "proceedings-article"}, (2020, "2020-06-01")),
        ({}, (2020, "2020-06-01")),
    ],
    ids=["later-issue", "same-year", "conference", "online-only"],
)
def test_a_new_journal_article_takes_the_year_and_date_of_its_printed_issue(
    tmp_path: Path, answer: dict[str, Any], expected: tuple[int, str]
) -> None:
    client = http.JsonClient(tmp_path, transport=FakeApi({f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE | answer})}))
    found = openalex.SourceWork("openalex", "W2", DOI, "Latent Flow", (), 2020, "2020-06-01", None, (), type="article")
    data, _ = publication.enrich(client, found, {"title": "Latent Flow", "year": 2020, "publication_date": "2020-06-01"})
    assert (data["year"], data["publication_date"]) == expected


@pytest.mark.parametrize(
    ("authors", "registered", "expected"),
    [
        (["Jo Van Alpha", "J. MÜLLER-Lee"], [("Jo", "Van  Alpha"), ("Jana", "Muller Lee")], [("Van Alpha", "Jo"), ("MÜLLER-Lee", "J.")]),
        (["Ann Kim"], [("Ann", "Kim"), ("Jo", "Lee")], []),
        (["Ann Kim", "Jo Lee"], [("Ann", "Kim"), ("Bo", "Park")], []),
        (["Ann Kim", "Jian Tran"], [("Ann", "Kim"), ("Ji", "An")], []),
        (["Ann Kim", "Flow Data Group"], [("Ann", "Kim"), (None, None)], []),
        (["Ann Kim", "Wei Zhang"], [("Ann", "Kim"), (None, "Wei Zhang")], []),
        (["Ann Kim", "Plato"], [("Ann", "Kim"), (None, "Plato")], [("Kim", "Ann"), ("Plato", None)]),
        (["Ann Kim, Jr."], [("Ann", "Kim, Jr.")], []),
    ],
    ids=["two-words", "another-count", "another-person", "part-of-a-word", "organisation", "no-given-part", "one-word", "comma"],
)
def test_authors_are_split_only_where_crossrefs_family_names_fit_every_one(
    tmp_path: Path, authors: list[str], registered: list[tuple[str | None, str | None]], expected: list[tuple[str, str | None]]
) -> None:
    entries = [{"given": given, "family": family} if family else {"name": "Flow Data Group"} for given, family in registered]
    client = http.JsonClient(tmp_path, transport=FakeApi({f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE | {"author": entries}})}))
    names = publication.author_names(client, DOI, authors)
    assert [(name.family, name.given) for name in names] == expected


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """Return a project of four works: stale data under DOI `DOI`, an unknown DOI, a failing DOI, and none of either id."""
    folder = tmp_path / "project"
    for name in ("taxonomy", "works", "resources"):
        (folder / "records" / name).mkdir(parents=True)
    (tmp_path / "cache").mkdir()
    common.paths.shared(folder).mkdir()
    store.write_record(folder / "records" / "project.yaml", schema.ProjectSettings.model_validate(SETTINGS))
    store.write_record(folder / "records" / "exclusions.yaml", [])
    for name in TAXONOMY:
        (folder / "records" / "taxonomy" / f"{name}.yaml").write_text("[]\n", encoding="utf-8")
    stale = _work("2020_Alpha_Flow", "Latent Flow", doi=DOI)
    stale["metadata"]["publication"] = CROSSREF_ONLY.model_dump(mode="json") | {"volume": "4"}
    works = [stale, _work("2021_Beta_Unknown", "Unknown", doi="10.1000/unknown"), _work("2022_Gamma_Down", "Down", doi="10.1000/down")]
    for work in [*works, _work("2023_Delta_Plain", "Plain")]:
        store.write_record(folder / "records" / "works" / f"{work['key']}.yaml", schema.Work.model_validate(work))
    return folder


def test_a_refresh_replaces_changed_data_keeps_what_it_cannot_look_up_and_changes_nothing_on_a_retry(project: Path) -> None:
    api = FakeApi({f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE}), f"{CROSSREF}/10.1000/down": (403, "forbidden")})
    works = project / "records" / "works"
    kept = {name: (works / f"{name}.yaml").read_bytes() for name in ("2021_Beta_Unknown", "2022_Gamma_Down", "2023_Delta_Plain")}
    lines = bib_refresh.refresh(project, project.parent / "cache", env={}, transport=api)
    assert lines[:2] == ("2020_Alpha_Flow: replaced", "2021_Beta_Unknown: not found")
    assert lines[2].startswith("2022_Gamma_Down: lookup failed: ")
    assert "HTTP 403" in lines[2]
    assert lines[3] == "2023_Delta_Plain: no DOI or OpenAlex id"
    assert store.load_project(project).works["2020_Alpha_Flow"].metadata.publication == CROSSREF_ONLY
    assert {name: (works / f"{name}.yaml").read_bytes() for name in kept} == kept
    written = (works / "2020_Alpha_Flow.yaml").read_bytes()
    assert bib_refresh.refresh(project, project.parent / "cache", env={}, transport=api)[0] == "2020_Alpha_Flow: unchanged"
    assert (works / "2020_Alpha_Flow.yaml").read_bytes() == written


def test_a_refresh_keeps_the_fields_corrected_by_hand_and_renews_the_others(project: Path) -> None:
    path = project / "records" / "works" / "2020_Alpha_Flow.yaml"
    stored = store.load_project(project).works["2020_Alpha_Flow"]
    by_hand = {"type": "dissertation", "container": None, "corrected": ["type", "container"]}
    held = schema.Publication.model_validate(CROSSREF_ONLY.model_dump() | by_hand | {"volume": "4"})
    store.write_record(path, stored.model_copy(update={"metadata": stored.metadata.model_copy(update={"publication": held})}))
    api = FakeApi({f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE})})
    outcomes = [bib_refresh.refresh(project, project.parent / "cache", env={}, transport=api)[0] for _ in range(2)]
    assert outcomes == ["2020_Alpha_Flow: replaced", "2020_Alpha_Flow: unchanged"]
    renewed = store.load_project(project).works["2020_Alpha_Flow"].metadata.publication
    assert renewed == held.model_copy(update={"volume": CROSSREF_ONLY.volume})


def test_a_refresh_fills_missing_author_names_and_the_label_from_them_and_never_replaces_stored_ones(project: Path) -> None:
    path = project / "records" / "works" / "2020_Alpha_Flow.yaml"
    stored = store.load_project(project).works["2020_Alpha_Flow"]
    metadata = stored.metadata.model_copy(update={"authors": ["Jo Van Alpha"], "citation_label": "Alpha (2020a)", "publication": CROSSREF_ONLY})
    before = stored.model_copy(update={"metadata": metadata})
    store.write_record(path, before)
    api = FakeApi({f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE | {"author": [{"given": "Jo", "family": "Van Alpha"}]}})})
    assert bib_refresh.refresh(project, project.parent / "cache", env={}, transport=api)[0] == (
        "2020_Alpha_Flow: unchanged, author names added, label corrected"
    )
    names = [schema.AuthorName(family="Van Alpha", given="Jo")]
    filled = metadata.model_copy(update={"author_names": names, "citation_label": "Van Alpha (2020a)"})
    assert store.load_project(project).works["2020_Alpha_Flow"] == before.model_copy(update={"metadata": filled})
    own = metadata.model_copy(update={"author_names": [schema.AuthorName(family="Alpha", given="Jo Van")]})  # another split, set before
    store.write_record(path, before.model_copy(update={"metadata": own}))
    written = path.read_bytes()
    assert bib_refresh.refresh(project, project.parent / "cache", env={}, transport=api)[0] == "2020_Alpha_Flow: unchanged"
    assert path.read_bytes() == written


def test_a_refresh_gives_the_year_of_the_printed_issue_to_record_and_label_and_keeps_the_key(project: Path) -> None:
    path = project / "records" / "works" / "2020_Alpha_Flow.yaml"
    stored = store.load_project(project).works["2020_Alpha_Flow"]
    before = stored.model_copy(
        update={"metadata": stored.metadata.model_copy(update={"citation_label": "Alpha (2020a)", "year": 2020, "publication": CROSSREF_ONLY})}
    )
    store.write_record(path, before)
    api = FakeApi({f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE | {"published-print": {"date-parts": [[2021]]}}})})
    assert bib_refresh.refresh(project, project.parent / "cache", env={}, transport=api)[0] == (
        "2020_Alpha_Flow: unchanged, year of its issue, label corrected"
    )
    dated = before.metadata.model_copy(update={"year": 2021, "publication_date": None, "citation_label": "Alpha (2021a)"})
    assert store.load_project(project).works["2020_Alpha_Flow"] == before.model_copy(update={"metadata": dated})


def test_a_refresh_gives_a_filed_pdf_without_an_address_that_of_its_arxiv_stamp_and_keeps_every_other_source(project: Path) -> None:
    stamped, plain, fetched = "2020_Alpha_Flow", "2021_Beta_Unknown", "2023_Delta_Plain"
    texts = {stamped: "Latent Flow\narXiv:2101.00001v2", plain: "Beta", fetched: "Delta\narXiv:2101.00003v1"}
    sources = {stamped: "alpha.pdf", plain: "beta.pdf", fetched: "https://example.org/delta.pdf"}
    works = store.load_project(project).works
    for key, text in texts.items():
        file = common.paths.pdfs(project) / f"{key}.pdf"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(_pdf([text]))
        pdf = schema.PdfFile(name=file.name, source=sources[key])
        metadata = works[key].metadata.model_copy(update={"pdf": pdf})
        store.write_record(project / "records" / "works" / f"{key}.yaml", works[key].model_copy(update={"metadata": metadata}))
    api = FakeApi({f"{CROSSREF}/{DOI}": (200, {"message": MESSAGE})})
    lines = bib_refresh.refresh(project, project.parent / "cache", env={}, transport=api)
    assert [line.endswith(", PDF from arXiv") for line in lines] == [True, False, False, False]
    found = {key: work.metadata.pdf.source for key, work in store.load_project(project).works.items() if work.metadata.pdf}
    assert found == sources | {stamped: "https://arxiv.org/abs/2101.00001v2"}


def test_the_command_refuses_a_project_where_the_lock_cannot_exclude_a_writer(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    common.locks.MOUNTS.write_text("server:/export / nfs4 rw 0 0\n", encoding="utf-8")
    before = {path: path.read_bytes() for path in (project / "records" / "works").iterdir()}
    with pytest.raises(SystemExit) as refused:
        cli.main(["bib-refresh", "--project", str(project), "--cache", str(project.parent / "cache")])
    assert refused.value.code == 1
    assert "bib-refresh failed: " in capsys.readouterr().err
    assert {path: path.read_bytes() for path in (project / "records" / "works").iterdir()} == before
