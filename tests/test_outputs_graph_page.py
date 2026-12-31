"""Tests of the offline literature-network page fed by the projection and the geometry.

Responsibilities:
  - Render: byte-identical builds, diagnostics, the hostile title kept inside its JSON string, a relative PDF folder
    with a space encoded, and the refusals of a foreign geometry and of a PDF base that is no relative folder path
  - In Chromium on a file URL: the overview drawn from the build-time routes without a diagnosed self-citation, one
    node per block id, cluster names at 11.7 px below a map scale of 0.78 (overview and radial view) and inside the
    fitted map once the start-up has settled; on five regions, names placed in the browser clear of each other below a
    map width of 740 px and at their geometry caption boxes above; one outline path per region inside the fitted view,
    sub-theme outlines hidden there and drawn after zooming in, a name with room centred just above its anchor; the
    further themes and sub-themes of a selected work, block or question named below the map and lit on it at the fitted
    view, lit under the pointer already, gone with the selection and in the radial view; a theme or sub-theme chosen by its
    name, in the ribbon or below the map, with its own and its further works lit and listed until Escape; sub-theme
    names that never cover each other or a taken box, lit ones first, shortened or left out without room, inside a narrow
    map; one radial work ring per tier group with works (core and
    other works without tiers); every filter, question, view and search result working on a growing project
    with unused terms, blocks, questions, groups, clusters and tiers, on one without works and on one whose blocks have
    no assignments; a project that chose the tier colouring starting in it as after a click on
    the tier switch; the legend and its help naming the project's own tiers; a legend of one height in
    both colourings; the entry of the works without a tier; the pale
    disc, legend entry and filter of a work without a PDF; filter menus offering only what the works have; a keyword
    group with a menu of its own (any ticked term, every menu, counts, reset, chip, a term of two groups, a name with
    markup as text); the switch «any / all» of every filter menu with its start, numbers, result, reset, keyboard and
    empty-result note, and none in a menu with one entry; the methods menu
    naming each code; the question picker and the search hint only for the kinds the project has; «Gesamtnetz»
    putting dragged nodes back in both maps, where a drag moves the map and only the selected node by itself, whose own
    edges alone take new routes; every arrow head just outside the drawn shape of its target at three scales;
    «Nur Nachbarn» opening the compact view, also of an unused block, which «Kompakt» leaves; the matrix filter offering
    single codes only and finding a combined cell by each of them; a matrix code with a colour
    drawn in it on a work's matrix card in each theme and one without a colour not; one menu and one card block per matrix with a cell,
    a code of two matrices with the meaning, colour and legend of its own; a rating the code could not confirm marked on
    the card, an item that needs no quote without a badge and in no count, an open rating
    on the card alone; a pair of works named in the details by
    the role the map draws, its other roles with their quotes; a tier key
    kept inside its attribute; links only to http(s) or relative targets; a selected work's sub-theme in the cluster
    context box and its PDF link through its folder below `pdfs/`; the status, locators and text of every
    evidence item with exact counts, in groups closed at first that name their worst status; an item's first passage
    and every line without its quote shown, the others once each behind a fold; the four «Prüfstatus»
    choices, also under a legend preview; a hostile title shown as text; no Architektur tab without an extension; with
    one (the test-owned architecture on an English project at 1440 px) the tab drawing every module, a stage fading in
    the lane diagram what it lacks and marking what it adds, a selected module showing its work, the dark theme
    repainting the diagram and its key ribbon, a project-defined signal family drawn in its light and its dark colour (an
    arrow and a lane element marked with it),
    English control labels and badges, and a toolbar menu opening over the stage controls; a route label in the family
    of its own route beside an unlabelled route of another family between the same sections, both in lines of their own,
    as the arrows into one block; the legend of that tab
    lifting the paths of a family and the relations of a type, the templates of a block and its variants shown first, a
    symbol per family in every section, the map's commands gone and each part folding at its heading; the dark start
    of a dark build under a light system setting and the toggle to light, the light start of a light build under a dark
    system setting and a stored choice winning over it; an English project without German interface words; the short
    answers in the start panel and in their question's panel, their texts as text, with a button to each work and none
    of this without answers, and the PDF link of a work that holds the preprint naming it
  - The search ranking a title before every other hit and an implementation without an assignment opening its work; the
    question menu with descriptions; a card naming its links by kind and showing an address once, a refused link
    counting nowhere; the table of the most used works (counts by strongest role, shared authors, sorting, selection,
    cluster and filter), a row unfolding to the connections it counts; the outline from the questions to the works,
    also in the boxes of a question and a group, a block's works unfolding to their passages under a text that stays
    in place, ways to one group joined, lists of works in even columns; the author groups behind a work's foreign users;
    discs growing with incoming relations and the second tier's ring in whole dashes; the works' names with author and
    year in both map views, for nine of ten or none, and those of the other lit nodes, none covering a disc, a theme name
    or another; Escape closing an open menu before it clears the search; a long label or code of a rating inside its cell on a phone
  - Every browser test asserts on close that the page raised no error and requested nothing but itself

Design principles:
  - The projection is the shared fixture project (`graph_project`) with a self-citation, a
    further passage, a second block of the same name, a quoted tier key, hostile links and statuses set directly,
    so every branch is present on one page; its geometry is computed once
  - Expectations are derived from the fixture's evidence, so the counts and dimmed sets are exact
  - One Chromium per module and a fresh context per test; skipped with the launch error when Chromium cannot start

This module does NOT:
  - Test the adapter's shapes (test_outputs_graph_payloads) or read a real project
"""

import dataclasses
import os
from collections import Counter, defaultdict
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

import graph_project as shared
import pytest
import test_project_architecture as architecture

from literature_evidence_map.outputs import outputs_graph_data as graph_data
from literature_evidence_map.outputs import outputs_graph_layout as graph_layout
from literature_evidence_map.outputs import outputs_graph_page as graph_page
from literature_evidence_map.project import project_architecture
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page

_PLAYWRIGHT_BROWSERS = Path(__file__).resolve().parents[2] / "runtime" / "playwright"
HOSTILE = '</script><!-- <img src=x onerror="window.__xss=1"> & <b>bold</b>\u2028end'
HUB = shared.KEYS[0]
TIER = 'Lead "review"'
FOLDER = "01_Topic"  # the folder below `pdfs/` of every PDF on the shared page
SUBTHEME = "Guided sampling"  # the hub's sub-theme on the shared page
_STATUSES: dict[str, graph_data.Status] = {  # the hub's items: one per status
    "implementations[B1]": "verified",
    "relations[r2]": "unverified",
    "relations[r1]": "missing",
}
_CHOICES = ("all", "verified", "unverified", "missing")
_THEME_KEY = "literature-network.color-theme"  # where the page stores the viewer's theme choice (outputs_graph_page.html)
_SETTLED_NAMES = """async () => {
  for (let i = 0; i < 10; i++) await new Promise(done => requestAnimationFrame(done));  // the start-up resizes take frames
  const frame = document.querySelector('#network').getBoundingClientRect();
  return {scale: physicalScale(), names: [...document.querySelectorAll('#clusterBands text')].map(t => { const b = t.getBoundingClientRect();
    return {name: t.textContent, px: Math.round(Number(t.getAttribute('font-size')) * t.getScreenCTM().a * 100) / 100,
            inside: b.left >= frame.left - .5 && b.right <= frame.right + .5 && b.top >= frame.top - .5 && b.bottom <= frame.bottom + .5,
    box: [b.left, b.top, b.right, b.bottom], geometry: t.classList.contains('geometryCaption'),
    bbox: (({x, y, width, height}) => [x, y, x + width, y + height])(t.getBBox())}; })}; }"""
# Clicks «Nur Nachbarn», then waits until the compact view stands and its viewBox has not changed for five frames. The
# compact view's wedges join their strokes round, the overview's outlines do not.
_WEDGE = "#clusterBands [data-region] > path[stroke-linejoin]"
_COMPACT = """async () => {
  const on = () => S.localMode && S.localCompact && document.querySelector('#clusterBands [data-region] > path[stroke-linejoin]') !== null
    && document.querySelector('#clusterBands [data-region] > path:not([stroke-linejoin])') === null;
  const start = performance.now();
  document.querySelector('#localMode').click();
  let state = '', still = 0, last = start;
  for (let frame = 0; frame < 600 && still < 5; frame++) {  // the frame budget bounds a hang, not the settle time
    await new Promise(done => requestAnimationFrame(done));
    const now = on() + svg.getAttribute('viewBox');
    if (now !== state) { state = now; still = 0; last = performance.now(); } else if (on()) still++;
  }
  return {on: on(), stable: still >= 5, settled: Math.round(last - start)}; }"""
# Ticks the second code of the first combined matrix cell in the matrix filter; returns the filter's
# codes, that cell, whether its work stays in the scene and whether each work without that code does.
_PICK_PART_OF_COMBINED = """() => {
  const [paper, column] = D.papers.flatMap(p => Object.entries(p.matrix).filter(([, c]) => c.includes('+')).map(([k]) => [p, k]))[0];
  const code = paper.matrix[column].split('+')[1];
  const input = document.querySelector(`.matrixChoices input[data-matrix-column="${column}"][value="${code}"]`);
  input.checked = true;
  input.dispatchEvent(new Event('change', {bubbles: true}));
  const codes = [...new Set([...document.querySelectorAll('.matrixChoices input')].map(i => i.value))];
  const others = D.papers.filter(p => !p.matrix[column].split('+').includes(code)).map(p => scene.idSet.has(p.id));
  return {codes, cell: paper.matrix[column], shown: scene.idSet.has(paper.id), others}; }"""
_REGIONS = ("Diffusion image generators", "Guided sampling and evaluation", "Latent diffusion", "Inpainting models", "Validation data")
_GERMAN = (  # interface words of the German page that an English page must not show
    *("Arbeit", "Leitfrage", "Baustein", "Methodengruppe", "Ressource", "Verbindung", "Knoten", "Themencluster", "Wissensgraph"),
    *("Ohne PDF", "Füllung", "Verfügbarkeit", "Stufe", "Rand", "Kreis", "Thema", "Gezählt", "bauen", "eigene", "gemeinsam"),
    *("Prüfstatus", "geprüft", "fehlt", "Zitat", "Ohne Zuordnung", "einblenden", "Schlagw", "Einpassen", "Gesamtnetz", "Zuordnung"),
    *("Gehört", "Gliederung", "weitere", "genügt", "nötig", "Häkchen", "beantwortet", "Fassung"),
)


def _project() -> store.Project:
    """Return the shared fixture with a self-citation and a further passage of the hub, and a twin of A001."""
    project = shared.project()
    hub = project.works[HUB]
    loop = schema.Relation(id="r6", role="cites", target=HUB, detail="cites itself", citing=shared.locator("verified"))
    further = schema.Locator(page=4, place="Fig. 3", quote="a further quote", status="needs_review", source=shared.locator().source)
    idea = hub.implementations[0]
    idea = idea.model_copy(update={"how": idea.how.model_copy(update={"supporting": [further]})})
    hub = hub.model_copy(update={"relations": [*hub.relations, loop], "implementations": [idea]})
    twin = schema.BuildingBlock(id="A999", name="Block", description="Twin")
    taxonomy = dataclasses.replace(project.taxonomy, building_blocks=(*project.taxonomy.building_blocks, twin))
    return store.Project(project.settings, taxonomy, {**project.works, HUB: hub}, project.resources)


def _graph() -> graph_data.GraphData:
    graph = graph_data.project_graph(_project())
    code = (graph_data.LinkView("Code", "https://example.org/code", None), graph_data.LinkView("Mirror", "//example.org/code", None))
    links = (graph_data.LinkView("Manual", "//example.org/manual", None), graph_data.LinkView("File", "data/file%20a.csv", None))
    nodes = []
    for node in graph.nodes:
        if node.work is not None and node.id == HUB:
            weights = (graph_data.LinkView("Weights", "/etc/weights", None),)
            facts = dataclasses.replace(node.work, title=HOSTILE, tier=TIER, code=code, weights=weights)
            node = dataclasses.replace(node, label=HOSTILE, work=facts, subtheme=SUBTHEME, subtheme_key="c1a")  # noqa: PLW2901 - the replaced hub
        elif node.resource is not None:
            node = dataclasses.replace(node, resource=dataclasses.replace(node.resource, links=links))  # noqa: PLW2901 - its links
        nodes.append(node)
    evidence = tuple(
        dataclasses.replace(item, status=_STATUSES.get(item.path, item.status)) if item.owner == HUB else item for item in graph.evidence
    )
    vocabulary = dataclasses.replace(graph.vocabulary, tiers=((TIER, "Lead", True),))
    return dataclasses.replace(graph, title=HOSTILE, nodes=tuple(nodes), evidence=evidence, vocabulary=vocabulary)


def _pdf_paths(graph: graph_data.GraphData, folder: str = "") -> dict[str, str]:
    """Return each work's PDF path below `pdfs/` in `folder` (directly in `pdfs/` without one)."""
    return {node.work.pdf: f"{folder}/{node.work.pdf}".lstrip("/") for node in graph.nodes if node.work is not None and node.work.pdf}


def _fits(choice: str, statuses: set[str]) -> bool:
    """Whether a node with these item statuses matches a «Prüfstatus» choice (none matches any status but «alle»)."""
    if choice == "all":
        return True
    if choice == "verified":
        return bool(statuses) and statuses <= {"verified"}
    return choice in statuses


def _write_page(graph: graph_data.GraphData, path: Path, *, dark: bool = True, unfiled: tuple[str, ...] = ()) -> Path:
    """Write the page of a projection with its computed geometry to `path` and return the path; an `unfiled` PDF has no file."""
    paths = {name: file for name, file in _pdf_paths(graph).items() if name not in unfiled}
    page = graph_page.render_page(graph, graph_layout.compute_overview(graph), pdf_base="pdfs/", pdf_paths=paths, dark=dark)
    path.write_text(page.html, encoding="utf-8")
    return path


_TOPICS = schema.KeywordGroup(group="Topics", terms=["cloud"])


def _network(
    works: dict[str, dict[str, Any]], resources: tuple[schema.Resource, ...] = (), keywords: tuple[schema.KeywordGroup, ...] = (_TOPICS,)
) -> graph_data.GraphData:
    """Return a project of invented works by title: `year`, `authors`, `cluster`, `keywords`, matrix `cells`, `relations` as (role, title) pairs."""
    project, records = shared.project(), {}
    model = project.works[shared.KEYS[1]]
    for i, (title, facts) in enumerate(works.items()):
        year = facts.get("year", 2020)
        metadata = {"title": title, "citation_label": f"Cite{i} ({year})", "year": year, "authors": facts.get("authors", [])}
        relations = [
            schema.Relation(id=f"r{n}", role=role, target=target, detail="d", citing=shared.locator("verified"))
            for n, (role, target) in enumerate(facts.get("relations", []), 1)
        ]
        changes = {
            "metadata": model.metadata.model_copy(update=metadata),
            "classification": model.classification.model_copy(update={"cluster": facts.get("cluster", "c1")}),
            "display": schema.Display(title=title, keywords=facts.get("keywords", [])),
            "relations": relations,
            "matrix": schema.WorkMatrix(cells=facts["cells"]) if "cells" in facts else model.matrix,
        }
        records[title] = model.model_copy(update={"key": title, "legacy_id": f"P{i}"} | changes)
    clusters = (*project.taxonomy.topic_clusters, schema.TopicCluster(key="c2", label="Other cluster", short="O"))
    taxonomy = dataclasses.replace(project.taxonomy, topic_clusters=clusters, keywords=keywords)
    return graph_data.project_graph(store.Project(project.settings, taxonomy, records, {item.key: item for item in resources}))


def _five_regions() -> graph_data.GraphData:
    """Return the shared fixture spread over five named clusters: its two works in the first, two copies of the second in each other."""
    project = shared.project()
    clusters = tuple(schema.TopicCluster(key=f"c{i}", label=label, short=f"C{i}") for i, label in enumerate(_REGIONS, 1))
    second, works = project.works[shared.KEYS[1]], dict(project.works)
    for i, name in enumerate(("Gamma", "Delta", "Epsilon", "Zeta", "Eta", "Theta", "Iota", "Kappa")):
        classification = second.classification.model_copy(update={"cluster": f"c{i // 2 + 2}"})
        key = f"20{22 + i}_{name}_Copy"
        works[key] = second.model_copy(update={"key": key, "legacy_id": f"P{i + 3}", "classification": classification})
    taxonomy = dataclasses.replace(project.taxonomy, topic_clusters=clusters)
    return graph_data.project_graph(store.Project(project.settings, taxonomy, works, project.resources))


def _tiered(tiers: tuple[str, ...], language: schema.Language = "de") -> graph_data.GraphData:
    """Return the shared fixture whose project defines `tiers`; its two works take the first two of them, the first is core."""
    graph = graph_data.project_graph(shared.project(language))
    works: dict[str, str] = dict(zip(shared.KEYS, tiers, strict=False))
    nodes = tuple(
        dataclasses.replace(node, work=dataclasses.replace(node.work, tier=works.get(node.id), core=node.id == shared.KEYS[0]))
        if node.work is not None
        else node
        for node in graph.nodes
    )
    vocabulary = dataclasses.replace(graph.vocabulary, tiers=tuple((tier, f"Tier {tier}", i == 0) for i, tier in enumerate(tiers)))
    return dataclasses.replace(graph, nodes=nodes, vocabulary=vocabulary)


_GAPS = ("unused parts", "no works", "no assignments")


def _incomplete(gap: str, language: schema.Language = "de", *, special: bool = False) -> graph_data.GraphData:
    """Return the shared fixture as a growing project: a used and an unused term, block, question, method group, cluster and tier.

    «no works» leaves the taxonomy alone, «no assignments» the works with one block that a `uses_block` relation reaches;
    `special` makes the unused block a special case of the used one.
    """
    project = shared.project(language)
    blocks = [("A002", "Unused member"), ("A003", "Loose block")]
    cases = [schema.HierarchyChild(child="A002", detail="Narrower")] if special else []
    (used,) = project.taxonomy.building_blocks
    taxonomy = dataclasses.replace(
        project.taxonomy,
        guiding_questions=(*project.taxonomy.guiding_questions, schema.GuidingQuestion(id="T2", name="Open", task="Other", description="Open text")),
        topic_clusters=(*project.taxonomy.topic_clusters, schema.TopicCluster(key="c2", label="Empty cluster", short="E")),
        method_groups=(
            schema.MethodGroup(id="M1", name="Group", description="Group text", guides=["T1"], members=["A001", "A002"]),
            schema.MethodGroup(id="M2", name="Empty group", description="No work yet", guides=["T2"]),
        ),
        building_blocks=(
            used.model_copy(update={"hierarchy": cases}),
            *(schema.BuildingBlock(id=key, name=name, description=name) for key, name in blocks),
        ),
        method_families=(schema.CodeLabel(code="DM", label="Diffusion"),),
        keywords=(schema.KeywordGroup(group="Topics", terms=["sampling", "unused"]), schema.KeywordGroup(group="Later", terms=["nothing"])),
    )
    tiers = [schema.Tier(key=key, label=f"Tier {key}", description="d", core=key == "K1") for key in ("K1", "K2")]
    hub, second = project.works.values()
    classification = hub.classification.model_copy(update={"tier": "K1", "method_tags": ["DM"]})
    hub = hub.model_copy(update={"classification": classification})
    if gap == "no assignments":
        hub = hub.model_copy(update={"implementations": [hub.implementations[0].model_copy(update={"assignments": []})]})
    else:  # only here does a work carry a term
        hub = hub.model_copy(update={"display": hub.display.model_copy(update={"keywords": ["sampling"]})})
    settings = project.settings.model_copy(update={"tiers": tiers})
    works, resources = ({}, {}) if gap == "no works" else ({work.key: work for work in (hub, second)}, project.resources)
    return graph_data.project_graph(store.Project(settings, taxonomy, works, resources))


@pytest.fixture(scope="module")
def built() -> tuple[graph_data.GraphData, graph_layout.OverviewGeometry, graph_page.Page]:
    graph = _graph()
    geometry = graph_layout.compute_overview(graph)
    return graph, geometry, graph_page.render_page(graph, geometry, pdf_base="pdfs/", pdf_paths=_pdf_paths(graph, FOLDER), dark=True)


@pytest.fixture(scope="module")
def page_file(built: tuple[Any, Any, graph_page.Page], tmp_path_factory: pytest.TempPathFactory) -> Path:
    path = tmp_path_factory.mktemp("page") / "graph.html"
    path.write_text(built[2].html, encoding="utf-8")
    return path


@pytest.fixture(scope="module")
def browser() -> Iterator["Browser"]:
    """One Chromium for the module from the project's browser folder; skip when it cannot be launched."""
    with pytest.MonkeyPatch.context() as patch:
        if "PLAYWRIGHT_BROWSERS_PATH" not in os.environ and _PLAYWRIGHT_BROWSERS.is_dir():
            patch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(_PLAYWRIGHT_BROWSERS))
        sync_api = pytest.importorskip("playwright.sync_api")
        with sync_api.sync_playwright() as playwright:
            try:
                chromium = playwright.chromium.launch()
            except sync_api.Error as error:
                pytest.skip(f"Chromium cannot be launched: {error}")
            yield chromium
            chromium.close()


class _Tab:
    """A loaded page in a fresh context with the page errors and every requested URL."""

    def __init__(
        self, browser: "Browser", page_file: Path, *, scheme: Literal["light", "dark"] = "light", fragment: str = "", width: int = 1440
    ) -> None:
        self.context = browser.new_context(viewport={"width": width, "height": 900 if width > 600 else 844}, color_scheme=scheme)
        self.page: Page = self.context.new_page()
        self.errors: list[str] = []
        self.requests: list[str] = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("request", lambda request: self.requests.append(request.url))
        self.uri = page_file.as_uri()
        self.page.goto(self.uri + fragment)
        self.page.wait_for_load_state()
        assert self.errors == []
        self.page.wait_for_selector("html[data-ready]", state="attached")

    def close(self) -> None:
        assert self.errors == []
        assert [url.split("#")[0] for url in self.requests] == [self.uri]  # the page itself and nothing else
        self.context.close()


@pytest.fixture
def tab(browser: "Browser", page_file: Path, request: pytest.FixtureRequest) -> Iterator[_Tab]:
    opened = _Tab(browser, page_file, **getattr(request, "param", {}))
    yield opened
    opened.close()


def test_renders_byte_identically_with_its_diagnostics(built: tuple[graph_data.GraphData, graph_layout.OverviewGeometry, graph_page.Page]) -> None:
    graph, geometry, page = built
    assert graph_page.render_page(graph, geometry, pdf_base="pdfs/", pdf_paths=_pdf_paths(graph, FOLDER), dark=True).html == page.html
    assert page.html.count("</script>") == 3  # theme, data and renderer: the hostile title stays inside its JSON string
    assert "<!-- <img" not in page.html
    assert page.diagnostics.geometry_sha256 == geometry.sha256
    assert page.diagnostics.data_bytes + page.diagnostics.asset_bytes == len(page.html.encode())


@pytest.mark.parametrize("pdf_base", ["/abs/pdfs/", "https://host/pdfs/", "../pdfs", "a?b/", "c:/pdfs/", "a//b/"])
def test_a_pdf_base_that_is_no_relative_folder_path_is_refused(built: tuple[Any, Any, Any], pdf_base: str) -> None:
    graph, geometry, _ = built
    with pytest.raises(ValueError, match="pdf_base"):
        graph_page.render_page(graph, geometry, pdf_base=pdf_base, pdf_paths={}, dark=True)


def test_a_relative_pdf_folder_with_a_space_is_encoded(built: tuple[Any, Any, Any]) -> None:
    graph, geometry, _ = built
    assert (
        f'"Paper%20copies/{HUB}.pdf"'
        in graph_page.render_page(graph, geometry, pdf_base="Paper copies/", pdf_paths=_pdf_paths(graph), dark=True).html
    )


def test_a_geometry_of_another_projection_is_refused(built: tuple[Any, Any, Any]) -> None:
    graph, geometry, _ = built
    other = graph_layout.OverviewGeometry(geometry.label_metrics, geometry.caption_metrics, None, {}, (), {}, ())
    with pytest.raises(ValueError, match="does not belong"):
        graph_page.render_page(graph, other, pdf_paths={}, dark=True)


def test_the_overview_draws_the_build_time_routes_and_captions(tab: _Tab, built: tuple[Any, graph_layout.OverviewGeometry, Any]) -> None:
    page, geometry = tab.page, built[1]
    assert page.evaluate("bakedWires() !== null")  # every drawn edge takes its geometry route; the browser routes nothing
    assert page.evaluate("[...document.querySelectorAll('#paths .netedge')].every(e => e.dataset.from !== e.dataset.to)")  # no self-citation
    page.evaluate("cameraTo(.45, S.cam.x, S.cam.y)")  # the farthest zoom-out of the page
    scale, near = page.evaluate("[physicalScale(), Number(document.querySelector('#paths').style.getPropertyValue('--edge-near'))]")
    assert (scale < 1, near) == (True, pytest.approx(scale, abs=0.006))  # the drawn scale, not the zoom step, sets the strength
    resting = """near => { document.querySelector('#paths').style.setProperty('--edge-near', near);
      return [...new Set([...document.querySelectorAll('#paths .netedge')].map(e => Number(getComputedStyle(e).opacity)))]; }"""
    far, close = page.evaluate(resting, "0"), page.evaluate(resting, "1")
    assert far
    assert all(any(value == pytest.approx(rest, abs=0.001) for rest in (0.18, 0.11, 0.035)) for value in far)  # quiet over the whole network
    assert all(any(value == pytest.approx(rest, abs=0.001) for rest in (0.48, 0.24, 0.08)) for value in close)  # stronger once zoomed in
    regions = "[...document.querySelectorAll('#clusterBands [data-region]')]"
    shown = page.evaluate(f"Object.fromEntries({regions}.map(g => [g.dataset.region, g.querySelector('text').textContent]))")
    captions = {region.cluster or graph_layout.unassigned_key(built[0]): "".join(region.lines) for region in geometry.regions}
    assert shown
    assert shown == {key: captions[key] for key in shown}  # every shown region carries its geometry caption


@pytest.mark.parametrize(("width", "layout"), [(390, "clusters"), (1440, "radial")])
def test_cluster_names_measure_11_7_px_below_a_map_scale_of_0_78(browser: "Browser", tmp_path: Path, width: int, layout: str) -> None:
    opened = _Tab(browser, _write_page(graph_data.project_graph(shared.project()), tmp_path / "graph.html"), width=width)
    opened.page.click(f'[data-map-layout="{layout}"]')
    opened.page.evaluate("cameraTo(.45, S.cam.x, S.cam.y)")  # the farthest zoom-out of the page
    measured = opened.page.evaluate(_SETTLED_NAMES)
    opened.close()
    assert (measured["scale"] < 0.78, {name["px"] for name in measured["names"]}) == (True, {11.7})


@pytest.mark.parametrize("tab", [{"width": 1440}, {"width": 390}], indirect=True)
def test_every_cluster_name_lies_inside_the_fitted_map_and_clear_of_its_buttons(tab: _Tab) -> None:
    names = tab.page.evaluate(_SETTLED_NAMES)["names"]
    buttons = tab.page.evaluate("(b => [b.left, b.top, b.right, b.bottom])(document.querySelector('.mapCorner').getBoundingClientRect())")
    assert (len(names) > 0, [name for name in names if not name["inside"] or _overlap(name["box"], buttons)]) == (True, [])


def _overlap(a: list[float], b: list[float]) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


@pytest.mark.parametrize("width", [390, 1440])
def test_cluster_names_are_placed_in_the_browser_only_on_a_narrow_map(browser: "Browser", tmp_path: Path, width: int) -> None:
    graph = _five_regions()
    geometry = graph_layout.compute_overview(graph)
    boxes = {"".join(region.lines): region.box for region in geometry.regions if region.box is not None}
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"), width=width)
    names = opened.page.evaluate(_SETTLED_NAMES)["names"]
    opened.close()
    assert len(names) >= 5
    if width < 740:  # placed around their regions: inside the map and clear of each other
        clashes = [(a["name"], b["name"]) for i, a in enumerate(names) for b in names[i + 1 :] if _overlap(a["box"], b["box"])]
        assert ([name["name"] for name in names if name["geometry"] or not name["inside"]], clashes) == ([], [])
    else:  # at the centre of the geometry caption box
        centres = {name["name"]: ((name["bbox"][0] + name["bbox"][2]) / 2, (name["bbox"][1] + name["bbox"][3]) / 2) for name in names}
        assert all(name["geometry"] for name in names)
        assert [key for key, (x, y) in centres.items() if not (boxes[key][0] <= x <= boxes[key][2] and boxes[key][1] <= y <= boxes[key][3])] == []


THEORY = "Sampling theory"


def _placed_twice(*further: str) -> graph_data.GraphData:
    """Return the fixture with its first work in c1a, also in c1b, c2 and `further`, its second in c1b and a copy in c2a, all with one block."""
    project = shared.project()
    first, second = (project.works[key] for key in shared.KEYS)
    works = {}
    for work, key, sub, also in (
        (first, first.key, "c1a", ["c1b", "c2", *further]),
        (second, second.key, "c1b", []),
        (second, "2023_Other_Copy", "c2a", []),
    ):
        classification = work.classification.model_copy(update={"cluster": sub, "also_clusters": also})
        update = {"key": key, "legacy_id": f"P{len(works)}", "classification": classification, "implementations": first.implementations}
        works[key] = work.model_copy(update=update)
    clusters = (
        *project.taxonomy.topic_clusters,
        schema.TopicCluster(key="c1a", label=SUBTHEME, short="Guided", parent="c1"),
        schema.TopicCluster(key="c1b", label=THEORY, short="Theory", parent="c1"),
        schema.TopicCluster(key="c2", label="Other cluster", short="Other"),
        schema.TopicCluster(key="c2a", label="Other part", short="Part", parent="c2"),
        schema.TopicCluster(key="c3", label="Empty cluster", short="Empty"),
        schema.TopicCluster(key="c3a", label="Empty part", short="Part", parent="c3"),
    )
    taxonomy = dataclasses.replace(project.taxonomy, topic_clusters=clusters)
    return graph_data.project_graph(store.Project(project.settings, taxonomy, works, project.resources))


def test_sub_theme_regions_are_hidden_at_the_fitted_view_and_named_above_their_nodes_after_zooming_in(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_placed_twice(), tmp_path / "graph.html"))
    outlines = "[...document.querySelectorAll('#clusterBands [data-subregion] > path')].map(p => p.parentElement.dataset.subregion)"
    captions = "[...document.querySelectorAll('#subregionCaptions text')].map(t => [t.dataset.subregionCaption, t.textContent]).sort()"
    # the overview draws one path per shown region
    paths = """(() => { const regions = document.querySelectorAll('#clusterBands [data-region]');
      return regions.length > 0 && [...regions].every(g => g.querySelectorAll(':scope > path').length === 1); })()"""
    # the fit of an isolated cluster, which frames its region, holds the region's outline
    fit = """(() => { isolateCluster('c1'); fitBounds(); const f = S.fit;
      return clusterAtlas.groups.c1.outline.every(([x, y]) => Math.abs(x - f.x) <= f.w / 2 && Math.abs(y - f.y) <= f.h / 2); })()"""
    # c1b's caption follows the nodes in the document; its last line's offsets from the published anchor (x right, y up)
    placed = """(() => { const [ax, ay] = clusterAtlas.subregions.c1b.anchor;
      const t = document.querySelector('#subregionCaptions text[data-subregion-caption="c1b"]');
      const last = [...t.querySelectorAll('tspan')].at(-1);
      return {follows: !!(document.querySelector('#nodes').compareDocumentPosition(t) & Node.DOCUMENT_POSITION_FOLLOWING),
              x: Number(last.getAttribute('x')) - ax, y: ay - Number(last.getAttribute('y')), size: Number(t.getAttribute('font-size'))}; })()"""
    fitted = opened.page.evaluate(f"[Math.abs(S.zoom - 1) < .01, {outlines}, {captions}, {paths}]")  # the fitted overview has zoom 1
    opened.page.evaluate("cameraTo(2, S.cam.x, S.cam.y)")  # zoomed in beyond the fitted overview
    zoomed = opened.page.evaluate(f"[{outlines}, {captions}]")
    caption = opened.page.evaluate(placed)
    opened.page.evaluate("cameraTo(1, S.cam.x, S.cam.y)")  # back to the fitted view
    back = opened.page.evaluate(captions)
    framed = opened.page.evaluate(fit)
    opened.page.evaluate("cameraTo(2, S.cam.x, S.cam.y)")
    opened.page.click('[data-map-layout="radial"]')  # leaving the cluster map
    radial = opened.page.evaluate(captions)
    opened.close()
    named = [["c1a", SUBTHEME], ["c1b", THEORY], ["c2a", "Other part"]]
    assert (fitted, zoomed, back, framed, radial) == ([True, [], [], True], [["c1a", "c1b", "c2a"], named], [], True, [])
    assert caption["follows"]
    assert abs(caption["x"]) < 1e-9, caption  # centred on the anchor ...
    assert 0 < caption["y"] < caption["size"], caption  # ... just above it


def test_the_further_places_of_the_selected_node_are_named_below_the_map_and_lit_on_it(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_placed_twice(), tmp_path / "graph.html"))
    lit = """[...document.querySelectorAll('#clusterBands [data-lit]')].map(g => g.dataset.region || g.dataset.subregion).concat(
      [...document.querySelectorAll('#subregionCaptions [data-lit]')].map(t => t.textContent).sort())"""
    named = """[...document.querySelectorAll('#clusterContext:not([hidden]) .furtherPlace')].map(
        e => [e.querySelector('button'), e.querySelector('.branchCount')].filter(Boolean).map(part => part.textContent).join(' '))"""
    seen = {}
    for name, call in (
        ("work", f"selectPaper('{shared.KEYS[0]}')"),
        ("other work", f"selectPaper('{shared.KEYS[1]}')"),
        ("block", "selectApproach('block:A001')"),
        ("none", "(clearSelection(), paintNetwork(), updateDetail())"),
        ("edge", f"(selectPaper('{shared.KEYS[0]}'), selectEdge(scene.edges.find(e => e.a === S.sel || e.b === S.sel).id))"),
    ):
        opened.page.evaluate(call)
        seen[name] = opened.page.evaluate(f"[S.zoom < SUBREGION_ZOOM, {lit}, {named}]")
    opened.page.evaluate("(clearSelection(), paintNetwork(), updateDetail())")
    opened.page.evaluate(f"highlightOn('{shared.KEYS[0]}', null)")
    seen["hover"] = opened.page.evaluate(f"[S.zoom < SUBREGION_ZOOM, {lit}, {named}]")
    opened.page.evaluate(f"selectPaper('{shared.KEYS[0]}')")
    opened.page.click('[data-map-layout="radial"]')
    radial = opened.page.evaluate(f"[{lit}, {named}.length]")
    opened.close()
    assert seen["work"] == [True, ["c2", "c1b", THEORY], [THEORY, "Other cluster"]]  # as recorded, without a number
    assert seen["other work"] == [True, [], []]
    assert seen["hover"] == [*seen["work"][:2], []]  # lit under the pointer already, named only once selected
    # with the number of its works there; a sub-theme of another theme behind that theme's short name
    beyond = "Other \N{SINGLE RIGHT-POINTING ANGLE QUOTATION MARK} Other part 1"
    assert seen["block"] == [True, ["c1b", "c2a", "Other part", THEORY], [f"{THEORY} 1", beyond]]
    assert (seen["none"], seen["edge"]) == ([True, [], []], [True, [], []])  # an edge takes the place of the selected node
    assert radial == [[], 2]  # no regions to light, the names stay


# What a chosen place shows: its key, the works at full strength, whether a block outside it is dimmed, the lit regions, the
# readout, and the lists of its card.
_PLACE = """() => { const dim = id => nodeEls.get(id).classList.contains('r2dim'); return {
  place: S.place, lit: scene.ids.filter(id => originalWorks[id] && !dim(id)).sort(), block: nodeEls.has('block:A001') && dim('block:A001'),
  regions: [...document.querySelectorAll('#clusterBands [data-lit]')].map(g => g.dataset.region || g.dataset.subregion),
  ringed: [...mapLayer.querySelectorAll('.node.further')].map(n => n.dataset.id),
  readout: document.querySelector('#readout').firstChild?.textContent.trim() || '',
  card: [...document.querySelectorAll('#info [data-place] .boxFold')].map(row => [row.querySelector('summary > span').textContent,
    ...[...row.querySelectorAll('button')].map(b => b.dataset.val)])}; }"""


def test_the_line_below_the_map_names_three_further_themes_and_folds_more_than_one_other(tab: _Tab) -> None:
    read = """n => { clusterAtlas.also[S.sel] = Array.from({length: n}, (_, i) => ['none', null, 'Theme ' + i, n - i]); updateDetail();
        const box = document.querySelector('#clusterContext'), more = box.querySelector('.morePlaces');
        const names = root => [...root.querySelectorAll('.furtherPlace button')].map(b => b.textContent);
        return [names(box).length, more && [more.open, more.querySelector('summary').textContent, names(more)]]; }"""
    page = tab.page
    page.evaluate("selectApproach('block:A001')")
    shown = [page.evaluate(read, number) for number in (0, 4, 5)]
    page.click(".morePlaces > summary")
    kept = page.evaluate(read, 5)
    assert shown == [[0, None], [4, None], [5, [False, "+2 weitere Themen", ["Theme 3", "Theme 4"]]]]
    assert kept[1][0] is True  # as the reader left it


def test_the_name_of_a_theme_or_sub_theme_shows_all_its_works_until_escape(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_placed_twice(), tmp_path / "graph.html"))
    page, (first, second), other = opened.page, shared.KEYS, "2023_Other_Copy"
    drawn = "(cameraTo(2, ...clusterAtlas.subregions.c1b.anchor), [S.place, mapLayer.className, "
    drawn += "...['#clusterBands', '#info', '#subregionCaptions', '#readout', '#nodes', '#litPaths'].map(s => document.querySelector(s).innerHTML)])"
    before = page.evaluate(drawn)
    name = page.locator('[data-subregion-caption="c1b"]').bounding_box()
    assert name is not None
    at = (name["x"] + name["width"] / 2, name["y"] + name["height"] / 2)
    page.mouse.move(*at)
    pointing = page.evaluate("getComputedStyle(svg).cursor")
    page.mouse.click(*at)
    sub = page.evaluate(_PLACE)
    page.evaluate(f"highlightOn('{other}', null)")
    hovered = page.evaluate(_PLACE)
    page.evaluate("highlightOn(null, null)")
    returned = page.evaluate(_PLACE)
    page.keyboard.press("Escape")
    after = page.evaluate(drawn)
    page.click('.clusterJump[data-cluster="c2"]')
    isolated = page.evaluate(_PLACE)
    page.locator("#info .boxFold > summary", has_text="Gehört auch dazu").click()
    page.click(f'#info [data-val="{first}"]')  # from the list of the further works: the selection ends the place
    selected = page.evaluate("[S.sel, S.place, clusterScope]")
    page.click('#clusterContext [data-val="c1"]')
    theme = page.evaluate(_PLACE)
    page.click('[data-map-layout="radial"]')
    sectors = "[...document.querySelectorAll('[data-radial-sector][data-lit]')].map(e => e.dataset.radialSector)"
    radial = [page.evaluate(f"({call}, {sectors})") for call in ("showPlace('c1')", "selectEdge(scene.edges[0].id)")]
    opened.close()
    assert radial == [["c1"], []]
    assert pointing == "pointer"
    assert sub == {
        "place": "c1b",
        "lit": [first, second],  # the one that stands there and the one that names it
        "block": True,  # its derived place in c1b does not count
        "regions": ["c1b"],
        "ringed": [first],
        "readout": f"{THEORY} · 1 Arbeit hier, 1 weitere",
        "card": [["Arbeiten hier", second], ["Gehört auch dazu", first]],
    }
    assert (hovered["place"], other in hovered["lit"], returned) == ("c1b", True, sub)
    assert after == before
    assert (isolated["place"], isolated["lit"], isolated["regions"]) == ("c2", [other], [])  # the isolated map as it was
    assert isolated["card"] == [["Unterthemen", "c2a"], ["Arbeiten hier", other], ["Gehört auch dazu", first]]
    assert selected == [first, None, ""]
    assert (theme["lit"], theme["card"]) == ([first, second], [["Unterthemen", "c1a", "c1b"], ["Arbeiten hier", second, first]])  # newest first


def test_a_theme_where_nothing_stands_yet_shows_the_works_that_name_its_sub_theme(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_placed_twice("c3a"), tmp_path / "graph.html"))
    opened.page.evaluate(f"selectPaper('{shared.KEYS[0]}')")
    cards = []
    for place in ("#clusterContext [data-val='c3a']", "#info .topicLinks [data-val='c3']"):  # the sub-theme in the box, its theme on the card
        opened.page.click(place)
        cards.append(opened.page.evaluate(_PLACE)["card"])
    opened.close()
    further = ["Gehört auch dazu", shared.KEYS[0]]
    assert cards == [[["Arbeiten hier"], further], [["Unterthemen", "c3a"], ["Arbeiten hier"], further]]


def test_sub_theme_names_never_cover_each_other_and_give_way_to_lit_ones(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_placed_twice(), tmp_path / "graph.html"))
    # five regions of one size side by side, each far narrower than its name; `taken` is the box of a cluster's name
    names = opened.page.evaluate("""(() => {
      const items = 'abcde'.split('').map((key, i) => ({key, label: key, color: '#000', anchor: [20 * i + 10, 0],
        outline: [[20 * i, 0], [20 * i, 18], [20 * i + 18, 18], [20 * i + 18, 0]], caption: ['A long first line of ' + key, 'and a second']}));
      const taken = {x: -400, y: -60, w: 1000, h: 45}, placed = [taken];
      const holder = document.querySelector('#subregionCaptions');
      holder.innerHTML = r2SubregionNames(items, 1, new Set(['d']), placed);
      const box = b => [b.x, b.y, b.x + b.w, b.y + b.h], own = [];
      // on a narrow map: a region at the upper edge of the view, which leaves no room above it
      const edge = {...items[0], outline: [[0, 4], [0, 60], [80, 60], [80, 4]], anchor: [40, 4], caption: ['A name']};
      r2SubregionNames([edge], 1, new Set(), own, {x: 0, y: 0, width: 300, height: 200});
      const under = [];  // a cluster's name whose place lies under the bar of a selection
      r2GeometryCaption({caption: {lines: ['Name'], box: [0, 0, 100, 40]}, color: '#000'}, 1, under, {x: 0, y: 25, w: 200, h: 30});
      const wide = r2SubregionNames([edge], 1, new Set(), [], {x: 0, y: 0, width: 20, height: 200});  // narrower than the name
      return {boxes: placed.map(box), edge: own.map(box), wide, under: under.map(box),
              names: [...holder.querySelectorAll('text')].map(t => [t.dataset.subregionCaption, t.querySelectorAll('tspan').length])};
    })()""")
    opened.close()
    boxes = names["boxes"]
    assert [(a, b) for i, a in enumerate(boxes) for b in boxes[:i] if _overlap(a, b)] == []
    assert names["names"][0] == ["d", 2]  # the lit one is placed first, in full
    assert 1 < len(names["names"]) < 5  # some have no room at all
    assert len(boxes) == 1 + len(names["names"])
    ((left, top, right, bottom),) = names["edge"]
    assert 0 <= left < right <= 300
    assert 4 <= top < bottom <= 200  # inside the map, below the region's upper edge
    assert not names["wide"]
    assert names["under"][0][3] < 25  # it moves above the bar


@pytest.mark.parametrize("tiers", [(), ("K1", "K2", "G")])
def test_the_radial_view_draws_one_work_ring_per_tier_group_with_works(browser: "Browser", tmp_path: Path, tiers: tuple[str, ...]) -> None:
    graph = _tiered(tiers)
    groups = {(node.work.tier or "") if tiers else node.work.core for node in graph.nodes if node.work is not None}  # core flag without tiers
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"))
    opened.page.click('[data-map-layout="radial"]')
    rings = opened.page.evaluate("document.querySelectorAll('#clusterBands ellipse[data-radial-ring=\"work\"]').length")
    opened.close()
    assert (len(groups), rings) == (2, 2)


@pytest.mark.parametrize("gap", _GAPS)
def test_a_growing_project_with_gaps_keeps_every_control_working(browser: "Browser", tmp_path: Path, gap: str) -> None:
    graph = _incomplete(gap)
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"))
    page = opened.page
    kinds = page.evaluate(  # the page kinds of every placed node
        """Object.keys(clusterAtlas.positions).map(id => [originalWorks[id], resourceById[id], topics.has(id), methodGroups.has(id),
          groups.has(id)].filter(Boolean).length)"""
    )
    terms = page.evaluate("[...document.querySelectorAll('#keywordChoices input')].map(i => i.dataset.kw)")
    filters = page.evaluate("[...document.querySelectorAll('.toolbar details.drop')].filter(d => d.checkVisibility()).map(d => d.id)")
    for name in filters:
        page.click(f"#{name} > summary")
        assert page.locator(f"#{name} .popover").is_visible()
        page.click(f"#{name} > summary")
    if "tagDrop" in filters:
        assert page.locator("#tags .ruleSwitch").count() == 0  # one method only: nothing to combine
        page.click("#tagTitle")
        page.click('#tags input[value="DM"]')  # a method filter repaints the counts of every filter menu
        assert page.locator("#tags [data-facet-result]").inner_text() == "1 passende Arbeit"
        page.click("#clearMethods")
        page.click("#tagTitle")
    chosen = []
    for option in range(1, 3):  # after the reset entry
        page.click("#guideTrigger")
        page.locator("#guideChoices [role=option]").nth(option).click()
        chosen.append(page.evaluate("[S.sel, document.querySelector('#info .infobox h2').textContent]"))
    page.click("#home")
    page.click('[data-map-layout="radial"]')
    radial = page.locator("#nodes .node").count()
    page.click('[data-map-layout="clusters"]')
    page.fill("#search", "unused member")
    captions = page.locator("#matches button small").all_inner_texts()
    page.press("#search", "Enter")
    details = page.locator("#info .infobox").inner_text()
    found = page.evaluate("[S.sel, document.querySelector('#nodeLegend [data-legend-node=\"approach\"]').getAttribute('aria-label')]")
    page.click('#nodeLegend [data-legend-group="literatureTier"]')  # the second work has no tier yet
    page.fill("#search", "second label")
    page.press("#search", "Enter")
    drawn = page.locator(f'#nodes .node.active[data-id="{shared.KEYS[1]}"]').count()
    ring_line = page.locator("#nodeLegend .yearTierNote").count()
    opened.close()
    assert ring_line == (0 if gap == "no works" else 1)  # tiers alone draw no ring
    assert drawn == (0 if gap == "no works" else 1)
    assert (len(kinds), set(kinds)) == (len(graph.nodes), {1})
    assert (terms, "keywordDrop" in filters) == ((["sampling"], True) if gap == "unused parts" else ([], False))
    assert len(filters) == {"unused parts": 4, "no assignments": 3, "no works": 0}[gap]  # only menus with something to choose
    assert chosen == [["question:T1", "Guide"], ["question:T2", "Open"]]
    assert (radial > 0) == (gap != "no works")  # without works nothing links the taxonomy into the map yet
    assert (captions, found) == (["0 Arbeiten"], ["block:A002", "Bausteine (3)"])
    assert ("Unused member" in details, "Methodische Einordnung" in details) == (True, False)


def test_a_project_that_chose_the_tier_colouring_starts_in_it(browser: "Browser", tmp_path: Path) -> None:
    graph = _tiered(("K1", "K2"))
    graph = dataclasses.replace(graph, vocabulary=dataclasses.replace(graph.vocabulary, graph_colours="tier"))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"))
    state = opened.page.evaluate(
        "[S.paperColorMode, document.querySelector('#nodeLegend [data-legend-group=\"literatureTier\"]').getAttribute('aria-current'),"
        f" [...S.nodeKinds].filter(k => paperModeOf(k)).sort(), document.querySelector('#nodes .node[data-id=\"{HUB}\"]').dataset.status]"
    )
    opened.close()
    assert state == ["tier", "true", ["tierK1", "tierK2"], "tierK1"]  # as after a click on the tier switch: every tier shown, works by tier


def _changed(graph: graph_data.GraphData, change: Callable[[graph_data.WorkFacts], graph_data.WorkFacts]) -> graph_data.GraphData:
    """Return the projection with the facts of every work changed."""
    nodes = (node if node.work is None else dataclasses.replace(node, work=change(node.work)) for node in graph.nodes)
    return dataclasses.replace(graph, nodes=tuple(nodes))


@pytest.mark.parametrize("tiers", [(), ("A",), ("A", "B2", "Long")])
def test_the_legend_and_its_help_name_the_tiers_of_the_project(browser: "Browser", tmp_path: Path, tiers: tuple[str, ...]) -> None:
    opened = _Tab(browser, _write_page(_tiered(tiers), tmp_path / "graph.html"))
    opened.page.click("#nodeLegendHelp")
    text = opened.page.locator("#nodeLegendGuide").inner_text()
    entries = opened.page.evaluate(
        """[...document.querySelectorAll('[data-legend-family=literatureTier] .legendToggle')].map(
          b => ['svg', 'span'].map(part => b.querySelector(part).textContent))"""
    )
    opened.close()
    first, both = "A · Tier A hat einen durchgezogenen violetten Rand", ", B2 · Tier B2 einen gestrichelten korallfarbenen Rand"
    assert [part in text for part in (f"{first}.", f"{first}{both}.")] == [len(tiers) == 1, len(tiers) > 1]
    assert (f"steht das Kürzel im Kreis: {', '.join(tiers)}." in text, "Rand" in text, "«Stufe»" in text) == (bool(tiers),) * 3
    assert entries == [[tier, f"Tier {tier}"] for tier in tiers] + ([["", "Ohne Stufe"]] if len(tiers) == 1 else [])


def test_the_legend_keeps_its_height_when_the_colouring_changes(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_tiered(("A", "B")), tmp_path / "graph.html"))
    heights = (
        "[document.querySelector('#nodeLegend').getBoundingClientRect().height, document.querySelector('#visual').getBoundingClientRect().height]"
    )
    seen = [opened.page.evaluate(heights)]
    for family in ("literatureTier", "literature"):
        opened.page.click(f'#nodeLegend [data-legend-group="{family}"]')
        seen.append(opened.page.evaluate(heights))
    rings = opened.page.locator("#nodeLegend .yearTierNote").count()
    opened.close()
    assert (rings, seen) == (1, [seen[0]] * 3)  # with the row of the tier rings, which only the year colouring draws


def test_works_without_a_tier_have_an_entry_of_their_own_in_the_tier_colouring(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_tiered(("A",)), tmp_path / "graph.html"))  # the second work has no tier
    page, entry, shown = opened.page, '#nodeLegend [data-legend-node="tier"]', []
    page.click('#nodeLegend [data-legend-group="literatureTier"]')
    for control in (None, entry, entry, '[data-legend-none="node"]', '[data-legend-all="node"]'):
        if control:
            page.click(control)
        shown.append(page.evaluate("[...document.querySelectorAll('#nodes .node[data-kind=paper]')].map(n => n.dataset.id).sort()"))
    label = page.locator(entry).get_attribute("aria-label")
    page.mouse.move(0, 0)  # end the legend preview
    drawn = page.evaluate("id => document.querySelector(`#nodes .node[data-id='${id}'] .nshape`).getAttribute('fill')", shared.KEYS[1])
    opened.close()
    everything = list(shared.KEYS)
    assert (label, shown) == ("Ohne Stufe (1)", [everything, [HUB], everything, [], everything])
    assert drawn == "var(--graph-tier-none-fill)"  # as its entry


# Per work: whether its disc is nearly the map background (largest channel difference), whether its ring stands out from
# it, and the ring's dashes.
_DISCS = """() => {
  const probe = document.createElement('canvas').getContext('2d', {willReadFrequently: true});
  const rgb = c => { probe.fillStyle = c; probe.fillRect(0, 0, 1, 1); return [...probe.getImageData(0, 0, 1, 1).data].slice(0, 3); };
  const back = rgb(getComputedStyle(document.querySelector('#visual')).backgroundColor);
  const apart = c => Math.max(...rgb(c).map((v, i) => Math.abs(v - back[i])));
  return Object.fromEntries([...document.querySelectorAll('#nodes .node[data-kind=paper]')].map(n => {
    const style = getComputedStyle(n.querySelector('.nshape'));
    return [n.dataset.id, [apart(style.fill) < 30, apart(style.stroke) > 60, style.strokeDasharray]]; })); }"""


@pytest.mark.parametrize("named", [None, "missing.pdf"])  # the second work names no PDF, or one without a file and so without a link
def test_a_work_without_a_pdf_has_an_almost_unfilled_disc_a_legend_entry_and_a_filter(browser: "Browser", tmp_path: Path, named: str | None) -> None:
    second = shared.KEYS[1]  # the fixture files a PDF for the first work only
    graph = _changed(_tiered(("A", "B")), lambda work: dataclasses.replace(work, pdf=work.pdf or named))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html", unfiled=("missing.pdf",)))
    page, discs = opened.page, []
    for control in ("#themeToggle", "#themeToggle", '[data-legend-group="literatureTier"]', "#themeToggle", '[data-map-layout="radial"]'):
        page.click(control)
        discs.append(page.evaluate(_DISCS))
    note = page.locator("#nodeLegend .noPdfNote").inner_text().split()
    page.click("#availabilityTitle")
    page.click('#availabilityChoices input[value="noPdf"]')
    kept = page.evaluate("[...document.querySelectorAll('#nodes .node[data-kind=paper]')].map(n => n.dataset.id)")
    result = page.locator("#availabilityDrop [data-facet-result]").inner_text()
    opened.close()
    assert discs == [{HUB: [False, True, "none"], second: [True, True, "none"]}] * 5  # both colourings and themes, then the radial view
    assert (note, kept, result) == (["Ohne", "PDF", "blasse", "Füllung"], [second], "1 passende Arbeit")


def _menus(browser: "Browser", graph: graph_data.GraphData, path: Path) -> tuple[list[str], list[str], int]:
    """Return the visible filter menus, the availability choices and the number of legend entries for works without a PDF."""
    opened = _Tab(browser, _write_page(graph, path))
    menus = opened.page.evaluate("[...document.querySelectorAll('.toolbar details.drop')].filter(d => d.checkVisibility()).map(d => d.id)")
    choices = opened.page.evaluate("[...document.querySelectorAll('#availabilityChoices input')].map(i => i.value)")
    notes = opened.page.locator("#nodeLegend .noPdfNote").count()
    opened.close()
    return menus, choices, notes


def test_the_filter_menus_offer_only_what_the_works_of_the_project_have(browser: "Browser", tmp_path: Path) -> None:
    full = _incomplete("unused parts")
    link = (graph_data.LinkView("Link", "https://example.org/x", None),)
    families = dataclasses.replace(full.vocabulary, method_families=(*full.vocabulary.method_families, ("XX", "Unused")))
    full = dataclasses.replace(_changed(full, lambda work: dataclasses.replace(work, code=link, weights=link)), vocabulary=families)
    menus, choices, notes = _menus(browser, full, tmp_path / "full.html")
    assert (menus, choices, notes) == (["tagDrop", "availabilityDrop", "matrixDrop0", "keywordDrop"], ["code", "weights", "noPdf"], 1)
    page = _Tab(browser, tmp_path / "full.html")
    offered = page.page.evaluate("[...document.querySelectorAll('#tags input')].map(i => i.value)")
    page.close()
    assert offered == ["DM"]  # not the family without a work
    project = shared.project()
    works = {key: work.model_copy(update={"matrix": schema.WorkMatrix(cells={"count": None, "mass": None})}) for key, work in project.works.items()}
    bare = graph_data.project_graph(store.Project(project.settings, project.taxonomy, works, project.resources))
    bare = _changed(bare, lambda work: dataclasses.replace(work, pdf="a.pdf"))
    bare = dataclasses.replace(bare, vocabulary=dataclasses.replace(bare.vocabulary, method_families=(("XX", "Unused"),)))
    assert _menus(browser, bare, tmp_path / "bare.html") == ([], [], 0)


# The visible filter menus' titles, the terms of the open one with their counts, and the drawn works.
_TERM_MENUS = """() => ({
  titles: [...document.querySelectorAll('.toolbar details.drop')].filter(d => d.checkVisibility()).map(d => d.querySelector('summary').textContent),
  terms: Object.fromEntries([...document.querySelectorAll('.toolbar details[open] .termChoices label')].map(
    l => [l.querySelector('span').textContent, Number(l.querySelector('small').textContent)])),
  works: [...document.querySelectorAll('#nodes .node[data-kind=paper]')].map(n => n.dataset.id).sort()})"""


def test_a_keyword_group_with_its_own_menu_filters_by_any_of_its_terms_and_every_menu_must_fit(browser: "Browser", tmp_path: Path) -> None:
    region = schema.KeywordGroup(group="<b>Region</b>", terms=["north", "south", "unused"], menu=True)
    sensor = schema.KeywordGroup(group="Sensor", terms=["radar", "lidar"], menu=True)
    empty = schema.KeywordGroup(group="Empty", terms=["nothing"], menu=True)
    topics = schema.KeywordGroup(group="Topics", terms=["cloud", "lidar"])  # lidar stands in two groups, its place is its own menu
    works: dict[str, dict[str, Any]] = {
        "One": {"keywords": ["north", "radar", "cloud"]},
        "Two": {"keywords": ["south", "lidar"]},
        "Three": {"keywords": ["south", "radar"]},
        "Four": {"keywords": ["cloud"]},
    }
    opened = _Tab(browser, _write_page(_network(works, keywords=(topics, region, empty, sensor)), tmp_path / "graph.html"))
    page = opened.page

    def pick(*steps: str) -> dict[str, Any]:
        for step in steps:
            page.click(step)
        state: dict[str, Any] = page.evaluate(_TERM_MENUS)
        return state

    names = ["Verfügbarkeit", "<b>Region</b>", "Sensor", "Schlagwörter"]
    region_menu, sensor_menu = "#termDrop0", "#termDrop1"
    assert pick(f"{region_menu} > summary") == {"titles": names, "terms": {"north": 1, "south": 2}, "works": sorted(works)}
    both = pick(f"{region_menu} label:has-text('north')", f"{region_menu} label:has-text('south')")
    assert (both["titles"][1], both["terms"], both["works"]) == ("<b>Region</b> (2)", {"north": 1, "south": 2}, ["One", "Three", "Two"])
    crossed = pick(f"{sensor_menu} > summary", f"{sensor_menu} label:has-text('radar')")  # opening it closes the first menu
    assert (crossed["terms"], crossed["works"]) == ({"radar": 2, "lidar": 1}, ["One", "Three"])
    assert page.locator(f"{sensor_menu} [data-facet-result]").inner_text() == "2 passende Arbeiten"
    reset = pick(f"{sensor_menu} button", f"{region_menu} > summary", f"{region_menu} label:has-text('north')")
    assert (reset["titles"][1:3], reset["works"], page.locator(f"{sensor_menu} button").is_disabled()) == (
        ["<b>Region</b> (1)", "Sensor"],
        ["Three", "Two"],
        True,
    )
    page.fill("#search", "Two")
    page.press("#search", "Enter")
    chip = pick('#info [data-paper-keyword="lidar"]')  # outside the open menu: it closes
    assert (chip["titles"][1:], chip["terms"], chip["works"]) == (["<b>Region</b> (1)", "Sensor (1)", "Schlagwörter"], {}, ["Two"])
    page.click("#keywordTitle")
    assert page.locator("#keywordChoices label").all_inner_texts() == ["cloud\n0"]
    page.click("#keywordChoices label:has-text('cloud')")  # no work carries both keywords
    cleared = pick("#clearEmptyFacets")
    assert (cleared["titles"], cleared["works"]) == (names, sorted(works))
    assert page.locator(".termDrop b").count() == 0  # a group's name is text
    page.set_viewport_size({"width": 1000, "height": 900})
    page.click("#keywordTitle")  # own menus push it to the right, where its menu would leave the panel
    page.wait_for_function("document.querySelector('#keywordDrop .facetMenu').style.marginLeft !== ''")
    sides = "['#keywordDrop .facetMenu', '#panel'].map(s => document.querySelector(s).getBoundingClientRect().right)"
    menu_side, panel_side = page.evaluate(sides)
    assert menu_side <= panel_side
    page.set_viewport_size({"width": 390, "height": 700})
    page.evaluate("window.scrollTo(0, 100)")
    page.click(f"{sensor_menu} > summary")
    gap = f"document.querySelector('{sensor_menu} .facetMenu').getBoundingClientRect().top"
    title = f"document.querySelector('{sensor_menu} > summary').getBoundingClientRect().bottom"
    assert abs(page.evaluate(f"{gap} - {title}")) < 8  # right below its title on a scrolled phone page too
    opened.close()
    assert "keywordDrop" not in _menus(browser, _network(works, keywords=(region, sensor)), tmp_path / "own.html")[0]


def _paired(resources: tuple[schema.Resource, ...] = ()) -> graph_data.GraphData:
    """Return works that carry the first, the second, both or neither of two entries of every filter menu; the last has a method of its own."""
    sensor = schema.KeywordGroup(group="Sensor", terms=["radar", "lidar"], menu=True)
    keywords = (schema.KeywordGroup(group="Topics", terms=["cloud", "rain"]), sensor)
    held = {"Both": (True, True), "First": (True, False), "Second": (False, True), "Neither": (False, False)}

    def of(title: str, *entries: str) -> tuple[str, ...]:
        return tuple(entry for entry, has in zip(entries, held[title], strict=True) if has)

    works: dict[str, dict[str, Any]] = {}
    for title in held:
        cells = {"count": None, "mass": None} | dict.fromkeys(of(title, "count", "mass"), "B")
        works[title] = {"keywords": [*of(title, "cloud", "rain"), *of(title, "radar", "lidar")], "cells": cells}
    link = (graph_data.LinkView("Link", "https://example.org/x", None),)

    def fill(work: graph_data.WorkFacts) -> graph_data.WorkFacts:
        links = dict.fromkeys(of(work.title, "code", "weights"), link)
        tags = of(work.title, "DM", "GP") or ("ZZ",)
        return dataclasses.replace(work, pdf="a.pdf", method_tags=tags, code=links.get("code", ()), weights=links.get("weights", ()))

    graph = _changed(_network(works, resources, keywords), fill)
    families = (("DM", "Diffusion"), ("GP", "Gaussian process"), ("ZZ", "Other"))
    return dataclasses.replace(graph, vocabulary=dataclasses.replace(graph.vocabulary, method_families=families))


# Of one filter menu: the position of its switch, whether its title counts, the numbers at the given entries, its live result
# without its unit, and the drawn works.
_RULE = """([menu, entries]) => { const drop = document.querySelector(menu), inputs = entries.map(e => drop.querySelector(e)); return {
  rule: drop.querySelector('.ruleSwitch :checked').closest('label').textContent,
  chosen: Number((drop.querySelector('summary').textContent.match(/\\((\\d+)\\)$/) || [0, 0])[1]),
  numbers: inputs.map(i => i.closest('label')).map(l => Number((l.title.match(/· (\\d+) Arbeit/) || l.textContent.match(/(\\d+)\\)?$/))[1])),
  result: parseInt(drop.querySelector('[data-facet-result]').textContent),
  works: [...document.querySelectorAll('#nodes .node[data-kind=paper]')].map(n => n.dataset.id).sort()}; }"""


def test_every_filter_menu_has_one_switch_between_any_and_all_of_its_entries(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_paired(), tmp_path / "graph.html"))
    page = opened.page
    menus = {
        "#tagDrop": ('[value="DM"]', '[value="GP"]'),
        "#availabilityDrop": ('[value="code"]', '[value="weights"]'),
        "#matrixDrop0": ('[data-matrix-column="count"][value="B"]', '[data-matrix-column="mass"][value="B"]'),
        "#termDrop0": ('[data-kw="radar"]', '[data-kw="lidar"]'),
        "#keywordDrop": ('[data-kw="cloud"]', '[data-kw="rain"]'),
    }
    everything, either = ["Both", "First", "Neither", "Second"], ["Both", "First", "Second"]
    for menu, entries in menus.items():
        words = ("eine Zeile genügt", "alle Zeilen nötig") if menu == "#matrixDrop0" else ("eine genügt", "alle nötig")
        any_two = {"rule": words[0], "chosen": 2, "numbers": [2, 2], "result": 3, "works": either}
        all_two = {"rule": words[1], "chosen": 2, "numbers": [1, 1], "result": 1, "works": ["Both"]}
        start, other = (all_two, any_two) if menu == "#matrixDrop0" else (any_two, all_two)
        states = []
        for step in ("> summary", entries[0], entries[1], f".ruleSwitch label:has-text('{other['rule']}')", ".facetFoot button"):
            page.click(f"{menu} {step}")
            states.append(page.evaluate(_RULE, [menu, entries]))
        one = {"chosen": 1, "numbers": [2, 1] if start is all_two else [2, 2], "result": 2, "works": ["Both", "First"]}
        nothing = {"chosen": 0, "numbers": [2, 2], "result": 4, "works": everything}
        assert (menu, states) == (menu, [start | nothing, start | one, start, other, other | nothing])  # the reset keeps the switch
    page.click("#tagDrop > summary")  # its switch stands on «alle nötig»
    page.click('#tags [value="DM"]')
    page.click('#tags [value="ZZ"]')
    none = page.evaluate(_RULE, ["#tagDrop", ['[value="GP"]']])
    page.click("#clearEmptyFacets")  # the note stands for the methods alone too
    cleared = page.evaluate(_RULE, ["#tagDrop", ['[value="GP"]']])
    page.click("#tagDrop > summary")
    page.click('#tags [value="GP"]')
    page.focus("#tags .ruleSwitch :checked")
    page.keyboard.press("ArrowLeft")
    keyed = page.evaluate(_RULE, ["#tagDrop", ['[value="DM"]']])
    focused = page.evaluate("document.activeElement.closest('label').textContent")
    page.click("#keywordDrop > summary")
    page.click('#keywordDrop [data-kw="cloud"]')
    crossed = page.evaluate(_RULE, ["#keywordDrop", ['[data-kw="rain"]']])
    opened.close()
    assert (none["works"], none["numbers"], none["chosen"]) == ([], [0], 2)
    assert (cleared["works"], cleared["rule"], cleared["chosen"]) == (everything, "alle nötig", 0)
    assert (keyed["rule"], keyed["numbers"], keyed["works"], focused) == ("eine genügt", [2], ["Both", "Second"], "eine genügt")
    assert (crossed["works"], crossed["numbers"]) == (["Both"], [1])  # between menus every choice must fit


def test_the_methods_menu_lists_the_codes_and_names_them_on_hover_and_in_its_key(browser: "Browser", tmp_path: Path) -> None:
    graph = _paired()
    families = (("DM", "Diffusion model (generative)"), ("GP", "GP regression"), ("ZZ", "Jazz"))
    graph = dataclasses.replace(graph, vocabulary=dataclasses.replace(graph.vocabulary, method_families=families))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"))
    labels = opened.page.evaluate("[...document.querySelectorAll('#tags .tagList label')].map(l => [l.textContent.replace(/ \\d*$/, ''), l.title])")
    key = opened.page.evaluate("[...document.querySelectorAll('#tags .evidenceKey span')].map(s => s.textContent)")
    opened.close()
    assert labels == [list(family) for family in families]
    assert key == [" ".join(family) for family in families]


def test_a_resource_stays_with_a_work_that_has_every_required_method(browser: "Browser", tmp_path: Path) -> None:
    data = shared.project().resources["r1"]
    assert data.described_by is not None
    described = data.described_by.model_copy(update={"work": "First"})  # which has the first method alone
    link = schema.ResourceWorkLink(id="l1", work="Both", role="uses", reason="r", locator=shared.locator("verified"))
    shown = data.model_copy(update={"described_by": described, "work_links": [link]})
    opened = _Tab(browser, _write_page(_paired((shown,)), tmp_path / "graph.html"))
    drawn = "[...document.querySelectorAll('#nodes .node')].map(n => n.dataset.id).sort()"
    for step in ("> summary", '[value="DM"]', '[value="GP"]', ".ruleSwitch label:has-text('alle nötig')"):
        opened.page.click(f"#tagDrop {step}")
    nodes = opened.page.evaluate(drawn)
    opened.close()
    assert [node for node in nodes if node in {"Both", "First", "Second", "r1", "resource:r1"}] == [
        "Both",
        next(n for n in nodes if n.endswith("r1")),
    ]


@pytest.mark.parametrize(
    ("missing", "hint"),
    [((), "Suche: Leitfrage, Methode, Arbeit …"), (("question",), "Suche: Methode, Arbeit …"), (("question", "block"), "Suche: Arbeit …")],
)
def test_the_toolbar_names_only_the_kinds_the_project_has(browser: "Browser", tmp_path: Path, missing: tuple[str, ...], hint: str) -> None:
    graph = _network({"One": {}, "Two": {}})
    graph = dataclasses.replace(graph, nodes=tuple(node for node in graph.nodes if node.kind not in missing))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"))
    shown = (opened.page.locator("#search").get_attribute("placeholder"), opened.page.locator("#guidePicker").is_visible())
    opened.close()
    assert shown == (hint, "question" not in missing)


@pytest.mark.parametrize("held", [True, False])
def test_the_count_line_and_the_legend_name_resources_only_for_a_project_that_holds_some(browser: "Browser", tmp_path: Path, *, held: bool) -> None:
    project = shared.project()
    graph = graph_data.project_graph(dataclasses.replace(project, resources=project.resources if held else {}))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"))
    named = opened.page.evaluate("['#count', '#lineLegend', '#nodeLegend'].map(id => document.querySelector(id).textContent.includes('Ressource'))")
    opened.close()
    assert named == [held] * 3


def test_a_link_the_page_refuses_counts_neither_as_a_choice_nor_in_the_filter(browser: "Browser", tmp_path: Path) -> None:
    urls, second = {HUB: "/etc/weights", shared.KEYS[1]: "https://example.org/w"}, shared.KEYS[1]
    graph = graph_data.project_graph(shared.project())

    def weighted(shown: tuple[str, ...]) -> graph_data.GraphData:
        links = {key: (graph_data.LinkView("W", urls[key], "weights"),) for key in shown}
        nodes = (
            node if node.work is None else dataclasses.replace(node, work=dataclasses.replace(node.work, weights=links.get(node.id, ())))
            for node in graph.nodes
        )
        return dataclasses.replace(graph, nodes=tuple(nodes))

    assert "weights" not in _menus(browser, weighted((HUB,)), tmp_path / "refused.html")[1]
    opened = _Tab(browser, _write_page(weighted((HUB, second)), tmp_path / "graph.html"))
    opened.page.click("#availabilityTitle")
    count = opened.page.locator('#availabilityChoices label:has([value="weights"]) small').inner_text()
    opened.page.click('#availabilityChoices input[value="weights"]')
    kept = opened.page.evaluate("[...document.querySelectorAll('#nodes .node[data-kind=paper]')].map(n => n.dataset.id)")
    opened.close()
    assert (count, kept) == ("1", [second])


def test_search_ranks_a_title_before_every_other_hit_and_enter_opens_it(browser: "Browser", tmp_path: Path) -> None:
    title = "Cloud coverage from radar signals"
    works = {
        title: {"year": 2015},
        "Radar echoes": {"year": 2024, "authors": ["Ann Cloud"]},
        "Signals": {"year": 2025, "keywords": ["cloud", "radar"]},
    }
    changes = {"description": "Recordings: cloud coverage from radar signals", "described_by": None, "work_links": []}
    data = shared.project().resources["r1"].model_copy(update=changes)
    opened = _Tab(browser, _write_page(_network(works, (data,)), tmp_path / "graph.html"))
    page = opened.page
    page.fill("#search", "radar cloud")
    order = page.evaluate("[...document.querySelectorAll('#matches button')].map(b => [b.dataset.find, b.querySelector('small').textContent])")
    page.fill("#search", "Cloud coverage fr")
    page.press("#search", "Enter")
    selected = page.evaluate("S.sel")
    page.fill("#search", "ann 2024")  # a given name and the year
    given = page.evaluate("[...document.querySelectorAll('#matches button')].map(b => b.dataset.find)")
    opened.close()
    assert given == ["Radar echoes"]
    expected = [title, "Radar echoes", "resource:r1", "Signals"]  # the title, then an author, then a description and keywords in the present order
    assert ([find for find, _ in order], selected) == (expected, title)
    assert [caption for find, caption in order if find in works] == ["Cite0 (2015)", "Cite1 (2024)", "Cite2 (2025) · cloud · radar"]


def test_escape_closes_an_open_menu_first_wherever_the_focus_is_and_clears_the_search_without_one(tab: _Tab) -> None:
    page, seen = tab.page, []
    page.fill("#search", "a")
    for place, keys in (("#search", ["Escape"]), ("#mapKeys [data-legend-node]", ["Tab", "Escape"])):  # a legend entry reached by key shows a preview
        page.locator(".toolbar details.drop > summary:visible").first.click()
        page.focus(place)
        for key in keys:
            page.keyboard.press(key)
        seen.append((page.locator(".toolbar details.drop[open]").count(), page.input_value("#search")))
    page.focus("#search")
    page.keyboard.press("Escape")
    assert (seen, page.input_value("#search")) == ([(0, "a"), (0, "a")], "")


def test_an_implementation_without_an_assignment_opens_its_work(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_incomplete("no assignments"), tmp_path / "graph.html"))
    opened.page.fill("#search", "idea")
    kind = opened.page.locator("#matches button").first.get_attribute("data-kind")
    opened.page.press("#search", "Enter")
    selected = opened.page.evaluate("[S.sel, document.querySelectorAll('#nodes .node.active').length]")
    opened.close()
    assert (kind, selected) == ("idea", [HUB, 1])


def test_the_question_menu_shows_each_description_that_differs_from_the_name(browser: "Browser", tmp_path: Path) -> None:
    project = shared.project()
    same = schema.GuidingQuestion(id="T2", name="Open", task="Other", description="Open")
    taxonomy = dataclasses.replace(project.taxonomy, guiding_questions=(*project.taxonomy.guiding_questions, same))
    graph = graph_data.project_graph(store.Project(project.settings, taxonomy, project.works, project.resources))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"))
    page = opened.page
    page.click("#guideTrigger")
    entries = page.evaluate(
        "[...document.querySelectorAll('#guideChoices [role=option]')].slice(1).map(o => [...o.children].map(c => c.textContent))"
    )
    page.locator("#guideChoices [role=option]").nth(1).click()
    closed = page.locator("#guideTrigger").inner_text()
    hover = page.evaluate("document.querySelector('#nodes .node[data-id=\"question:T1\"] title').textContent")
    opened.close()
    assert (entries, closed) == ([["Guide", "Guide text"], ["Open"]], "Guide")
    assert "Guide · Guide text" in hover


# The visible rows of the table of the most used works: title, then what the three counts show.
_USED = """() => [...document.querySelectorAll('.usedWorks tbody tr')].map(
  r => [r.querySelector('b').textContent, ...[...r.querySelectorAll('td')].slice(0, 3).map(c => c.textContent)])"""


def test_the_table_of_the_most_used_works_ranks_by_others_and_follows_the_filters(browser: "Browser", tmp_path: Path) -> None:
    works = {
        "Base": {"year": 2010, "authors": ["Bo Lind", "Ada Müller"], "keywords": ["cloud"]},
        "Other": {"year": 2015, "authors": ["Cy Roe"]},
        "Third": {"cluster": "c2", "authors": ["Bea Müller"]},
        "One": {"authors": ["A.-B. Muller"], "keywords": ["cloud"], "relations": [("cites", "Base"), ("uses", "Base"), ("compares", "Other")]},
        "Two": {"authors": ["Di Poe", "Al Müller"], "relations": [("adopts", "Base")]},
        "Three": {"relations": [("cites", "Base"), ("compares", "Base"), ("cites", "Other")]},
        "Four": {"cluster": "c2", "authors": ["", "ADA MULLER"], "relations": [("cites", "Base"), ("extends", "Third")]},
    }
    # Built on, compared, cited; a user with a common author stands apart and does not rank. «A.-B.» may be Ada, Al is not.
    base, other, third = ["Base", "1 + 1 eigene", "1", "0 + 1 eigene"], ["Other", "0", "1", "1"], ["Third", "1", "0", "0"]
    opened = _Tab(browser, _write_page(_network(works), tmp_path / "graph.html"))
    page = opened.page
    assert page.locator(".usedWorks").get_attribute("open") is None
    page.click(".usedWorks > summary")
    sorted_by = "[...document.querySelectorAll('.usedWorks th[aria-sort]')].map(c => [c.textContent, c.getAttribute('aria-sort')])"
    shown, direction = [page.evaluate(_USED)], [page.evaluate(sorted_by)]
    for column in ("cites", "cites", "title", "title", "year"):
        page.click(f'[data-used-sort="{column}"]')
        shown.append(page.evaluate(_USED))
    direction.append(page.evaluate(sorted_by))
    themes = page.evaluate("[...document.querySelectorAll('.usedWorks tbody tr')].map(r => r.lastElementChild.textContent)")
    page.click('.usedWorks [data-val="Other"]')
    selected = page.evaluate("S.sel")
    page.click("#home")
    page.click('.clusterJump:has-text("Other cluster")')
    isolated = page.evaluate(_USED)
    page.click("#home")
    page.click("#keywordTitle")
    page.click('#keywordChoices input[data-kw="cloud"]')
    filtered = page.evaluate(_USED)
    opened.close()
    assert shown == [
        [base, third, other],
        [other, base, third],
        [base, third, other],
        [base, other, third],
        [third, other, base],
        [third, other, base],
    ]
    assert direction == [[["bauen darauf auf", "descending"]], [["Jahr", "descending"]]]
    assert themes == ["Other cluster", "Cluster", "Cluster"]
    assert (selected, isolated, filtered) == ("Other", [third], [["Base", "0 + 1 eigene", "0", "0"]])


def test_a_most_used_work_unfolds_to_the_connections_its_numbers_count(browser: "Browser", tmp_path: Path) -> None:
    works = {
        "Base": {"year": 2010},
        "Old": {"year": 2015, "relations": [("cites", "Base"), ("uses", "Base")]},
        "New": {"year": 2024, "relations": [("extends", "Base"), ("cites", "Old")]},
        "Rival": {"year": 2020, "relations": [("compares", "Base")]},
    }
    opened = _Tab(browser, _write_page(_network(works), tmp_path / "graph.html"))
    page = opened.page
    page.click(".usedWorks > summary")
    row, links = page.locator('[data-used-work="Base"]'), page.locator(".usedWorks .usedLinks")
    toggle, columns = row.locator(".usedToggle"), "[...document.querySelectorAll('.usedWorks thead th')].map(c => c.getBoundingClientRect().x)"
    closed, before = (toggle.get_attribute("aria-expanded"), links.count()), page.evaluate(columns)
    row.locator("td").last.click()  # anywhere on the row, not only on its arrow
    read = """() => [...document.querySelectorAll('.usedLinks .typeGroup')].map(
        g => [g.dataset.type, g.open, ...[...g.querySelectorAll('.usedLink > summary b')].map(b => b.textContent)])"""
    unfolded = page.evaluate(read)
    page.locator(".usedLinks .typeGroup > summary").first.click()
    page.locator(".usedLink > summary").first.click()
    page.locator(".usedLink > summary > span").nth(1).evaluate("text => { text.textContent = 'long '.repeat(200); }")
    after = page.evaluate(columns)
    quote = page.locator(".usedLink[open] q").first.is_visible()
    page.locator(".usedLink[open] .ev button").first.click()  # to the work and back: the row is still unfolded
    selected = page.evaluate("[S.sel, ...[...document.querySelectorAll('#info .focusedEvidence, #info .focusedEvidence details')].map(d => d.open)]")
    page.click("#home")
    kept = [page.evaluate(read), page.locator(".usedLink[open] > summary b").all_text_contents()]
    page.locator(".usedLinks .typeGroup > summary").nth(1).click()
    page.click('[data-used-sort="year"]')
    sorted_ = [group[1] for group in page.evaluate(read)]
    page.locator(".usedLink[open] > summary").click()
    page.click('[data-used-sort="year"]')
    shut = page.locator(".usedLink[open]").count()
    toggle.click()
    gone = links.count()
    opened.close()
    assert closed == ("false", 0)
    assert unfolded == [["extends", False, "New", "Old"], ["compares", False, "Rival"]]
    assert after == before  # what unfolds never moves a column
    assert (kept, sorted_, shut) == ([[["extends", True, "New", "Old"], unfolded[1]], ["New"]], [True, True], 0)  # as left, until it is closed
    assert (quote, selected, gone) == (True, ["New", False, False, False, False], 0)  # a node's connections start folded, too


def test_the_outline_leads_from_each_question_over_its_groups_and_blocks_to_the_works(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_incomplete("none"), tmp_path / "graph.html"))
    page = opened.page
    page.click(".guideOutline > summary")
    page.evaluate("document.querySelectorAll('.guideOutline .outlineRow').forEach(row => { row.open = true; })")
    read = """() => [...document.querySelectorAll('.guideOutline .outlineRow, .guideOutline .outlineLeaf')].map(row => [
        ...['.outlineName button', '.outlineName small'].map(part => row.querySelector(part).textContent),
        [...row.querySelectorAll(':scope > .outlineWorks > button')].map(work => work.dataset.val)])"""
    rows = page.evaluate(read)
    page.locator('.guideOutline [data-val="block:A001"]').click()
    selected = page.evaluate("S.sel")
    page.click("#home")
    kept = page.locator(".guideOutline .outlineRow[open]").count()
    page.click('[data-legend-rel="belongs"]')  # a block whose connections are hidden has nothing to unfold
    bare = page.evaluate(read)
    page.click('[data-legend-rel="task"]')
    gone = page.locator(".guideOutline").count()
    opened.close()
    assert rows == [["Guide", "1 Baustein · 1 Arbeit", []], ["Group", "1 Baustein · 1 Arbeit", []], ["Block", "1 Arbeit", [HUB]]]
    assert (selected, kept) == ("block:A001", 3)
    assert bare == [["Guide", "1 Baustein · 0 Arbeiten", []], ["Group", "1 Baustein · 0 Arbeiten", []], ["Block", "0 Arbeiten", []]]
    assert gone == 0


def test_the_boxes_of_a_question_a_group_and_a_block_unfold_step_by_step_to_the_passages(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_incomplete("none"), tmp_path / "graph.html"))
    page = opened.page
    read = """() => [...document.querySelectorAll('#info .outlineRow')].map(row => [
        row.open, row.querySelector('.outlineName button').textContent,
        [...row.querySelectorAll(':scope > .outlineWorks > button')].map(work => work.textContent)])"""
    page.click(".guideOutline > summary")
    boxes = []
    for name in ("Guide", "Group"):
        page.locator(".guideOutline .outlineName button", has_text=name).first.click()
        boxes.append(page.evaluate(read))
        page.click("#home")
        page.evaluate("document.querySelectorAll('.guideOutline .outlineRow').forEach(row => { row.open = true; })")
    label = page.evaluate("id => D.paperLabels[id].title + originalWorks[id].cite", HUB)
    page.locator('.guideOutline [data-val="block:A001"]').click()
    works, row = page.locator("#info .infobox > .boxFold"), page.locator(f'#info [data-source-work="{HUB}"]')
    folded = [works.get_attribute("open"), row.get_attribute("open"), works.locator(".branchCount").inner_text()]
    works.locator("summary").first.click()
    gist = row.locator(".workGist").inner_text()
    row.locator(".workGist").click()
    passage = row.locator(".workPassage").first
    shown = (row.locator(".workGist").is_visible(), passage.locator(".workPassageName").count(), passage.locator("q").first.is_visible())
    opened.close()
    block = [False, "Block", [label]]  # nothing but its name and citation stands in the button of a work
    assert boxes == [[[False, "Group", []], block], [block]]
    assert (folded, gist, shown) == ([None, None, "1"], "Idea fehlt", (True, 0, True))  # the text beside the work stays and is not repeated


def test_ways_to_the_same_group_are_joined_and_the_text_beside_a_work_stays_when_it_unfolds(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_incomplete("none"), tmp_path / "graph.html"))
    page = opened.page
    ways = """ways => { const kept = methodPaths['question:T1'], box = document.createElement('div'); methodPaths['question:T1'] = ways;
        box.innerHTML = belongsTo('block:A001'); methodPaths['question:T1'] = kept;
        return [...box.querySelectorAll('.branchTrail')].map(row => [!!row.querySelector('.branchJoin'),
            ...[...row.querySelectorAll('button')].map(step => step.dataset.val)]); }"""
    top, sub, block = "group:M1", "group:M2", "block:A001"
    named = [page.evaluate(ways, given) for given in ([[top, block]], [[top, block], [sub, block]], [[top, sub, block], [sub, block]])]
    page.evaluate("selectApproach('block:A001')")
    page.locator("#info .boxFold > summary").click()
    gist = page.locator("#info .workGist").first
    read = """e => { const row = e.closest('.workSourceRow').getBoundingClientRect(), box = e.getBoundingClientRect();
        return [box.x - row.x, box.y - row.y]; }"""
    spots = [gist.evaluate(read)]
    gist.click()
    spots.append(gist.evaluate(read))
    lines = page.locator("#info .workPassage").first
    left = page.evaluate("[...document.querySelectorAll('#info .workGist, #info .workPassage')].slice(0, 2).map(e => e.getBoundingClientRect().x)")
    text = lines.inner_text()
    opened.close()
    question = "question:T1"
    assert named == [[[False, question, top]], [[False, question, top], [False, question, sub]], [[True, question, top, question, sub]]]
    assert spots[0] == spots[1]
    assert abs(left[0] - left[1]) < 1
    assert ("Idea" in text, "How text" in text, text.count("Sec. 1")) == (False, True, 1)  # neither the name nor the place stands there twice


def test_a_list_of_works_stands_in_columns_of_one_width(browser: "Browser", tmp_path: Path) -> None:
    works = {f"Work {i}" + " long" * i: {} for i in range(9)}  # no two names of one width
    opened = _Tab(browser, _write_page(_network(works), tmp_path / "graph.html"))
    opened.page.evaluate("showPlace('c1')")
    opened.page.locator("#info .boxFold > summary").first.click()
    spots = opened.page.evaluate(
        "[...document.querySelectorAll('#info .workGrid > button')].map(b => b.getBoundingClientRect()).map(b => [b.x, b.y])"
    )
    opened.close()
    row = [x for x, y in spots if y == spots[0][1]]
    assert 1 < len(row) < len(spots)
    assert {x for x, _ in spots} == set(row)  # every further row begins where the first one does


def test_a_work_names_the_author_groups_behind_its_foreign_users_only_when_they_are_fewer(browser: "Browser", tmp_path: Path) -> None:
    works = {
        "Base": {"authors": ["Bo Lind"]},
        "Apart": {"authors": ["Cy Roe"]},
        "One": {"authors": ["Di Poe"], "relations": [("extends", "Base"), ("extends", "Apart")]},
        "Two": {"authors": ["Ed Fox"], "cluster": "c2", "relations": [("uses", "Base"), ("extends", "Apart")]},
        "Link": {"authors": ["Ed Fox", "Di Poe"], "relations": [("extends", "Base")]},  # joins the two before it
        "Nameless": {"relations": [("extends", "Base")]},
        "Own": {"authors": ["Bo Lind"], "relations": [("extends", "Base")]},
        "Citing": {"authors": ["Di Poe"], "relations": [("cites", "Base")]},
    }
    opened = _Tab(browser, _write_page(_network(works), tmp_path / "graph.html"))
    opened.page.evaluate("isolateCluster('c1')")  # hides one of the users, which still counts
    lines = []
    for title in ("Base", "Apart"):
        opened.page.evaluate(f"selectPaper('{title}')")
        lines.append(opened.page.locator("#info [data-author-groups]").all_text_contents())
    opened.close()
    assert lines == [["4 fremde Arbeiten bauen darauf auf, aus 2 Autorengruppen"], []]


def _star() -> graph_data.GraphData:
    """Return a method that 25 works cite and a survey that cites these 25, every work in the second of two tiers."""
    names = [f"W{i}" for i in range(25)]
    works = {"Method": {}, "Survey": {"relations": [("cites", name) for name in names]}}
    works |= {name: {"relations": [("cites", "Method")]} for name in names}
    graph = _changed(_network(works), lambda work: dataclasses.replace(work, tier="B"))
    return dataclasses.replace(graph, vocabulary=dataclasses.replace(graph.vocabulary, tiers=(("A", "First", True), ("B", "Second", False))))


def test_a_long_table_of_the_most_used_works_shows_its_first_rows_until_all_are_asked_for(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_star(), tmp_path / "graph.html"))
    page = opened.page
    page.click(".usedWorks > summary")
    rows, more = page.locator(".usedWorks tbody tr"), page.locator(".usedWorks [data-used-all]")
    seen = [(rows.count(), more.text_content(), more.get_attribute("aria-expanded"))]
    first = page.evaluate(_USED)[0]
    for _ in range(2):
        more.click()
        seen.append((rows.count(), more.text_content(), more.get_attribute("aria-expanded")))
    focused = page.evaluate("document.activeElement.hasAttribute('data-used-all')")
    opened.close()
    assert (first, focused) == (["Method", "0", "0", "25"], True)
    assert seen == [(20, "Alle zeigen 26", "false"), (26, "Weniger zeigen 20", "true"), (20, "Alle zeigen 26", "false")]


def test_a_disc_grows_with_the_works_that_use_it_and_shrinks_more_slowly_than_the_map(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_star(), tmp_path / "graph.html"), width=390)
    seen = """scale => { cameraTo(scale * nativeZoom(), S.cam.x, S.cam.y);
      const width = id => document.querySelector(`#nodes .node[data-id='${id}'] .nshape`).getBBox().width;
      const grown = id => document.querySelector(`#nodes .node[data-id='${id}'] .nshape`).transform.baseVal.consolidate().matrix.a;
      const rings = [...document.querySelectorAll('.yearTierRing')].map(c => [2 * Math.PI * c.getAttribute('r') * scale,
   c.getAttribute('stroke-dasharray')]);
      return {radii: ['Method', 'Survey'].map(id => width(id) / 2), grown: grown('Survey'),
        dashes: rings.map(([turn, dash]) => dash === 'none' ? 0 : turn / dash.split(' ').reduce((sum, part) => sum + Number(part), 0))}; }"""
    far, half, near = (opened.page.evaluate(seen, scale) for scale in (0.1, 0.5, 2))
    first = opened.page.evaluate("document.querySelector('#nodes .node').dataset.id")
    opened.close()
    assert far["radii"] == pytest.approx([28, 12], abs=0.1)  # the most used work and one no work uses, in map units
    assert first == "Method"  # the largest disc lies below the others
    assert (far["grown"] > half["grown"] > 1, near["grown"]) == (True, 1)
    assert far["grown"] * 0.1 < half["grown"] * 0.5  # still smaller on the screen the further out
    assert set(far["dashes"]) == {0}  # far out a whole ring, closer whole dashes
    assert all(count >= 6 and count == pytest.approx(round(count)) for view in (half, near) for count in view["dashes"])


# The names on the map that cover a disc, a full label, a theme name, the map's buttons or each other; a box is higher than its letters.
_COVERED = """() => { const box = (el, trim = 1.5) => { const b = el.getBoundingClientRect();
    return {x: b.x + trim, y: b.y + trim, w: b.width - 2 * trim, h: b.height - 2 * trim}; };
  const names = [...document.querySelectorAll('.shortName')].map(el => [el.textContent, box(el)]);
  const others = [...[...document.querySelectorAll('.node .nshape')].map(el => box(el, .15 * el.getBoundingClientRect().width)),  // not its edge
    ...[...document.querySelectorAll('.nlabel, #clusterBands text, #subregionCaptions text, .mapCorner')].map(el => box(el))];
  const covers = ([, a], i) => [...others, ...names.slice(i + 1).map(([, b]) => b)].some(b => intersection(a, b) > 0);
  return names.filter(covers).map(([name]) => name); }"""


def test_short_names_stand_beside_the_works_only_while_nine_of_ten_have_room(browser: "Browser", tmp_path: Path) -> None:
    works = {"FNO · Fourier Neural Operator": {}, "A title that gives the work no term": {}, "GNN · First": {"year": 2021}}
    works["Cite3, 2020: Words · More"] = {}
    seen = """([scale, chosen, layout]) => { setMapLayout(layout); selectPaper(chosen, {force: true}); fitAll(); cameraTo(scale, S.cam.x, S.cam.y);
      const drawn = [...document.querySelectorAll('.nlabel')].filter(text => text.getBoundingClientRect().width);
      return [Object.fromEntries([...document.querySelectorAll('.shortName')].map(t => [t.parentNode.dataset.id, t.textContent])),
        drawn.map(text => text.closest('.node').dataset.id)]; }"""
    cut = """() => { cameraTo(.45, S.cam.x, S.cam.y);
      const work = scene.nodes.find(n => papers[n.id]), view = cameraView();
      cameraTo(.45, work.x - view.width / 2 + 1 / physicalScale(), S.cam.y);  // a work just inside the right edge
      const map = svg.getBoundingClientRect(), drawn = [...document.querySelectorAll('.shortName')].map(text => text.getBoundingClientRect());
      return [drawn.length > 0, drawn.filter(box => box.left < map.left - .5 || box.right > map.right + .5).length]; }"""
    beside = """() => { clearSelection(); cameraTo(.45, S.cam.x, S.cam.y);
      const box = [...document.querySelectorAll('.shortName')].find(t => t.textContent.startsWith('FNO')).getBoundingClientRect();
      return [box.x + box.width / 2, box.y + box.height / 2]; }"""
    found, covered, at_the_edge, opened_by_name = {}, {}, {}, {}
    for term, count in (("M", 9), ("A model with a long name ", 50)):  # 50 are too many in every font a computer may have
        others = {f"{term}{i} · Words": {} for i in range(count)}
        opened = _Tab(browser, _write_page(_network(works | others), tmp_path / "graph.html"))
        for view in ((1, "clusters"), (0.45, "clusters"), (0.45, "radial")):
            found[term, *view] = opened.page.evaluate(seen, [view[0], "GNN · First", view[1]])
            covered[term, *view] = opened.page.evaluate(_COVERED)
        opened.page.evaluate("setMapLayout('clusters')")
        if term == "M":
            opened.page.mouse.click(*opened.page.evaluate(beside))
            opened_by_name[term] = opened.page.evaluate("S.sel")
        at_the_edge[term] = opened.page.evaluate(cut)
        opened.close()
    names = {"FNO · Fourier Neural Operator": "FNO · Cite0 2020", "A title that gives the work no term": "A title that gives the… · Cite1 2020"}
    names |= {"GNN · First": "GNN · Cite2 2021", "Cite3, 2020: Words · More": "Cite3, 2020: Words"}
    names |= {f"M{i} · Words": f"M{i} · Cite{i + 4} 2020" for i in range(9)}
    for layout in ("clusters", "radial"):
        assert found["M", 0.45, layout] == [names, []]  # the chosen work, too, needs no unreadable label
        assert found["A model with a long name ", 0.45, layout] == [{}, ["GNN · First"]]  # no room for nine of ten: none, not a choice of some
    assert set(map(tuple, covered.values())) == {()}
    assert at_the_edge["M"] == [True, 0]
    assert opened_by_name["M"] == "FNO · Fourier Neural Operator"  # a click on the name, not only on the disc
    assert found["M", 1, "clusters"][0] == {}  # the full labels are readable


def test_the_works_names_give_way_to_a_theme_name_the_bar_of_a_selection_moves(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_five_regions(), tmp_path / "graph.html"), width=800)
    click = """index => {  // the map moved so that this theme's name lies where the bar of a selection comes
      const name = () => document.querySelectorAll('#clusterBands [data-region] text')[index].getBoundingClientRect();
      S.sel = scene.ids[0]; highlight(); const bar = $('#readout').getBoundingClientRect();
      S.sel = null; highlight(); fitAll(); cameraTo(1, S.cam.x, S.cam.y);
      const from = name(), scale = physicalScale(), middle = box => [box.x + box.width / 2, box.y + box.height / 2];
      const [x, y] = middle(from).map((value, axis) => (value - middle(bar)[axis]) / scale);
      cameraTo(1, S.cam.x + x, S.cam.y + y); const before = name().y;
      S.sel = scene.ids[0]; highlight(); return name().y !== before; }"""
    seen = [(opened.page.evaluate(click, index), opened.page.evaluate(_COVERED)) for index in range(5)]
    opened.close()
    assert seen == [(True, [])] * 5


def test_an_arrow_head_ends_just_outside_the_shape_its_link_leads_to_at_every_scale(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(graph_data.project_graph(shared.project()), tmp_path / "graph.html"))
    tips = """scale => { cameraTo(scale * nativeZoom(), S.cam.x, S.cam.y);
      const head = Number(document.querySelector('#defs marker').getAttribute('markerWidth'));
      return [...document.querySelectorAll('#paths .netedge')].map(line => {
        const end = line.getPointAtLength(line.getTotalLength()), node = scene.nodes.find(n => n.id === line.dataset.to);
        const shape = nodeEls.get(node.id).querySelector('.nshape'), drawn = shape.transform.baseVal.consolidate().matrix.inverse();
        const held = Math.hypot(end.x - node.x, end.y - node.y), tip = held - HEAD_HELD * head;
        const inside = far => { const place = svg.createSVGPoint();
          place.x = node.x + (end.x - node.x) * far / held; place.y = node.y + (end.y - node.y) * far / held;
          return shape.isPointInFill(place.matrixTransform(drawn)); };
        return [shapeOf(node.id), inside(tip), inside(tip - Math.max(2.5, 3 / scale))]; }); }"""
    seen = {scale: opened.page.evaluate(tips, scale) for scale in (0.15, 0.6, 2)}
    opened.close()
    assert {shape for shape, *_ in seen[2]} >= {"circle", "diamond", "square"}
    assert all((covered, near) == (False, True) for rows in seen.values() for _, covered, near in rows)


def test_the_tier_ring_row_of_the_legend_switches_the_rings_off_and_on(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_tiered(("A", "B")), tmp_path / "graph.html"))
    switch, seen = opened.page.locator("#nodeLegend [data-tier-rings]"), []
    for _ in range(3):
        seen.append((switch.get_attribute("aria-pressed"), opened.page.locator(".yearTierRing").count() > 0))
        switch.click()
    opened.close()
    assert seen == [("true", True), ("false", False), ("true", True)]


def test_a_dragged_node_reroutes_only_its_own_edges_and_the_whole_network_button_puts_it_back(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(graph_data.project_graph(shared.project()), tmp_path / "graph.html"))
    page = opened.page
    disc = f"#nodes .node[data-id='{HUB}'] .nshape"
    place = f"""async () => {{ for (let i = 0; i < 3; i++) await new Promise(done => requestAnimationFrame(done));
      const c = document.querySelector("{disc}"); return ['cx', 'cy'].map(a => Number(c.getAttribute(a))); }}"""
    routes = "Object.fromEntries(scene.wires.map(({e, route}) => [e.id, route.d]))"
    own = page.evaluate(f"scene.edges.filter(e => [e.a, e.b].includes('{HUB}')).map(e => e.id)")
    computed, panned, dragged, rerouted = {}, {}, {}, {}
    for layout in ("clusters", "radial"):
        page.click(f'[data-map-layout="{layout}"]')
        computed[layout] = page.evaluate(place)
        for moved, select in ((panned, ""), (dragged, f"selectPaper('{HUB}')")):
            page.evaluate(select)
            page.evaluate(place)  # the selection is drawn
            box = page.locator(disc).bounding_box()
            assert box is not None
            x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
            before = page.evaluate(routes)
            page.mouse.move(x, y)
            page.mouse.down()
            page.mouse.move(x + 60, y + 40, steps=3)
            page.mouse.up()
            moved[layout] = page.evaluate(place)
            rerouted[layout, moved is dragged] = {edge for edge, path in page.evaluate(routes).items() if path != before[edge]}
        page.evaluate("(clearSelection(), paintNetwork(), updateDetail())")
    page.click("#home")  # in the radial view, for both maps
    back = {"radial": page.evaluate(place)}
    page.click('[data-map-layout="clusters"]')
    back["clusters"] = page.evaluate(place)
    baked = page.evaluate("bakedWires().size === scene.edges.length")
    opened.close()
    assert panned == computed  # a node that is not selected stays in its place: the drag moves the map
    assert all(dragged[layout] != computed[layout] for layout in computed)
    assert (rerouted["clusters", False], rerouted["clusters", True]) == (set(), set(own))  # the radial map routes all anew
    assert (back, baked) == (computed, True)  # the build-time routes fit again


def test_a_special_case_of_a_block_is_a_connection_like_the_other_steps_of_the_methods(browser: "Browser", tmp_path: Path) -> None:
    project = _project()
    general, special = project.taxonomy.building_blocks
    case = schema.HierarchyChild(child=special.id, detail="A narrower <b>rule</b>.", evidence=["B1"])
    taxonomy = dataclasses.replace(project.taxonomy, building_blocks=(general.model_copy(update={"hierarchy": [case]}), special))
    hub = project.works[HUB]
    idea = hub.implementations[0]
    idea = idea.model_copy(update={"assignments": [schema.Assignment(block=block.id, question="T1") for block in (general, special)]})
    works = {**project.works, HUB: hub.model_copy(update={"implementations": [idea]})}
    graph = graph_data.project_graph(store.Project(project.settings, taxonomy, works, project.resources))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"))
    page = opened.page
    drawn = "scene.edges.filter(e => e.t === 'task').map(e => [e.a, e.b])"
    row = """id => { selectApproach(id); const rows = [...document.querySelectorAll('#info [data-type=task] .ev')];
        return rows.map(row => [row.closest('[data-direction]').dataset.direction,
            ...[...row.querySelectorAll('.relationEnds button')].map(button => button.dataset.val),
            row.querySelector('p').textContent, row.querySelector('.methodEvidence button').dataset.val]); }"""
    before = page.evaluate(drawn)
    shown = [page.evaluate(row, f"block:{block.id}") for block in (general, special)]
    page.evaluate("S.types.delete('task'); makeScene()")
    after = page.evaluate(drawn)
    opened.close()
    step = ["block:A001", "block:A999"]
    assert (before, after) == ([step], [])  # the legend's switch of this kind of connection hides it, too
    assert shown == [[[side, *step, "A narrower <b>rule</b>.", HUB]] for side in ("out", "in")]


def test_a_chosen_question_group_or_block_lights_all_it_holds_down_to_the_works(browser: "Browser", tmp_path: Path) -> None:
    project = _project()
    general, special = project.taxonomy.building_blocks
    case = schema.HierarchyChild(child=special.id, detail="A narrower rule.", evidence=["B1"])
    umbrella = schema.BuildingBlock(id="A500", name="Umbrella", description="Only its special case is assigned", hierarchy=[case])
    first = project.taxonomy.guiding_questions[0]
    taxonomy = dataclasses.replace(
        project.taxonomy,
        guiding_questions=(first, first.model_copy(update={"id": "T2", "name": "Next"})),  # two questions may word their task alike
        method_groups=(
            schema.MethodGroup(id="G1", name="Group", description="d", guides=["T1", "T2"], members=[general.id]),
            schema.MethodGroup(id="G2", name="Wide", description="d", guides=["T2"], members=[umbrella.id]),
        ),
        building_blocks=(general.model_copy(update={"hierarchy": [case]}), umbrella, special),
    )
    idea, works = project.works[HUB].implementations[0], dict(project.works)
    extra = "2022_Case_Work"
    works[extra] = works[shared.KEYS[1]].model_copy(update={"key": extra, "legacy_id": "P3"})
    for key, block, question in ((shared.KEYS[1], general.id, "T2"), (extra, special.id, "T2")):
        steps = [schema.Assignment(block=block, question=question)]
        works[key] = works[key].model_copy(update={"implementations": [idea.model_copy(update={"legacy_id": key, "assignments": steps})]})
    graph = graph_data.project_graph(store.Project(project.settings, taxonomy, works, {}))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"), width=1000)  # no label is readable far out, and every name has room
    lit = """([choose, id, scale = .3]) => { choose === 'question' ? chooseTopic(id) : selectApproach(id);
        S.fit.w *= 2; S.fit.h *= 2; cameraTo(scale * nativeZoom(), S.cam.x, S.cam.y);  // the same scale in every font
        const lit = scene.ids.filter(id => !nodeEls.get(id).classList.contains('r2dim')).sort();
        const shown = (id, text) => [...nodeEls.get(id).querySelectorAll(text)].some(text => text.getBoundingClientRect().width);
        return [lit, scene.ids.filter(id => shown(id, '.nlabel')).sort(), scene.ids.filter(id => shown(id, '.shortName')).sort()]; }"""
    chosen = ("question:T1", "question:T2", "group:G1", "group:G2", "block:A001")
    beside = [opened.page.evaluate(lit, ["question", "question:T2"])[2], opened.page.evaluate(_COVERED)]
    mixed = opened.page.evaluate(lit, ["question", "question:T2", 0.5])[1:], opened.page.evaluate(_COVERED)  # questions and works readable
    opened.page.evaluate("""() => { const name = nodeEls.get('group:G2').querySelector('.shortName').getBBox();  // a readable label in its place
        const label = nodeEls.get('question:T1').querySelector('.nlabel');
        scene.labelMap.get('question:T1').box = {x: name.x, y: name.y, w: name.width, h: name.height};
        label.textContent = 'Here'; label.setAttribute('x', name.x + name.width / 2); label.setAttribute('y', name.y + name.height); r2Labels(); }""")
    beside_a_label = opened.page.evaluate(_COVERED)
    opened.page.evaluate("shortNames.clear()")  # as where they find no room
    seen = {node: opened.page.evaluate(lit, [node.partition(":")[0], node]) for node in chosen}
    opened.page.evaluate("clearSelection(); paintNetwork()")
    left = opened.page.locator(".shortName").count()
    opened.close()
    found = {node: nodes for node, (nodes, *_) in seen.items()}
    works_of = {node: [key for key in nodes if key in works] for node, nodes in found.items()}
    assert {node: labels for node, (_, labels, _) in seen.items()} == works_of  # a lit work carries its name also far out
    # Every other lit node has its name at the size of the works' names, but for the chosen one, which the bar below the map names.
    named = {node: [key for key in nodes if key not in works and key != node] for node, nodes in found.items()}
    assert ({node: names for node, (*_, names) in seen.items()}, left) == (named, 0)
    assert beside == [sorted([*works, *named["question:T2"]]), []]  # clear of the works' names
    assert (mixed[0][0], "group:G2" in mixed[0][1], mixed[1], beside_a_label) == (sorted(["question:T1", "question:T2", *works]), True, [], [])
    second, both = shared.KEYS[1], ["block:A001", "block:A999"]
    assert found == {
        "question:T1": [HUB, "block:A001", "group:G1", "question:T1"],
        "question:T2": [second, extra, "block:A001", "block:A500", "block:A999", "group:G1", "group:G2", "question:T2"],  # the works that answer it
        "group:G1": [HUB, second, extra, *both, "group:G1", "question:T1", "question:T2"],
        "group:G2": [extra, "block:A500", "block:A999", "group:G2", "question:T2"],  # through a special case alone
        "block:A001": [HUB, second, extra, *both, "group:G1"],
    }


@pytest.mark.parametrize(("special", "near"), [(False, ["block:A002"]), (True, ["block:A001", "block:A002"])], ids=["alone", "special case"])
def test_an_unused_block_found_by_search_opens_its_neighbourhood(browser: "Browser", tmp_path: Path, *, special: bool, near: list[str]) -> None:
    opened = _Tab(browser, _write_page(_incomplete("unused parts", special=special), tmp_path / "graph.html"))
    page = opened.page
    page.fill("#search", "unused member")
    page.press("#search", "Enter")
    page.click("#localMode")
    drawn = "[...document.querySelectorAll('#nodes .node')].map(n => n.dataset.id)"
    local = page.evaluate(f"[S.localMode, S.localCompact, {drawn}]")
    page.click("#home")
    after = page.evaluate(drawn)
    opened.close()
    assert [*local[:2], sorted(local[2])] == [True, True, near]  # no work reaches it: at most the block it is a special case of
    assert "block:A002" not in after


@pytest.mark.parametrize("tab", [{"fragment": "#paper=" + HUB}], indirect=True)
def test_neighbours_only_opens_the_compact_view_which_compact_leaves(tab: _Tab) -> None:
    compact = tab.page.evaluate(_COMPACT)
    tab.page.click("#localCompact")  # the second control switches to the main view's arrangement
    left = tab.page.evaluate(f"[S.localMode, S.localCompact, document.querySelectorAll('{_WEDGE}').length]")
    assert (compact["on"], compact["stable"], left) == (True, True, [True, False, 0])


def test_a_combined_matrix_cell_is_found_by_each_of_its_codes(tab: _Tab) -> None:
    picked = tab.page.evaluate(_PICK_PART_OF_COMBINED)
    assert picked["codes"] == ["B", "V", "keine Angabe"]  # single codes only, no «B+V» column
    key = tab.page.evaluate("[...document.querySelectorAll('#matrixDrop0 .evidenceKey b')].map(b => b.textContent)")
    assert key == ["B", "V", tab.page.evaluate("U.emptyShort")]  # nor is the combination explained
    assert (picked["cell"], picked["shown"]) == ("B+V", True)
    assert picked["others"]  # the fixture holds works without the code
    assert not any(picked["others"])  # the filter applies: every work without the code leaves the scene


def test_a_matrix_code_with_a_colour_is_drawn_in_it_by_theme_and_a_code_without_one_is_not(browser: "Browser", tmp_path: Path) -> None:
    project = shared.project()
    colour = schema.Colour(light="#0b5d8c", dark="#8fd3ff")
    codes = [schema.MatrixCode(code="B", meaning="Balance: closed", colour=colour), schema.MatrixCode(code="V", meaning="Checked")]
    (matrix,) = project.settings.matrices
    settings = project.settings.model_copy(update={"matrices": [matrix.model_copy(update={"codes": codes})]})
    hub = project.works[HUB].model_copy(update={"matrix": schema.WorkMatrix(cells={"count": "B", "mass": "V"})})
    graph = graph_data.project_graph(store.Project(settings, project.taxonomy, {**project.works, HUB: hub}, project.resources))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html", dark=False), fragment="#paper=" + HUB)
    read = """() => Object.fromEntries([...document.querySelectorAll('.compactMatrix abbr')].map(
      a => [a.textContent, [a.hasAttribute('data-coloured'), getComputedStyle(a).color]]))"""
    light = opened.page.evaluate(read)
    opened.page.click("#themeToggle")
    dark = opened.page.evaluate(read)
    opened.close()
    assert (light["B"], dark["B"]) == ([True, "rgb(11, 93, 140)"], [True, "rgb(143, 211, 255)"])
    assert (light["V"], dark["V"]) == ([False, "rgb(83, 100, 90)"], [False, "rgb(180, 198, 191)"])  # a code without a colour keeps the card's own


def _two_matrices() -> graph_data.GraphData:
    """Return four works under two matrices that both know the code T, with another meaning and colour, and a third matrix no work has a cell in."""

    def matrix(label: str, columns: tuple[str, str], codes: dict[str, str], tint: str) -> schema.MatrixSpec:
        coded = [
            schema.MatrixCode(code=code, meaning=text, colour=schema.Colour(light=tint, dark=tint) if code == "T" else None)
            for code, text in codes.items()
        ]
        return schema.MatrixSpec(key=label, label=label, columns=[schema.MatrixColumn(key=key, label=key.title()) for key in columns], codes=coded)

    matrices = [
        matrix("<b>Inputs</b>", ("camera", "radar"), {"T": "Taken in: as input", "R": "Reference"}, "#0b5d8c"),
        matrix("Unused", ("lidar", "sonar"), {"T": "Tuned"}, "#444444"),
        matrix("Tasks", ("detect", "track"), {"T": "Trained", "E": "Tested"}, "#8c3b0b"),
    ]
    project = shared.project()
    first, second = project.works.values()
    scope = schema.Statement(text="Holds at night only", locator=shared.locator())
    works = {
        HUB: first.model_copy(update={"matrix": schema.WorkMatrix(scope=scope, cells={"camera": "T", "detect": "T+E"})}),
        second.key: second.model_copy(update={"matrix": schema.WorkMatrix(cells={"camera": "R", "radar": "T"})}),
        "Third": second.model_copy(update={"key": "Third", "legacy_id": "P3", "matrix": schema.WorkMatrix(cells={"camera": "T", "track": "T"})}),
        "Fourth": second.model_copy(update={"key": "Fourth", "legacy_id": "P4"}),
    }
    settings = project.settings.model_copy(update={"matrices": matrices})
    return graph_data.project_graph(store.Project(settings, project.taxonomy, works, project.resources))


# The visible matrix menus' titles, the open one's code titles, legend and ticked cells, and the drawn works.
_MATRIX_MENUS = """() => ({
  titles: [...document.querySelectorAll('.matrixDrop')].filter(d => d.checkVisibility()).map(d => d.querySelector('summary').textContent),
  codes: [...document.querySelectorAll('.matrixDrop[open] thead th[title]')].map(h => [h.textContent, h.title]),
  legend: document.querySelector('.matrixDrop[open] .evidenceKey')?.textContent,
  ticked: [...document.querySelectorAll('.matrixChoices input:checked')].map(i => i.dataset.matrixColumn + ' ' + i.value),
  works: [...document.querySelectorAll('#nodes .node[data-kind=paper]')].map(n => n.dataset.id).sort()})"""


def test_every_matrix_has_its_own_menu_and_a_code_of_two_matrices_means_in_each_what_it_says(browser: "Browser", tmp_path: Path) -> None:
    graph = _two_matrices()
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"))
    page, second = opened.page, shared.KEYS[1]

    def pick(*steps: str) -> dict[str, Any]:
        for step in steps:
            page.click(step)
        state: dict[str, Any] = page.evaluate(_MATRIX_MENUS)
        return state

    inputs, tasks = "#matrixDrop0", "#matrixDrop2"
    taken = pick(f"{inputs} > summary", f'{inputs} [data-matrix-column="camera"][value="T"]')
    assert taken["titles"] == ["<b>Inputs</b> (1)", "Tasks"]  # a name is text, a matrix without a cell has no menu
    assert taken["codes"] == [["T", "Taken in"], ["R", "Reference"], ["o. B.", "Ohne Bewertung"]]
    assert "Taken in" in taken["legend"]
    assert not any(word in taken["legend"] for word in ("Trained", "T+E"))  # neither code nor combined cell of the other matrix
    assert (taken["ticked"], taken["works"]) == (["camera T"], sorted([HUB, "Third"]))  # not the work whose radar cell is T
    trained = pick(f"{tasks} > summary", f'{tasks} [data-matrix-column="detect"][value="T"]')  # opening it closes the first menu
    assert (trained["titles"], trained["codes"][0], trained["works"]) == (["<b>Inputs</b> (1)", "Tasks (1)"], ["T", "Trained"], [HUB])
    assert "Trained" in trained["legend"]
    assert "Trained + Tested" not in trained["legend"]  # a combination reads from its parts
    assert page.locator(f"{tasks} [data-facet-result]").inner_text() == "1 passende Arbeit"
    reset = pick(f"{tasks} button")
    assert (reset["titles"], reset["ticked"], reset["works"]) == (["<b>Inputs</b> (1)", "Tasks"], ["camera T"], sorted([HUB, "Third"]))
    nothing = pick(f'{tasks} [data-matrix-column="detect"][value="E"]', f'{tasks} [data-matrix-column="track"][value="T"]')
    assert nothing["works"] == []  # every chosen row must fit
    cleared = pick(f"{tasks} > summary", "#clearEmptyFacets")  # the closed menu uncovers the note
    assert (cleared["titles"], cleared["ticked"], cleared["works"]) == (["<b>Inputs</b>", "Tasks"], [], sorted([HUB, second, "Third", "Fourth"]))
    opened.close()


def test_a_card_shows_one_block_per_matrix_with_a_cell_and_the_scope_once_below_the_last(browser: "Browser", tmp_path: Path) -> None:
    path = _write_page(_two_matrices(), tmp_path / "graph.html", dark=False)
    read = """() => ({
      blocks: [...document.querySelectorAll('#info .matrixCard')].map(
        c => [c.querySelector('.matrixCaption').textContent, !!c.querySelector('.scopeNote')]),
      cells: [...document.querySelectorAll('#info .compactMatrix abbr')].map(a => [a.textContent, a.title, getComputedStyle(a).color]),
      line: document.querySelector('#info .noEvidence')?.textContent})"""
    cards = {}
    for key in (HUB, shared.KEYS[1], "Fourth"):
        opened = _Tab(browser, path, fragment="#paper=" + key)
        cards[key] = opened.page.evaluate(read)
        opened.close()
    hub, second, bare = cards.values()
    assert hub["blocks"] == [["<b>Inputs</b>", False], ["Tasks", True]]
    empty = ["o. B.", "Ohne Bewertung"]
    assert [cell[:2] for cell in hub["cells"]] == [["T", "Taken in · fehlt"], empty, ["T+E", "Trained + Tested · fehlt"], empty]  # no quote
    assert (second["blocks"], second["cells"][1]) == ([["<b>Inputs</b>", False]], ["T", "Taken in · fehlt", "rgb(11, 93, 140)"])  # its own colour
    assert (bare["blocks"], bare["line"]) == ([], "<b>Inputs</b> · Ohne Bewertung")


def _rated(label: str = "camera", code: str = "B") -> graph_data.GraphData:
    """Return the fixture with an unverified (`code` under `label`), a verified and an open rating of the hub, an open one of the second, a setup."""
    project = shared.project()
    columns = [schema.MatrixColumn(key=key, label=name) for key, name in (("camera", label), ("radar", "radar"), ("lidar", "lidar"))]
    codes = [
        schema.MatrixCode(code="B", meaning="Balance", colour=schema.Colour(light="#0b5d8c", dark="#8fd3ff")),
        schema.MatrixCode(code="V", meaning="Checked"),
        schema.MatrixCode(code="?", meaning="Open"),
    ]
    settings = project.settings.model_copy(update={"matrices": [schema.MatrixSpec(key="m", label="Matrix", columns=columns, codes=codes)]})
    review = shared.locator("verified").model_copy(update={"status": "needs_review"})
    rated = schema.WorkMatrix(cells={"camera": code, "radar": "V", "lidar": "?"}, locators={"camera": review, "radar": shared.locator("verified")})
    first, second = project.works.values()
    works = {
        first.key: first.model_copy(update={"matrix": rated}),
        second.key: second.model_copy(update={"matrix": schema.WorkMatrix(cells={"lidar": "?"})}),
    }
    setup = schema.Statement(text="Mounted in front", locator=shared.locator())
    product = schema.Product(category="c", configuration="k", model="m", price=schema.Price(text="on request"), setup=setup)
    resources = {key: item.model_copy(update={"product": product}) for key, item in project.resources.items()}
    return graph_data.project_graph(store.Project(settings, project.taxonomy, works, resources))


def test_a_card_marks_only_the_rating_that_is_not_confirmed(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_rated(), tmp_path / "graph.html", dark=False), fragment="#paper=" + HUB)
    cells = opened.page.evaluate("""[...document.querySelectorAll('#info .compactMatrix abbr')].map(
      a => [a.textContent, a.title, a.getAttribute('aria-label'), getComputedStyle(a).fontStyle, getComputedStyle(a).color])""")
    group = opened.page.locator('#info [data-check-group="matrix:0"]')
    assert (group.locator(".branchCount").text_content(), group.locator("li").count()) == ("2", 2)  # the open rating is on the card alone
    opened.close()
    assert cells == [
        ["B", "Balance · ungeprüft", "B · ungeprüft", "italic", "rgb(11, 93, 140)"],  # a coloured code keeps its colour
        ["V", "Checked", None, "normal", "rgb(83, 100, 90)"],
        ["?", "Open", None, "normal", "rgb(83, 100, 90)"],
    ]


@pytest.mark.parametrize(("label", "code"), [("Oberflächenbeschaffenheitsmessung", "B"), ("camera", "B+V+B+V+B")])
def test_a_long_label_or_code_stays_inside_its_cell_on_a_phone(browser: "Browser", tmp_path: Path, label: str, code: str) -> None:
    opened = _Tab(browser, _write_page(_rated(label, code), tmp_path / "graph.html"), fragment="#paper=" + HUB, width=390)
    outside = """() => [...document.querySelectorAll('#info .compactMatrix div')].filter(cell => [...cell.children].some(
      part => part.scrollWidth > part.clientWidth || part.getBoundingClientRect().right > cell.getBoundingClientRect().right + .5)).length"""
    cells, page_width = opened.page.evaluate(outside), opened.page.evaluate("document.documentElement.scrollWidth")
    opened.close()
    assert (cells, page_width <= 390) == (0, True)


def test_an_item_that_needs_no_quote_has_no_badge_and_no_count_and_without_a_passage_no_line(browser: "Browser", tmp_path: Path) -> None:
    second = shared.KEYS[1]
    path = _write_page(_rated(), tmp_path / "graph.html")
    opened = _Tab(browser, path, fragment="#paper=" + second)
    page = opened.page
    panel = page.locator("#info .checkPanel")
    assert panel.locator("li[data-check-item], .checkGroup").count() == 0  # the open rating stands on the matrix card alone
    assert page.locator("#info .compactMatrix abbr", has_text="?").count() == 1
    assert panel.locator(".checkChip, .branchCount").count() == 0  # neither the panel nor its group nor the item wears a badge, nor a number
    assert [text.split()[-1] for text in panel.locator("[data-check-count]").all_text_contents()] == ["0", "0", "0"]
    page.click('#nodeLegend [data-check="verified"]')
    assert page.locator(f'#nodes .node.checkDim[data-id="{second}"]').count() == 1  # an unquoted item matches no status
    opened.close()
    opened = _Tab(browser, path, fragment="#resource=resource%3Ar1")
    setup = opened.page.locator('#info .checkPanel [data-check-item="resource:r1/product.setup"]')
    assert (setup.locator(".checkLocator").text_content(), setup.locator(".checkChip, .checkNote").count()) == ("Seite 3 · Sec. 2", 0)
    opened.close()


def test_the_details_name_a_pair_of_works_by_the_role_the_map_draws_and_keep_its_other_roles(browser: "Browser", tmp_path: Path) -> None:
    project = shared.project()
    relations = [
        schema.Relation(id=f"r{number}", role=role, target=shared.KEYS[1], detail=f"{role} it", citing=shared.locator("verified"))
        for number, role in enumerate(("compares", "uses"), 1)
    ]
    works = {**project.works, HUB: project.works[HUB].model_copy(update={"relations": relations})}
    graph = graph_data.project_graph(store.Project(project.settings, project.taxonomy, works, project.resources))
    opened = _Tab(browser, _write_page(graph, tmp_path / "graph.html"), fragment="#paper=" + HUB)
    drawn = opened.page.locator(f'#litPaths .netedge[data-from="{HUB}"][data-to="{shared.KEYS[1]}"]')
    pair = opened.page.locator("#info .focusedEvidence .ev.edge", has=opened.page.locator(f'[data-check-item="{HUB}/relations[r1]"]'))
    assert (drawn.get_attribute("data-rel"), pair.get_attribute("data-type")) == ("extends", "extends")
    assert pair.locator(".checkProof q").all_text_contents() == ["a quote", "a quote"]  # each role with its own quote
    opened.close()


def test_blocks_of_the_same_name_are_one_node_per_id(tab: _Tab) -> None:
    assert tab.page.evaluate("[...document.querySelectorAll('#nodes .node[data-kind=\"approach\"]')].map(n => n.dataset.id)") == ["block:A001"]


def test_a_tier_key_with_quotes_stays_inside_its_attribute(tab: _Tab) -> None:
    page = tab.page
    page.click('#nodeLegend [data-legend-group="literatureTier"]')
    assert page.evaluate(f"document.querySelector('#nodes .node[data-id=\"{HUB}\"]').dataset.status") == "tier" + TIER


@pytest.mark.parametrize("tab", [{"fragment": "#paper=" + HUB}], indirect=True)
def test_links_lead_only_to_web_or_relative_targets(tab: _Tab) -> None:
    hrefs = tab.page.evaluate("[...document.querySelectorAll('#info a[href]')].map(a => a.getAttribute('href'))")
    assert {"https://example.org/code", "data/file%20a.csv"} <= set(hrefs)
    assert [href for href in hrefs if not href or href.startswith(("/", "\\"))] == []  # no //host, /path or empty anchor


@pytest.mark.parametrize("tab", [{"fragment": "#paper=" + HUB}], indirect=True)
def test_a_selected_work_shows_its_sub_theme_and_links_its_pdf_in_its_folder(tab: _Tab) -> None:
    context = tab.page.locator("#clusterContext").inner_text()
    assert f" \N{SINGLE RIGHT-POINTING ANGLE QUOTATION MARK} {SUBTHEME}" in context
    hrefs = tab.page.evaluate("[...document.querySelectorAll('#info a[href]')].map(a => a.getAttribute('href'))")
    assert f"pdfs/{FOLDER}/{HUB}.pdf" in hrefs


@pytest.mark.parametrize("tab", [{"fragment": "#paper=" + HUB}], indirect=True)
def test_every_evidence_item_shows_its_status_locators_and_text(tab: _Tab) -> None:
    info = tab.page.locator("#info")
    proof = info.locator(f'.focusedEvidence [data-check-item="{HUB}/relations[r1]"]').first
    assert proof.get_attribute("data-status") == "missing"
    assert all(part in (proof.text_content() or "") for part in ("fehlt", "Seite 3 · Sec. 2", "Zitat fehlt"))
    assert info.locator('.focusedEvidence [data-check-item="resource:r1/work_links[l1]"]').count() == 1  # a resource connection
    row = info.locator(f'.checkPanel [data-check-item="{HUB}/implementations[B1]"]')
    assert all(part in (row.text_content() or "") for part in ("Idea", "How text", "Seite 2 · Sec. 1", "a quote"))


@pytest.mark.parametrize("tab", [{"fragment": "#paper=" + HUB}], indirect=True)
def test_the_status_panel_counts_and_locates_every_item(tab: _Tab, built: tuple[graph_data.GraphData, Any, Any]) -> None:
    expected = Counter(item.status for item in built[0].evidence if item.owner == HUB)
    panel = tab.page.locator("#info .checkPanel")
    panel.locator("summary").first.click()  # the panel's own; its items' further passages have theirs
    words = {"verified": "geprüft", "unverified": "ungeprüft", "missing": "fehlt"}
    shown = {key: panel.locator(f'[data-check-count="{key}"]').inner_text() for key in _CHOICES[1:]}
    assert shown == {key: f"{words[key]} {expected[key]}" for key in _CHOICES[1:]}
    rows = {key: panel.locator(f'li[data-check-item][data-status="{key}"]').count() for key in _CHOICES[1:]}
    assert rows == {key: expected[key] for key in _CHOICES[1:]}
    assert min(rows.values()) >= 1  # every status is present on the page
    assert panel.locator("[data-check-meaning]").inner_text().startswith("«Geprüft» heisst: Das Zitat steht wörtlich im PDF-Text.")
    missing = panel.locator(f'[data-check-item="{HUB}/relations[r1]"]')
    assert not missing.is_visible()  # a group is closed at first
    heads = {key: panel.locator(f'[data-check-group="{key}"] > summary') for key in ("cites", "extends", "blocks")}
    assert heads["cites"].locator(".checkChip").all_inner_texts() == ["fehlt"]  # the worse of its two items
    assert heads["extends"].locator(".checkChip").count() == 0  # verified
    heads["cites"].click()
    heads["blocks"].click()
    assert all(part in missing.inner_text() for part in ("Seite 3 · Sec. 2", "Zitat fehlt"))
    assert "Seite 2 · Sec. 1 a quote" in " ".join(panel.locator(f'[data-check-item="{HUB}/implementations[B1]"]').inner_text().split())


@pytest.mark.parametrize("tab", [{"fragment": "#paper=" + HUB}], indirect=True)
def test_further_passages_follow_the_primary_rows_collapsed(tab: _Tab) -> None:
    panel = tab.page.locator("#info .checkPanel")
    panel.locator("summary").first.click()
    panel.locator('[data-check-group="blocks"] > summary').click()
    more = panel.locator(f'li[data-check-item="{HUB}/implementations[B1]"] details.moreLocators')
    assert (more.count(), more.get_attribute("open"), more.locator("summary").text_content()) == (1, None, "+1 weitere Stelle ungeprüft")
    more.locator("summary").click()
    row = " ".join(more.locator(".checkLocator").inner_text().split())
    assert row == "Seite 4 · Fig. 3 a further quote ungeprüft"  # a passage the code did not confirm carries the `unverified` chip


def test_an_item_shows_one_passage_and_every_other_one_once_behind_the_fold(tab: _Tab) -> None:
    read = """item => { const box = document.createElement('div'); box.innerHTML = checkLocators(item);
        const text = row => row.textContent.replace(/\\s+/g, ' ').trim(), more = box.querySelector('.moreLocators');
        return [[...box.children].filter(row => row !== more).map(text), more ? [...more.children].map(text) : null]; }"""

    def passage(page: int, quote: str = "words", status: str = "verified") -> dict[str, Any]:
        return {"page": page, "place": "", "quote": quote, "status": status}

    first, second, lost = passage(1), passage(2, status="verified_normalized"), passage(3, status="needs_review")
    items = [
        {"status": "verified", "locators": [first, dict(first)], "supporting": [first | {"place": "Sec. 1"}]},
        {"status": "unverified", "locators": [first, second, lost], "supporting": [dict(second), passage(4)]},
        {"status": "unverified", "locators": [first, passage(5, "", "unverified")], "supporting": [second]},
        {"status": "missing", "locators": [], "supporting": []},
    ]
    shown = [tab.page.evaluate(read, item) for item in items]
    assert shown[0] == [["Seite 1 words"], None]  # the same quote of the same page is one passage
    assert shown[1] == [["Seite 1 words"], ["+3 weitere Stellen", "Seite 2 words", "Seite 3 words ungeprüft", "Seite 4 words"]]
    note = tab.page.evaluate("U.check.noQuote")
    assert shown[2] == [["Seite 1 words", f"Seite 5 {note}"], ["+1 weitere Stelle", "Seite 2 words"]]  # a gap is never folded away
    assert shown[3] == [[note], None]


def test_a_closed_row_names_the_worst_status_of_what_it_holds(tab: _Tab) -> None:
    heads = """row => [...document.querySelectorAll('#info ' + row)].map(
        fold => [...fold.querySelectorAll(':scope > summary .checkChip')].map(chip => chip.textContent))"""
    tab.page.evaluate("id => selectPaper(id)", HUB)
    work = [
        tab.page.evaluate(heads, row) for row in (".focusedEvidence", ".typeGroup[data-type=extends]", ".typeGroup[data-type=belongs]", ".hopGroup")
    ]
    tab.page.evaluate("selectApproach('block:A001')")
    block = [tab.page.evaluate(heads, row) for row in (".boxFold", ".workSourceRow", ".focusedEvidence")]
    assert work == [[["fehlt"]], [["fehlt"]], [["ungeprüft"]], [[]]]  # the last one holds no statement
    assert block == [[["fehlt"]], [["fehlt"]], [["ungeprüft"]]]  # the last one only for a further passage


def test_a_row_written_later_into_the_most_used_works_names_its_worst_status_too(tab: _Tab) -> None:
    heads = "[...document.querySelectorAll('.usedLinks .typeGroup > summary')].map(head => head.querySelector('.checkChip')?.textContent)"
    page = tab.page
    page.click(".usedWorks > summary")
    page.click(f'[data-used-work="{shared.KEYS[1]}"] .usedToggle')
    opened = page.evaluate(heads)
    page.click("[data-used-sort=cites]")
    sorted_again = page.evaluate(heads)
    assert opened == sorted_again == ["fehlt"]


def test_the_four_check_choices_dim_exactly_what_does_not_match(tab: _Tab, built: tuple[graph_data.GraphData, Any, Any]) -> None:
    page, evidence = tab.page, built[0].evidence
    statuses: defaultdict[str, set[str]] = defaultdict(set)
    for item in evidence:
        if item.status is not None:
            statuses[item.owner].add(item.status)
    nodes = page.evaluate("[...document.querySelectorAll('#nodes .node')].map(n => n.dataset.id)")
    assert page.locator("#nodeLegend [data-check] span").all_text_contents() == ["alle", "geprüft", "ungeprüft", "fehlt"]
    totals = Counter(item.status for item in evidence)
    assert {key: page.locator(f'#nodeLegend [data-check="{key}"] small').inner_text() for key in _CHOICES[1:]} == {
        key: str(totals[key]) for key in _CHOICES[1:]
    }
    for choice in _CHOICES:
        page.click(f'#nodeLegend [data-check="{choice}"]')
        dimmed = page.evaluate("[...document.querySelectorAll('#nodes .node.checkDim')].map(n => n.dataset.id)")
        assert (choice, sorted(dimmed)) == (choice, sorted(node for node in nodes if not _fits(choice, statuses[node])))
        assert page.locator(f'#nodeLegend [data-check="{choice}"]').get_attribute("aria-pressed") == "true"


def test_a_legend_preview_keeps_the_status_dimming(tab: _Tab) -> None:
    page = tab.page
    page.click('#nodeLegend [data-check="missing"]')
    page.hover('#nodeLegend [data-legend-node="approach"]')
    page.wait_for_selector("#mapLayer[data-legend-preview]", state="attached")
    opacity = 'id => Number(getComputedStyle(document.querySelector(`#nodes .node[data-id="${id}"]`)).opacity)'
    assert (page.evaluate(opacity, "block:A001") < 0.5, page.evaluate(opacity, HUB)) == (True, 0.15)  # dimmed by both


@pytest.mark.parametrize("tab", [{"fragment": "#paper=" + HUB}], indirect=True)
def test_a_hostile_title_is_shown_as_text(tab: _Tab) -> None:
    page = tab.page
    assert page.evaluate("window.__xss") is None
    assert page.evaluate("document.querySelectorAll('img').length") == 0
    assert page.evaluate("[...document.querySelectorAll('b')].every(b => b.textContent !== 'bold')")
    assert HOSTILE.split("\u2028", maxsplit=1)[0] in page.locator("#info .infobox h2").first.inner_text()
    assert page.title().startswith("</script>")
    assert page.title().endswith(" · Wissensgraph")
    assert (page.locator("h1").inner_text(), page.locator("header > span").inner_text()) == (
        page.title().removesuffix(" · Wissensgraph"),
        "Wissensgraph",
    )


def test_no_architecture_tab_without_an_extension(tab: _Tab) -> None:
    assert tab.page.locator('[data-map-layout="architecture"]').count() == 0
    assert "Architektur" not in tab.page.locator("body").inner_text()


@pytest.mark.parametrize("tab", [{"scheme": "light"}], indirect=True)
def test_the_page_starts_dark_under_a_light_system_setting_and_toggles_to_light(tab: _Tab) -> None:
    page = tab.page
    colour = page.evaluate("getComputedStyle(document.body).backgroundColor")
    channels = [int(part) for part in colour[colour.index("(") + 1 : colour.index(")")].split(",")[:3]]
    assert (page.evaluate("document.documentElement.dataset.theme"), max(channels) < 80) == ("dark", True)
    page.click("#themeToggle")
    assert page.evaluate("document.documentElement.dataset.theme") == "light"


def test_a_light_build_starts_light_under_a_dark_system_setting_and_a_stored_choice_wins(browser: "Browser", tmp_path: Path) -> None:
    opened = _Tab(browser, _write_page(_graph(), tmp_path / "light.html", dark=False), scheme="dark")
    page = opened.page
    assert page.evaluate("document.documentElement.dataset.theme") == "light"
    page.click("#themeToggle")  # the viewer chooses dark, which the page stores
    assert page.evaluate(f"localStorage.getItem({_THEME_KEY!r})") == "dark"
    # Chromium persists that write asynchronously, so a reload may still read the old value under load: the next visit
    # gets the stored choice from an init script, which runs before the page's own scripts
    opened.context.add_init_script(f"localStorage.setItem({_THEME_KEY!r}, 'dark')")
    opened.requests.clear()  # the reload requests the page once more
    page.reload()
    page.wait_for_selector("html[data-ready]", state="attached")
    assert page.evaluate("document.documentElement.dataset.theme") == "dark"
    opened.close()


_ARCHITECTURE = """() => ({
  components: [...document.querySelectorAll('#archPhases .component')].map(c => c.dataset.block),
  added: [...document.querySelectorAll('#archPhases [data-stage-added]')].map(c => c.dataset.block || c.dataset.choice),
  ghosts: [...document.querySelectorAll('#builtDiagram .ghost')].map(g => g.dataset.parts),
  canvas: getComputedStyle(document.querySelector('#archPhases .archCanvas')).backgroundColor,
  ribbon: Math.max(...getComputedStyle(document.querySelector('#archRibbon')).backgroundColor.match(/\\d+/g).slice(0, 3).map(Number)),
  signal: getComputedStyle(document.querySelector('#archPhases path.innerArrow[data-signal-family="data"]')).stroke,
  lane: getComputedStyle(document.querySelector('#builtDiagram [data-signal-family="data"] rect')).stroke,
  badges: [...document.querySelectorAll('#archPhases .stageNewBadge text')].map(t => t.textContent),
  works: document.querySelectorAll('#archBoard .archPublication').length,
  controls: document.querySelector('#archStageControls').innerText})"""
# Whether the open matrix filter menu covers the stage controls where both lie (the toolbar stacks above them).
_MENU_OVER_STAGES = """() => {
  const menu = document.querySelector('#matrixDrop0 .facetMenu').getBoundingClientRect();
  const bar = document.querySelector('#archStageControls').getBoundingClientRect();
  const top = Math.max(menu.top, bar.top), bottom = Math.min(menu.bottom, bar.bottom);
  return bottom > top && !!document.elementFromPoint((menu.left + menu.right) / 2, (top + bottom) / 2).closest('#matrixDrop0'); }"""


def test_the_architecture_tab_draws_switches_stages_and_themes_with_english_controls(browser: "Browser", tmp_path: Path) -> None:
    project = shared.project("en")
    architecture.write(tmp_path / "project", shared.KEYS)
    errors: list[str] = []
    extension = project_architecture.load(tmp_path / "project", set(project.works), errors)
    graph = graph_data.project_graph(project)
    page = graph_page.render_page(graph, graph_layout.compute_overview(graph), pdf_base="pdfs/", pdf_paths={}, dark=False, architecture=extension)
    (tmp_path / "graph.html").write_text(page.html, encoding="utf-8")
    opened = _Tab(browser, tmp_path / "graph.html")
    tab = opened.page
    tab.click('[data-map-layout="architecture"]')  # the first visit opens the first stage
    first = tab.evaluate(_ARCHITECTURE)
    tab.click("#archStageNext")
    tab.click('#archPhases [data-block="M1"]')
    second = tab.evaluate(_ARCHITECTURE)
    tab.click("#themeToggle")
    dark = tab.evaluate(_ARCHITECTURE)
    tab.click("#matrixDrop0 > summary")
    menu_over_stages = tab.evaluate(_MENU_OVER_STAGES)
    ruled = []
    for step in ('[data-matrix-column="count"][value="B"]', '[data-matrix-column="mass"][value="B"]', '.ruleSwitch [value="any"]'):
        tab.locator("#matrixDrop0").locator(step).click()
        ruled.append(tab.evaluate(_ARCHITECTURE)["works"])
    overall = tab.evaluate("""(s => { s.value = 'all'; s.dispatchEvent(new Event('change', {bubbles: true}));
      return [document.querySelector('#archStageDetailsTitle').textContent, document.querySelector('#archStageDetailsBody p').textContent,
              document.querySelectorAll('#archStageDetailsBody svg').length, document.querySelectorAll('#archPhases [data-stage-added]').length,
              archTitleStyle('Short', 200), parseFloat(archTitleStyle('A section title far wider than its frame', 100).split(':')[1]) < 16]; })(
      document.querySelector('#archStageSelect'))""")
    opened.close()
    # the overall view closes the stages with its own figure and copy and marks nothing as new; a title shrinks only where it would leave its frame
    assert overall == ["Overall view", "Kern, Wahl und Zusatz zusammen.", 1, 0, "", True]
    assert ruled == [1, 0, 1]  # the selected module's work has a cell in the first row only; the switch rules here too
    assert errors == []
    assert (first["components"], second["components"]) == (["M1", "M2"], ["M1", "M2", "M3"])
    assert (first["added"], second["added"]) == (["section0"], ["M2-1", "section1"])  # a wholly new section carries one mark
    assert first["badges"] == ["NEW"]
    assert (first["ghosts"], second["ghosts"]) == (["M1 M3", "M3"], [])  # the lane diagram fades what the stage lacks
    assert (first["works"], second["works"]) == (0, 1)  # the selected module shows its work
    assert second["canvas"] != dark["canvas"]
    assert (second["signal"], dark["signal"]) == ("rgb(11, 93, 140)", "rgb(143, 211, 255)")  # the family `data` in its light and dark colour
    assert (second["lane"], dark["lane"]) == ("rgb(11, 93, 140)", "rgb(143, 211, 255)")  # a lane element marked with the family takes it
    assert (second["ribbon"] > 200, dark["ribbon"] < 80) == (True, True)  # the key ribbon follows the theme
    assert menu_over_stages
    assert "Adjust blocks" in dark["controls"]
    assert "3 of 3 blocks shown" in dark["controls"]
    assert [word for word in _GERMAN if word in dark["controls"]] == []


def test_the_architecture_tab_previews_its_legend_shows_the_templates_first_and_folds_its_parts(browser: "Browser", tmp_path: Path) -> None:
    project = shared.project("en")
    architecture.write(tmp_path / "project", shared.KEYS)
    extension = project_architecture.load(tmp_path / "project", set(project.works), [])
    graph = graph_data.project_graph(project)
    page = graph_page.render_page(graph, graph_layout.compute_overview(graph), pdf_base="pdfs/", pdf_paths={}, dark=False, architecture=extension)
    (tmp_path / "graph.html").write_text(page.html, encoding="utf-8")
    opened = _Tab(browser, tmp_path / "graph.html")
    tab = opened.page
    works = "[...document.querySelectorAll('#archPhases [data-arch-paper]')].map(p => p.dataset.archPaper)"
    lit = "[...document.querySelectorAll('#archPhases .peekHit')].map(e => e.dataset.signalFamily || e.dataset.relation || e.dataset.archPaper)"
    on_map = tab.locator("#search").bounding_box()
    tab.click('[data-map-layout="architecture"]')
    commands = [tab.locator(name).is_visible() for name in ("#home", "#localMode")]
    field = [on_map, tab.locator("#search").bounding_box()]
    tab.select_option("#archStageSelect", "all")
    symbols = tab.evaluate("[...document.querySelectorAll('#archPhases .systemGroup')].map(g => g.querySelectorAll('.archGroupSignal').length)")
    tab.hover('[data-signal-key="clock"]')
    signals = tab.evaluate(lit)
    tab.click('#archPhases [data-block="M2"]')
    templates = tab.evaluate(works)
    tab.hover('[data-arch-role="other"]')  # switched off, so its papers show only while it is pointed at
    tab.wait_for_selector("#archPhases .peekHit", state="attached")
    lifted = tab.evaluate(lit)
    tab.click('[data-arch-role="other"]')
    everything = tab.evaluate(works)
    previewed = {}
    for relation in ("compares", "extends"):  # one pair of works with both relations, none switched on
        tab.hover(f'[data-legend-rel="{relation}"]')
        tab.wait_for_selector(f'#archPhases .peekHit [marker-end="url(#arch-{relation})"]', state="attached")
        previewed[relation] = (tab.evaluate(lit), tab.locator("#archPhases .archRelation").count())
    tab.evaluate("renderArchitecture()")  # a redraw under the pointer, as after a change of size
    redrawn = tab.evaluate(lit)
    tab.mouse.move(2, 2)
    rested = (tab.evaluate(lit), tab.locator("#archPhases .archRelation").count())
    folded = []
    for part, content in (("map", "#visual"), ("lanes", "#builtDiagram svg"), ("stage", "#archStageDetailsBody"), ("card", "#info")):
        tab.click(f'[data-arch-part="{part}"]')
        folded.append(not tab.locator(content).first.is_visible())
    tab.click("#archStagePrev")
    kept = tab.locator("#visual").is_visible()
    tab.click('[data-map-layout="clusters"]')
    back = [tab.locator(name).is_visible() for name in ("#visual", "#home", ".legendbar")]
    opened.close()
    assert commands == [False, False]  # they act on the map alone
    assert field[0] == field[1]  # another hint in the same box: nothing beside it moves
    assert symbols == [2, 1]  # one per family of the section
    assert sorted(signals) == ["clock"] * 3  # the route and both sections that work on it
    assert (templates, sorted(everything)) == ([shared.KEYS[1]], sorted(shared.KEYS))  # the template of a variant first, the rest on demand
    assert {relation: (len(hits), count) for relation, (hits, count) in previewed.items()} == {"compares": (1, 1), "extends": (1, 1)}
    assert previewed["compares"][0] != previewed["extends"][0]  # the pair is drawn as the relation pointed at
    assert lifted == [work for work in everything if work not in templates]
    assert redrawn == previewed["extends"][0]
    assert rested == ([], 0)
    assert folded == [True] * 4
    assert (kept, back) == (False, [True] * 3)  # a folded part stays folded in another stage and leaves the maps alone


def _labelled_route_beside_another(data: dict[str, Any]) -> None:
    """Label the route between the two sections, add an unlabelled route of another family after it and list the sections backwards."""
    for master in data["masters"].values():
        master["labels"] = {"0-1": [335, 50]}
        master["sections"].reverse()  # a drawing may list them in any order: `i` names the section
    data["routes"][0]["label"] = "Flow"
    data["routes"].append({"from": 0, "to": 1, "source": "M1", "target": "M3", "title": "Kern zu Zusatz", "signal": "data"})


def test_arrows_between_the_same_ends_keep_apart_and_a_route_label_takes_its_own_routes_family(browser: "Browser", tmp_path: Path) -> None:
    project = shared.project("en")
    architecture.write(tmp_path / "project", shared.KEYS, _labelled_route_beside_another)
    errors: list[str] = []
    extension = project_architecture.load(tmp_path / "project", set(project.works), errors)
    graph = graph_data.project_graph(project)
    page = graph_page.render_page(graph, graph_layout.compute_overview(graph), pdf_base="pdfs/", pdf_paths={}, dark=False, architecture=extension)
    (tmp_path / "graph.html").write_text(page.html, encoding="utf-8")
    opened = _Tab(browser, tmp_path / "graph.html")
    opened.page.click('[data-map-layout="architecture"]')
    opened.page.click("#archStageNext")  # the second stage shows both routes
    families = opened.page.evaluate("[...document.querySelectorAll('#archPhases .flowLabel')].map(l => l.dataset.signalFamily)")
    routes = opened.page.evaluate("[...document.querySelectorAll('#archPhases .flowLine')].map(l => l.getAttribute('d'))")
    bent = opened.page.evaluate("stageBeside([[0, 0], [20, 0], [20, 40], [50, 40]], 6)")
    row, chain = opened.page.evaluate(
        """[['AB', 'AC', 'BC'], ['AB', 'BC']].map(pairs => [...stageInnerArrows({w: 300,
          items: [['A', '', 10, 40, 60], ['B', '', 100, 40, 60], ['C', '', 190, 40, 60]],
          arrows: pairs.map(([from, to]) => ({from, to, title: from}))}).matchAll(/ d="([^"]+)"/g)].map(m => m[1]))"""
    )
    inner = opened.page.evaluate(
        """[...stageInnerArrows({w: 300, items: [['A', '', 10, 40, 100], ['B', '', 10, 80, 100], ['C', '', 10, 120, 100], ['D', '', 10, 160, 100]],
          arrows: ['A', 'B', 'D'].map(from => ({from, to: 'C', title: from}))}).matchAll(/ d="([^"]+)"/g)].map(m => m[1])"""
    )
    opened.close()
    assert errors == []
    assert families == ["clock"]  # the labelled route's family, not the later route's `data`
    assert routes == ["M310 60H360", "M310 48H360"]  # two routes along one path run beside each other
    assert bent == [[0, -6], [26, -6], [26, 34], [50, 34]]  # a bent one too, its last run still straight on the tip
    # three arrows into one block: a landing point each, and the longer of two that run side by side outside
    assert inner == ["M110 54H292V134H112", "M110 94H286V127H112", "M110 174H292V141H112"]
    assert row == ["M71 47H98", "M71 54H188", "M161 61H188"]  # in one row a height each where they meet, from end to end
    assert chain == ["M71 54H98", "M161 54H188"]


def _answered(language: schema.Language = "de") -> graph_data.GraphData:
    """Return the shared fixture with answers and the hub's PDF the preprint.

    The project's own answer is verified, that of its question unverified, and a third one is to a question off the map.
    """
    project = shared.project(language)
    hub = project.works[HUB]
    assert hub.metadata.pdf is not None
    pdf = hub.metadata.pdf.model_copy(update={"source": "https://arxiv.org/pdf/2001.00001"})
    doubted = shared.locator("verified").model_copy(update={"page": 3, "status": "needs_review"})
    relations = [hub.relations[0].model_copy(update={"citing": doubted}), *hub.relations[1:]]
    hub = hub.model_copy(update={"metadata": hub.metadata.model_copy(update={"pdf": pdf, "doi": "10.1/x"}), "relations": relations})

    def answer(text: str, item: str) -> schema.Answer:
        return schema.Answer(text=text, sources=[schema.AnswerSource(work=HUB, item=item)])

    question = project.taxonomy.guiding_questions[0].model_copy(update={"answer": answer("Drift <b>decides</b>.", "relations[r1]")})
    loose = schema.GuidingQuestion(id="T9", name="Off <i>map</i>", task="t", description="d", answer=answer("Too.", "relations[r2]"))
    taxonomy = dataclasses.replace(project.taxonomy, guiding_questions=(question, loose))
    settings = project.settings.model_copy(update={"answer": answer("Both cite.", "relations[r2]")})
    works = {**project.works, HUB: hub}
    graph = graph_data.project_graph(store.Project(settings, taxonomy, works, project.resources))
    return dataclasses.replace(graph, nodes=tuple(node for node in graph.nodes if node.id != "question:T9"))


def test_the_answers_stand_in_the_start_and_question_panel_and_the_preprint_is_named(browser: "Browser", tmp_path: Path, tab: _Tab) -> None:
    assert tab.page.locator("#info .shortAnswers, #info .answer").count() == 0  # a project without answers
    opened = _Tab(browser, _write_page(_answered(), tmp_path / "graph.html"))
    page = opened.page
    start = page.locator("#info .shortAnswers[open]")
    assert start.locator(".answer > p").all_inner_texts() == ["Both cite.", "Drift <b>decides</b>. ungeprüft", "Too."]
    assert start.locator(".answerList > li > strong").all_inner_texts() == ["Off <i>map</i>"]  # no button: the map does not hold it
    assert start.locator(".answerSources > li > a").all_inner_texts() == ["PDF · Seite 2 ↗", "PDF · Seite 3 ↗", "PDF · Seite 2 ↗"]
    assert start.locator(".answerSources q").all_text_contents() == ["a quote"] * 3
    start.locator(".answerList > li > button").click()
    card = page.locator('#info [data-guide="question:T1"]')
    assert card.locator("h2 + .answer > p").inner_text() == "Drift <b>decides</b>. ungeprüft"
    card.locator(".answerSources button").click()
    assert page.evaluate("S.sel") == HUB
    link = page.locator("#info .primaryAccess a").first
    assert (link.inner_text(), (link.get_attribute("title") or "").startswith("Das PDF ist die arXiv-Fassung")) == ("PDF (Preprint) ↗", True)
    opened.close()


def test_an_english_project_shows_no_german_interface_word(browser: "Browser", tmp_path: Path) -> None:
    graph = _changed(_tiered(("A",), "en"), lambda work: dataclasses.replace(work, keywords=("fog",), preprint=True))  # one work has no tier, no PDF
    graph = dataclasses.replace(graph, vocabulary=dataclasses.replace(graph.vocabulary, keyword_menus=(("Weather", ("fog",)),)))
    graph = dataclasses.replace(graph, answers=_answered("en").answers)
    path = _write_page(graph, tmp_path / "graph.html")
    opened = _Tab(browser, path, fragment="#paper=" + HUB)
    read = """() => { const body = document.body.cloneNode(true); body.querySelectorAll('script,style').forEach(e => e.remove());
        const attributes = [...document.querySelectorAll('*')].flatMap(e => ['title', 'aria-label', 'placeholder'].map(a => e.getAttribute(a) || ''));
        const unfolded = [usedTable(usedWorks()), ...usedWorks().map(row => usedLinks(row.id)), ...guideOutline()];
        return [document.title, body.textContent, ...unfolded, ...attributes].join('\\n'); }"""
    text = opened.page.evaluate(read)
    opened.page.evaluate("(clearSelection(), paintNetwork(), updateDetail())")  # the start panel with the answers
    text += opened.page.evaluate(read)
    opened.close()
    opened = _Tab(browser, _write_page(_incomplete("none", "en"), tmp_path / "groups.html"))
    for node in ("question:T1", "group:M1", "block:A001", "resource:r1"):  # the box of every other kind of node
        text += opened.page.evaluate(f"(S.sel = {node!r}, updateDetail(), ({read})())")
    text += opened.page.evaluate(f"(S.sel = null, showPlace('c1'), ({read})())")
    opened.close()
    assert "In short" in text
    assert all(word in text for word in ("Method group", "Outline", "Belongs to", "Papers and passages", "Papers here"))
    assert [word for word in _GERMAN if word in text] == []


def _links(*links: tuple[str, str, str | None]) -> tuple[graph_data.LinkView, ...]:
    return tuple(graph_data.LinkView(label, f"https://example.org/{path}", kind) for label, path, kind in links)


def _linked_page(language: schema.Language, folder: Path) -> Path:
    """Write the fixture page in `language` with links of every kind on the hub's card; its code address stands there three times."""
    graph, nodes = graph_data.project_graph(shared.project(language)), []
    access = _links(("Zenodo", "code", "data"), ("Record", "data", "data"), ("Guide", "guide", "docs"), ("Reading", "list", "list"))
    access += _links(("Slides", "slides", "slides"), ("Blog", "blog", None))
    for node in graph.nodes:
        if node.work is not None and node.id == HUB:
            facts = dataclasses.replace(node.work, code=_links(("GitHub", "code", "code")), weights=_links(("Hub", "w", "weights")), access=access)
            node = dataclasses.replace(node, work=facts)  # noqa: PLW2901 - the hub
        elif node.resource is not None:
            links = _links(("Repository", "code", "code"), ("Manual", "manual", "docs"))
            node = dataclasses.replace(node, resource=dataclasses.replace(node.resource, links=links))  # noqa: PLW2901 - its links
        nodes.append(node)
    return _write_page(dataclasses.replace(graph, nodes=tuple(nodes)), folder / f"{language}.html")


@pytest.mark.parametrize(
    ("language", "words"),
    [("de", ("Gewichte", "Datensatz", "Dokumentation", "Literaturliste")), ("en", ("Weights", "Dataset", "Documentation", "Paper list"))],
)
def test_a_card_names_its_links_by_kind_and_shows_an_address_once(
    browser: "Browser", tmp_path: Path, language: schema.Language, words: tuple[str, ...]
) -> None:
    opened = _Tab(browser, _linked_page(language, tmp_path), fragment="#paper=" + HUB)
    groups = [".primaryAccess", ".associatedResources .accessLinks"]
    read = "groups => groups.map(g => [...document.querySelectorAll('#info .infobox ' + g + ' a')].map(a => [a.textContent, a.title]))"
    primary, resource = opened.page.evaluate(read, groups)
    opened.close()
    weights, dataset, docs, papers = words
    assert resource == [[f"{docs} · Manual ↗", "Manual"]]  # the code's address stands above; two links of this kind take their labels
    named = [[f"{dataset} ↗", "Record"], [f"{docs} · Guide ↗", "Guide"], [f"{papers} ↗", "Reading"]]
    own = [["PDF ↗", "PDF"], ["Code ↗", "GitHub"], [f"{weights} ↗", "Hub"]]
    assert primary == [*own, *named, ["Slides ↗", "Slides"], ["Blog ↗", "Blog"]]  # another kind and none show the label


def test_links_with_one_name_and_label_are_told_apart_by_their_address(browser: "Browser", tmp_path: Path) -> None:
    graph = graph_data.project_graph(shared.project())
    code = (*_links(("GitHub", "solver", "code"), ("GitHub", "tools", "code")), graph_data.LinkView("Data", "../a/x.csv", "code"))
    code += (graph_data.LinkView("Data", "../../a/x.csv", "code"),)  # another folder than the one before
    graph = _changed(graph, lambda work: dataclasses.replace(work, code=code, weights=(), access=()))
    folder = tmp_path / "project" / "outputs"
    folder.mkdir(parents=True)
    opened = _Tab(browser, _write_page(graph, folder / "graph.html"), fragment="#paper=" + HUB)
    names = opened.page.evaluate("[...document.querySelectorAll('#info .primaryAccess a')].map(a => a.textContent)")
    opened.close()
    assert [name for name in names if name.startswith("Code")] == [
        "Code · GitHub · solver ↗",
        "Code · GitHub · tools ↗",
        "Code · Data · x.csv ↗",
        "Code · Data · x.csv ↗",
    ]
