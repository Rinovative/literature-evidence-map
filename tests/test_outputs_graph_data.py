"""Tests of the projection of a project onto the graph and details model of the literature-network page.

Responsibilities:
  - Check the statuses on one fixture project: verified, unverified and missing items of works and of a resource, with
    their locators
  - Check the structure on the same project: a new isolated work without cluster or relations, parallel and reversed
    relations kept apart, identical memberships sharing one edge, repeated hierarchy rows and assignments with their own
    ids on that edge, a self-reference and an invalid target in the diagnostics, the placement of taxonomy and resource
    nodes, empty clusters, an authored cluster key beside the Unassigned region and the chronology; a work of a
    sub-theme placed in its cluster with its further places in authored order: a sub-theme of another theme and of its
    own, a root, each once, without its own sub-theme and root
  - Check that an excluded work leaves the projection: its node, items, implementations and chronology place, and every
    relation, resource link, edge and hierarchy evidence that names it, without a diagnostic; and an excluded resource
    with its links, while an excluded candidate changes nothing
  - Check that the family of a work's method joins its method tags once, that a matrix colour is written to the JSON and
    that a keyword group with a menu of its own stands apart from the other keyword groups
  - Check that a work's label names its first two keywords where the work chooses none of its own
  - Check that a tie of summed incidences falls to the taxonomy order whatever the rounding of partial sums
  - Check that a node other than a work takes the sub-theme with the largest support among the works of its cluster,
    also through the members of a group, a tie going by the taxonomy order and none without a supporting sub-theme
  - Check that the map leaves out a resource, a block and a group that no work reaches, with their evidence and edges,
    and keeps a work without a cluster
  - Check that such a node lists every other place of the works that link it (also through the members of a group),
    each work once however many links it has, the most works first, ties in the taxonomy order, and no place for a node
    with one only
  - Check that the short answers are projected with their status, pages and quotes, the project's own first, and that
    the map keeps the answer of a question no work reaches
  - Check that shuffled unordered inputs give byte-identical JSON and that node ids round-trip
  - Check that the page rendered from a projection ends its help with the origin sentence, only after a search

Design principles:
  - Records are built in memory as a `project_store.Project`, so an invalid target the loader refuses can be projected

This module does NOT:
  - Test the status rule or the origin sentence per branch (test_outputs_checks owns them), or test layout and rendering beyond that sentence
"""

import dataclasses
import json
from typing import Any

import pytest

from literature_evidence_map.outputs import outputs_graph_data as graph_data
from literature_evidence_map.outputs import outputs_graph_layout as graph_layout
from literature_evidence_map.outputs import outputs_graph_page as graph_page
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

ALPHA, BETA, GAMMA, DELTA = "2020_Alpha_Net", "2021_Beta_Model", "2022_Gamma_Case", "nd_Delta_Isolated"
GHOST = "2099_Ghost_Work"
PRODUCT = {  # a catalogue row whose setup is an evidence item
    "category": "c",
    "configuration": "k",
    "model": "m",
    "price": {"text": "on request"},
    "setup": {"text": "Mounted in front.", "locator": {"status": "unverified", "source": {"artifact": "agent", "ref": "test"}}},
}


def _locator(pdf: str, *, quote: bool = True, status: str = "verified") -> dict[str, Any]:
    if not quote:
        return {"status": "unverified", "source": {"artifact": "openalex", "ref": "W1"}}
    return {"page": 1, "place": "Sec. 1", "quote": "a quote", "status": status, "source": {"artifact": "pdf", "ref": pdf}}


def _relation(number: int, role: str, target: str, *, quote: bool = True) -> dict[str, Any]:
    return {"id": f"r{number}", "role": role, "target": target, "detail": f"detail {number}", "citing": _locator("x.pdf", quote=quote)}


def _work(key: str, year: int | None, cluster: str | None, **fields: object) -> schema.Work:
    metadata = {"title": key, "citation_label": key, "year": year, "pdf": {"name": f"{key}.pdf", "sha256": "0" * 64}}
    data = {
        "key": key,
        "legacy_id": f"P-{key}",
        "metadata": metadata,
        "classification": {"core": False, "cluster": cluster},
        "display": {"title": key},
    }
    return schema.Work.model_validate(data | fields)


def _alpha() -> schema.Work:
    pdf = f"{ALPHA}.pdf"
    metadata = {"title": "Alpha", "citation_label": "Alpha (2020)", "year": 2020, "publication_date": "2020-05-01"}
    metadata |= {"pdf": {"name": pdf, "sha256": "a" * 64}, "identified_from": {"artifact": "openalex", "ref": "W1"}}
    implementation = {
        "name": "n",
        "question": "q",
        "task": "t",
        "how": {"text": "how", "locator": _locator(pdf)},
        "assignments": [{"block": "K1", "question": "Q1"}],
    }
    relations = [_relation(1, "cites", BETA), _relation(2, "cites", BETA), _relation(3, "extends", ALPHA), _relation(4, "cites", GHOST)]
    work = _work(ALPHA, 2020, "c1", metadata=metadata, relations=relations)
    return work.model_copy(
        update={"implementations": [schema.Implementation.model_validate(implementation | {"legacy_id": name}) for name in ("B1", "B2")]}
    )


def _project(*, shuffled: bool = False) -> store.Project:
    beta = _work(BETA, 2021, "c2", relations=[_relation(1, "uses", ALPHA, quote=False)])
    claims = {"result": {"text": "result", "locator": _locator(f"{GAMMA}.pdf")}}
    gamma = _work(GAMMA, 2022, "c2", claims=claims)
    delta = schema.Work.model_validate(
        {
            "key": DELTA,
            "legacy_id": "new",
            "metadata": {"title": "D", "citation_label": "D"},
            "classification": {"core": False},
            "display": {"title": "D"},
        }
    )
    link = {"id": "l1", "work": ALPHA, "role": "uses", "reason": "uses", "locator": _locator(f"{ALPHA}.pdf", status="needs_review")}
    setup = {"text": "rig", "locator": _locator(f"{ALPHA}.pdf")}
    product = {"category": "c", "configuration": "c", "model": "m", "price": {"text": "1"}, "setup": setup}
    data = {"key": "demo-set", "kind": "dataset", "name": "Demo", "description": "d", "work_links": [link], "product": product}
    resource = schema.Resource.model_validate(data)
    weights = schema.EdgeTypeWeights(cites=1, compares=2, uses=2, extends=3, hierarchy=3, block=2, describes=2, refers=1)
    settings = schema.ProjectSettings(schema_version=3, title="T", language="de", search_allowed=False, edge_type_weights=weights)
    clusters = tuple(schema.TopicCluster(key=key, label=key.upper(), short=key) for key in ("c1", "c2", "c3"))
    questions = (schema.GuidingQuestion(id="Q1", name="Q", task="t", description="d"),)
    groups = (schema.MethodGroup(id="G1", name="G", description="d", guides=["Q1"], members=["K1"]),)
    blocks = (
        schema.BuildingBlock(id="K1", name="K1", description="d", hierarchy=[schema.HierarchyChild(child="K2", detail="d", evidence=["B1"])]),
        schema.BuildingBlock(id="K2", name="K2", description="d"),
    )
    works = [_alpha(), beta, gamma, delta]
    if shuffled:  # a fixed permutation of the works and their relations, records unchanged
        works = [work.model_copy(update={"relations": work.relations[::-1]}) for work in (works[2], works[0], works[3], works[1])]
    taxonomy = store.Taxonomy(questions, clusters, groups, blocks, (), (), ())
    return store.Project(settings, taxonomy, {work.key: work for work in works}, {resource.key: resource})


@pytest.fixture(scope="module")
def graph() -> graph_data.GraphData:
    return graph_data.project_graph(_project())


def test_every_item_takes_the_status_of_its_primary_locators(graph: graph_data.GraphData) -> None:
    statuses = {item.id: item.status for item in graph.evidence}
    assert statuses[f"{GAMMA}/claims.result"] == statuses["resource:demo-set/product.setup"] == "verified"
    assert statuses["resource:demo-set/work_links[l1]"] == "unverified"  # a quote that needs review
    assert statuses[f"{BETA}/relations[r1]"] == "missing"  # no quote
    claim = next(item for item in graph.evidence if item.id == f"{GAMMA}/claims.result")
    assert claim.locators == (graph_data.LocatorView(page=1, place="Sec. 1", quote="a quote", status="verified"),)


def test_relations_keep_direction_and_identity_and_memberships_share_an_edge(graph: graph_data.GraphData) -> None:
    edges = {(edge.source, edge.target, edge.type): edge for edge in graph.edges if edge.source in (ALPHA, BETA)}
    parallel = [edge.relations for edge in graph.edges if (edge.source, edge.target) == (ALPHA, BETA)]
    assert parallel == [(f"{ALPHA}/relations[r1]",), (f"{ALPHA}/relations[r2]",)]  # two records, two edges
    assert edges[BETA, ALPHA, "uses"].relations == (f"{BETA}/relations[r1]",)  # the reversed pair keeps its direction
    membership = edges[ALPHA, "block:K1", "block"]
    assert membership.relations == (f"{ALPHA}/implementations[B1].assignments[K1]", f"{ALPHA}/implementations[B2].assignments[K1]")
    assert membership.weight == 2  # the block weight of the fixture
    assert graph.diagnostics.self_references == (f"{ALPHA}/relations[r3]",)
    assert graph.diagnostics.invalid_references == (f"{ALPHA}/relations[r4]: target {GHOST!r} is no node",)
    assert {f"{ALPHA}/relations[r3]", f"{ALPHA}/relations[r4]"} <= {relation.id for relation in graph.relations}
    assert not any(edge.source == edge.target for edge in graph.edges)


def _repeated(rows: list[schema.HierarchyChild], steps: list[schema.Assignment]) -> store.Project:
    """Return the fixture project with a second question, the hierarchy rows of K1 and the assignments of Alpha's implementation B1 replaced."""
    project = _project()
    questions = (*project.taxonomy.guiding_questions, schema.GuidingQuestion(id="A2", name="Second", task="u", description="d"))
    blocks = tuple(block.model_copy(update={"hierarchy": rows}) if block.id == "K1" else block for block in project.taxonomy.building_blocks)
    alpha = project.works[ALPHA]
    implementations = [item.model_copy(update={"assignments": steps}) if item.legacy_id == "B1" else item for item in alpha.implementations]
    works = dict(project.works) | {ALPHA: alpha.model_copy(update={"implementations": implementations})}
    taxonomy = dataclasses.replace(project.taxonomy, guiding_questions=questions, building_blocks=blocks)
    return dataclasses.replace(project, taxonomy=taxonomy, works=works)


def test_repeated_rows_keep_their_own_ids_on_the_shared_edge_in_any_order() -> None:
    rows = [schema.HierarchyChild(child="K2", detail=f"via {name}", evidence=[name]) for name in ("B1", "B2")]
    steps = [schema.Assignment(block="K1", question=question) for question in ("Q1", "A2")]
    graph = graph_data.project_graph(_repeated(rows, steps))
    assert graph_data.to_json(graph_data.project_graph(_repeated(rows[::-1], steps[::-1]))) == graph_data.to_json(graph)
    edges = {(edge.source, edge.target): edge.relations for edge in graph.edges}
    assert edges["block:K1", "block:K2"] == ("block:K1/hierarchy[K2]#1", "block:K1/hierarchy[K2]#2")
    assigned = f"{ALPHA}/implementations[B1].assignments[K1]"
    assert edges[ALPHA, "block:K1"] == (f"{assigned}#1", f"{assigned}#2", f"{ALPHA}/implementations[B2].assignments[K1]")
    details = {relation.id: (relation.text, relation.evidence) for relation in graph.relations}
    assert details["block:K1/hierarchy[K2]#2"] == ("via B2", (f"{ALPHA}/implementations[B2]",))
    assert details[f"{assigned}#2"] == ("question:Q1", (f"{ALPHA}/implementations[B1]",))  # the question it names


def test_the_family_of_a_works_method_joins_its_own_method_tags_once() -> None:
    project = _project()
    methods = (
        schema.MethodEntry(name="Sampler", description="d", family="GEN"),
        schema.MethodEntry(name="Plain", description="d"),
        schema.MethodEntry(name="Old", description="d", retired=True, family="OLD"),
    )
    chosen: dict[str, tuple[str | None, list[str]]] = {
        ALPHA: ("Sampler", ["X"]),
        BETA: ("Sampler", ["GEN", "X"]),
        GAMMA: ("Plain", ["X"]),
        DELTA: ("Old", []),
    }

    def classified(work: schema.Work) -> schema.Work:
        method, tags = chosen[work.key]
        return work.model_copy(update={"classification": work.classification.model_copy(update={"method": method, "method_tags": tags})})

    works = {key: classified(work) for key, work in project.works.items()}
    graph = graph_data.project_graph(dataclasses.replace(project, taxonomy=dataclasses.replace(project.taxonomy, methods=methods), works=works))
    tags = {node.id: node.work.method_tags for node in graph.nodes if node.work is not None}
    assert tags == {ALPHA: ("X", "GEN"), BETA: ("GEN", "X"), GAMMA: ("X",), DELTA: ("OLD",)}


def test_nodes_are_placed_by_their_cluster_or_their_support(graph: graph_data.GraphData) -> None:
    clusters = {node.id: node.cluster for node in graph.nodes}
    assert clusters[DELTA] is None  # a new work without cluster, relations or PDF still appears, in the Unassigned region
    assert (clusters["block:K1"], clusters["group:G1"], clusters["question:Q1"], clusters["resource:demo-set"]) == ("c1",) * 4
    assert clusters["block:K2"] == "c1"  # no work reaches it: it stands with K1 above it
    sizes = {cluster.key: cluster.size for cluster in graph.clusters}
    assert list(sizes) == ["c1", "c2", "c3", None]
    assert (sizes["c3"], sizes[None]) == (0, 1)  # an empty cluster stays in the catalogue
    assert graph.chronology == (ALPHA, BETA, GAMMA, DELTA)
    hierarchy = next(relation for relation in graph.relations if relation.id == "block:K1/hierarchy[K2]")
    assert hierarchy.evidence == (f"{ALPHA}/implementations[B1]",)


def test_the_map_leaves_out_what_no_work_reaches_and_keeps_an_unplaced_work() -> None:
    project = _project()
    loose = schema.Resource.model_validate({"key": "loose-set", "kind": "industrial", "name": "Loose", "description": "d", "product": PRODUCT})
    blocks = (*project.taxonomy.building_blocks, *(schema.BuildingBlock(id=key, name=key, description="d") for key in ("X1", "X2")))
    groups = (*project.taxonomy.method_groups, schema.MethodGroup(id="X", name="X", description="d", members=["X1"]))
    taxonomy = dataclasses.replace(project.taxonomy, building_blocks=blocks, method_groups=groups)
    whole = graph_data.project_graph(dataclasses.replace(project, taxonomy=taxonomy, resources=dict(project.resources) | {loose.key: loose}))
    shown = graph_data.map_graph(whole)
    gone = {"resource:loose-set", "group:X", "block:X1", "block:X2"}  # alone, and a group with a member but without a work
    assert {node.id for node in whole.nodes} - {node.id for node in shown.nodes} == gone
    assert {item.owner for item in whole.evidence} - {item.owner for item in shown.evidence} == {"resource:loose-set"}
    assert [edge for edge in shown.edges if {edge.source, edge.target} & gone] == []
    assert len(whole.edges) - len(shown.edges) == 1
    assert {cluster.key: cluster.size for cluster in shown.clusters}[None] == 1  # the new work without a cluster keeps its place


def test_the_projection_holds_the_answers_in_order_and_the_map_keeps_that_of_a_question_no_work_reaches() -> None:
    project = _project()
    doubted = schema.Relation.model_validate(_relation(1, "uses", ALPHA) | {"citing": _locator("x.pdf", status="needs_review")})
    project = dataclasses.replace(project, works=dict(project.works) | {BETA: project.works[BETA].model_copy(update={"relations": [doubted]})})

    def answer(text: str, *sources: tuple[str, str]) -> schema.Answer:
        return schema.Answer(text=text, sources=[schema.AnswerSource(work=work, item=item) for work, item in sources])

    claim = (GAMMA, "claims.result")
    reached = project.taxonomy.guiding_questions[0].model_copy(update={"answer": answer("Reached", claim, (BETA, "relations[r1]"))})
    loose = schema.GuidingQuestion(id="Q9", name="Loose", task="u", description="d", answer=answer("Loose", claim))  # no group guides it
    taxonomy = dataclasses.replace(project.taxonomy, guiding_questions=(reached, loose))
    settings = project.settings.model_copy(update={"answer": answer("Own", claim)})
    graph = graph_data.project_graph(dataclasses.replace(project, settings=settings, taxonomy=taxonomy))
    quoted = graph_data.SourceView(GAMMA, "claims.result", 1, "a quote")
    cited = graph_data.SourceView(BETA, "relations[r1]", 1, "a quote")
    assert graph.answers == (
        graph_data.AnswerView(None, None, "Own", "verified", (quoted,), ()),
        graph_data.AnswerView("question:Q1", reached.name, "Reached", "unverified", (quoted, cited), ()),
        graph_data.AnswerView("question:Q9", "Loose", "Loose", "verified", (quoted,), ()),
    )
    shown = graph_data.map_graph(graph)
    assert "question:Q9" not in {node.id for node in shown.nodes}
    assert shown.answers == graph.answers


def test_an_authored_cluster_key_stays_apart_from_the_unassigned_region() -> None:
    project = _project()
    clusters = (*project.taxonomy.topic_clusters, schema.TopicCluster(key="_unassigned", label="U", short="u"))
    gamma = project.works[GAMMA]
    gamma = gamma.model_copy(update={"classification": gamma.classification.model_copy(update={"cluster": "_unassigned"})})
    taxonomy = dataclasses.replace(project.taxonomy, topic_clusters=clusters)
    graph = graph_data.project_graph(dataclasses.replace(project, taxonomy=taxonomy, works=dict(project.works) | {GAMMA: gamma}))
    placed = {node.id: node.cluster for node in graph.nodes}
    assert (placed[GAMMA], placed[DELTA]) == ("_unassigned", None)
    assert [(cluster.key, cluster.size) for cluster in graph.clusters][-2:] == [("_unassigned", 1), (None, 1)]


def test_a_sub_theme_places_its_work_in_its_cluster_and_lists_its_further_places_in_authored_order() -> None:
    project = _project()
    subs = (
        schema.TopicCluster(key="c2a", label="Sub A", short="A", parent="c2"),
        schema.TopicCluster(key="c1a", label="Sub B", short="B", parent="c1"),
        schema.TopicCluster(key="c2c", label="Sub D", short="D", parent="c2"),
    )
    taxonomy = dataclasses.replace(project.taxonomy, topic_clusters=(*project.taxonomy.topic_clusters, *subs))
    update = {"cluster": "c2a", "also_clusters": ["c2", "c2a", "c1a", "c2c", "c3", "c1", "c1a"]}
    gamma = project.works[GAMMA].model_copy(update={"classification": project.works[GAMMA].classification.model_copy(update=update)})
    graph = graph_data.project_graph(dataclasses.replace(project, taxonomy=taxonomy, works=dict(project.works) | {GAMMA: gamma}))
    assert [cluster.key for cluster in graph.clusters] == ["c1", "c2", "c3", None]  # sub-themes are no clusters of the page
    node = next(node for node in graph.nodes if node.id == GAMMA)
    assert (node.cluster, node.subtheme, node.subtheme_key) == ("c2", "Sub A", "c2a")
    # without its own root and sub-theme and each place once: a sub-theme of another theme, one of its own, two roots
    assert node.elsewhere == (
        graph_data.Membership("c1", "c1a", "Sub B", None),
        graph_data.Membership("c2", "c2c", "Sub D", None),
        graph_data.Membership("c3", None, "C3", None),
        graph_data.Membership("c1", None, "C1", None),
    )


def test_a_tie_of_summed_incidences_falls_to_the_taxonomy_order() -> None:
    """Six incidences of weight 0.1 through one block tie with six through two blocks, whatever partial sums round to."""
    one = _work("2020_One_Work", 2020, "c1", relations=[_relation(number, "uses_block", "Ka") for number in range(1, 7)])
    two = _work("2021_Two_Work", 2021, "c2", relations=[_relation(number, "uses_block", "Kb" if number <= 3 else "Kc") for number in range(1, 7)])
    weights = schema.EdgeTypeWeights(cites=1, compares=1, uses=1, extends=1, hierarchy=1, block=0.1, describes=1, refers=1)
    settings = schema.ProjectSettings(schema_version=3, title="T", language="en", search_allowed=False, edge_type_weights=weights)
    blocks = tuple(schema.BuildingBlock(id=key, name=key, description="d") for key in ("Ka", "Kb", "Kc"))
    groups = (schema.MethodGroup(id="G1", name="G", description="d", members=["Ka", "Kb", "Kc"]),)
    clusters = tuple(schema.TopicCluster(key=key, label=key, short=key) for key in ("c1", "c2"))
    taxonomy = store.Taxonomy((), clusters, groups, blocks, (), (), ())
    graph = graph_data.project_graph(store.Project(settings, taxonomy, {work.key: work for work in (one, two)}, {}))
    placed = {node.id: node.cluster for node in graph.nodes}
    assert (placed["block:Ka"], placed["block:Kb"], placed["group:G1"]) == ("c1", "c2", "c1")


def test_a_node_takes_the_sub_theme_with_the_largest_support_and_lists_the_places_of_its_works() -> None:
    """Sub-themes: c1b before c1a in the taxonomy; wa and wq in c1a, wb in c1b, wr in c1 without one, wo in c2."""

    def work(key: str, cluster: str, uses: dict[str, int]) -> schema.Work:
        relations = [_relation(number, "uses_block", block) for number, block in enumerate((b for b, n in uses.items() for _ in range(n)), 1)]
        return _work(key, 2020, cluster, relations=relations)

    works = [
        work("2020_A_Work", "c1a", {"Ka": 2, "Kb": 1, "Kd": 1, "Kf": 1, "Kg": 1, "Kh": 1}),
        work("2020_B_Work", "c1b", {"Ka": 1, "Kb": 1, "Ke": 2, "Kg": 1, "Kh": 1}),
        work("2020_R_Work", "c1", {"Kc": 1, "Kg": 1}),
        work("2020_O_Work", "c2", {"Kd": 3, "Kg": 5, "Kh": 5}),
        work("2020_Q_Work", "c1a", {"Kh": 1}),
    ]
    weights = schema.EdgeTypeWeights(cites=1, compares=1, uses=1, extends=1, hierarchy=1, block=1, describes=3, refers=1)
    settings = schema.ProjectSettings(schema_version=3, title="T", language="en", search_allowed=False, edge_type_weights=weights)

    def resource(key: str, links: list[tuple[str, str, str]]) -> schema.Resource:
        work_links = [{"id": ident, "work": work, "role": role, "reason": "r", "locator": _locator(f"{work}.pdf")} for ident, work, role in links]
        return schema.Resource.model_validate({"key": key, "kind": "dataset", "name": "H", "description": "d", "work_links": work_links})

    heavy = resource("heavy-set", [("l1", "2020_A_Work", "describes"), ("l2", "2020_B_Work", "uses"), ("l3", "2020_B_Work", "uses")])
    light = resource("light-set", [("l1", "2020_A_Work", "describes"), ("l2", "2020_B_Work", "uses")])
    blocks = tuple(schema.BuildingBlock(id=f"K{letter}", name=letter, description="d") for letter in "abcdefgh")
    groups = (schema.MethodGroup(id="G1", name="G", description="d", members=["Ke", "Kf"]),)
    clusters = (
        schema.TopicCluster(key="c1", label="C1", short="c1"),
        schema.TopicCluster(key="c2", label="C2", short="c2"),
        schema.TopicCluster(key="c1b", label="Sub B", short="b", parent="c1"),
        schema.TopicCluster(key="c1a", label="Sub A", short="a", parent="c1"),
    )
    taxonomy = store.Taxonomy((), clusters, groups, blocks, (), (), ())
    graph = graph_data.project_graph(
        store.Project(settings, taxonomy, {item.key: item for item in works}, {item.key: item for item in (heavy, light)})
    )
    placed = {node.id: (node.cluster, node.subtheme_key, node.subtheme) for node in graph.nodes}
    elsewhere = {node.id: node.elsewhere for node in graph.nodes}
    sub_a, sub_b = ("c1", "c1a", "Sub A"), ("c1", "c1b", "Sub B")
    assert placed["resource:heavy-set"] == ("c1", "c1a", "Sub A")  # summed weights 3 against 1 + 1, not 1 link against 2
    assert elsewhere["resource:heavy-set"] == (graph_data.Membership(*sub_b, 1),)  # two links of the work in c1b count once
    assert elsewhere["resource:light-set"] == (graph_data.Membership(*sub_b, 1),)
    assert elsewhere["block:Kb"] == (graph_data.Membership(*sub_a, 1),)  # the tie chose c1b, so c1a is further
    assert elsewhere["block:Kc"] == elsewhere["2020_Q_Work"] == ()  # one place only
    assert elsewhere["block:Kd"] == (graph_data.Membership(*sub_a, 1),)  # its own place is the cluster c2 as a whole
    assert elsewhere["group:G1"] == (graph_data.Membership(*sub_a, 1),)  # through its members: c1a for Kf, c1b for Ke
    # c1b before c1a in the taxonomy, c1 before both; c2 holds the node by summed weights, 5 links of one work
    assert elsewhere["block:Kg"] == (graph_data.Membership("c1", None, "C1", 1), graph_data.Membership(*sub_b, 1), graph_data.Membership(*sub_a, 1))
    assert elsewhere["block:Kh"] == (graph_data.Membership(*sub_a, 2), graph_data.Membership(*sub_b, 1))  # the most works first
    assert placed["2020_A_Work"] == ("c1", "c1a", "Sub A")  # a work keeps its own sub-theme
    assert placed["block:Ka"] == ("c1", "c1a", "Sub A")  # support 2 against 1
    assert placed["block:Kb"] == ("c1", "c1b", "Sub B")  # a tie falls to the taxonomy order, not to the key
    assert placed["block:Kc"] == ("c1", None, None)  # its only work has no sub-theme
    assert placed["block:Kd"] == ("c2", None, None)  # the works of the other cluster do not count
    assert placed["group:G1"] == ("c1", "c1b", "Sub B")  # through its members: 2 for c1b against 1 for c1a
    assert placed["block:Kf"] == ("c1", "c1a", "Sub A")


def test_a_question_stands_with_the_works_that_answer_it_and_its_group_with_all_works_of_its_blocks() -> None:
    project = _project()
    questions = [schema.GuidingQuestion(id=key, name=key, task="the same", description="d") for key in ("Q1", "Q2", "Q3")]
    groups = (schema.MethodGroup(id="G1", name="G", description="d", guides=["Q1", "Q2", "Q3"], members=["K1"]),)
    how = {"text": "h", "locator": _locator("a.pdf")}

    def work(key: str, cluster: str, question: str) -> schema.Work:
        steps = [{"block": "K1", "question": question}]
        return _work(
            key, 2020, cluster, implementations=[{"legacy_id": key, "name": "n", "question": "q", "task": "t", "how": how, "assignments": steps}]
        )

    works = [work("2020_A_Work", "c1", "Q1"), *(work(f"2020_{name}_Work", "c2", "Q2") for name in "BC")]
    taxonomy = dataclasses.replace(project.taxonomy, guiding_questions=tuple(questions), method_groups=groups)
    graph = graph_data.project_graph(store.Project(project.settings, taxonomy, {item.key: item for item in works}, {}))
    placed = {node.id: (node.cluster, node.elsewhere) for node in graph.nodes if node.hierarchy}
    assert (placed["question:Q1"], placed["question:Q2"]) == (("c1", ()), ("c2", ()))
    assert placed["group:G1"] == placed["question:Q3"] == ("c2", (graph_data.Membership("c1", None, "C1", 1),))  # nothing answers Q3 yet


def test_an_excluded_work_leaves_the_projection_with_every_relation_that_touches_it() -> None:
    project = _project()
    graph = graph_data.project_graph(dataclasses.replace(project, exclusions=(schema.Exclusion(id=ALPHA, reason="off topic"),)))
    assert ALPHA not in {node.id for node in graph.nodes}
    assert not [relation.id for relation in graph.relations if ALPHA in (relation.source, relation.target)]  # Beta's r1 and link l1 gone
    assert not [edge for edge in graph.edges if ALPHA in (edge.source, edge.target)]
    assert not [item.id for item in graph.evidence if item.id.startswith(f"{ALPHA}/") or item.id == "resource:demo-set/work_links[l1]"]
    assert next(relation for relation in graph.relations if relation.id == "block:K1/hierarchy[K2]").evidence == ()  # Alpha's B1 gone
    assert (graph.diagnostics.invalid_references, graph.chronology, graph.implementations) == ((), (BETA, GAMMA, DELTA), ())


def test_an_excluded_resource_leaves_the_projection_with_its_links_and_an_excluded_candidate_changes_nothing(graph: graph_data.GraphData) -> None:
    excluded = [schema.Exclusion(id=name, reason="off topic") for name in ("demo-set", "W77")]
    shown = graph_data.project_graph(dataclasses.replace(_project(), exclusions=tuple(excluded)))
    gone = "resource:demo-set"
    assert {node.id for node in graph.nodes} - {node.id for node in shown.nodes} == {gone}
    assert not [item.id for item in (*shown.relations, *shown.evidence) if item.id.startswith(gone)]
    assert not [edge for edge in shown.edges if gone in (edge.source, edge.target)]
    assert graph_data.project_graph(dataclasses.replace(_project(), exclusions=(excluded[1],))) == graph


def test_a_matrix_colour_is_written_as_its_two_values() -> None:
    project = _project()
    code = schema.MatrixCode(code="R", meaning="r", colour=schema.Colour(light="#176356", dark="#77d6bd"))
    settings = project.settings.model_copy(update={"matrices": [schema.MatrixSpec(key="m", label="M", codes=[code])]})
    document = json.loads(graph_data.to_json(graph_data.project_graph(dataclasses.replace(project, settings=settings))))
    assert document["vocabulary"]["matrices"][0]["colours"] == [["R", {"light": "#176356", "dark": "#77d6bd"}]]


def test_the_page_ends_its_help_with_where_the_works_come_from_only_after_a_search() -> None:
    hit = schema.Candidate.model_validate({"id": "W1", "title": "T", "discoveries": [{"run": "r1", "route": "query", "query": "q"}]})
    graphs = (graph_data.project_graph(_project(), found) for found in ([hit], []))
    searched, unsearched = (graph_page.render_page(g, graph_layout.compute_overview(g), pdf_paths={}, dark=False).html for g in graphs)
    sentence = "4 Arbeiten: 0 unter den Treffern der Suche in OpenAlex (1 Suchphrase, 1 Treffer), 4 weitere mitgebracht oder einzeln ergänzt."
    assert f"unter der Karte.</p><p>{sentence}</p></details>" in searched
    assert "unter der Karte.</p></details>" in unsearched


def test_a_keyword_group_with_its_own_menu_leaves_the_keyword_groups() -> None:
    project = _project()
    keywords = (schema.KeywordGroup(group="Topics", terms=["cloud"]), schema.KeywordGroup(group="Region", terms=["south", "north"], menu=True))
    vocabulary = graph_data.project_graph(dataclasses.replace(project, taxonomy=dataclasses.replace(project.taxonomy, keywords=keywords))).vocabulary
    assert (vocabulary.keyword_groups, vocabulary.keyword_menus) == ((("Topics", ("cloud",)),), (("Region", ("south", "north")),))


def test_a_label_names_the_first_two_keywords_unless_the_work_chooses_its_own() -> None:
    project = _project()
    terms = ["cloud", "radar", "north"]
    chosen = {ALPHA: schema.Display(title="A", keywords=terms), BETA: schema.Display(title="B", keywords=terms, display_keywords=["north"])}
    works = {key: work.model_copy(update={"display": chosen.get(key, work.display)}) for key, work in project.works.items()}
    named = {node.id: node.work.display_keywords for node in graph_data.project_graph(dataclasses.replace(project, works=works)).nodes if node.work}
    assert named == {ALPHA: ("cloud", "radar"), BETA: ("north",), GAMMA: (), DELTA: ()}


def test_shuffled_inputs_give_byte_identical_json_and_node_ids_round_trip(graph: graph_data.GraphData) -> None:
    shuffled = graph_data.project_graph(_project(shuffled=True))
    assert graph_data.to_json(shuffled) == graph_data.to_json(graph)
    for node in graph.nodes:
        assert graph_data.split_node_id(node.id) == (node.kind, node.key)
    assert graph_data.split_node_id(graph_data.node_id("block", "a:b|c")) == ("block", "a:b|c")
    assert "|" not in graph_data.node_id("resource", "x|y")
    with pytest.raises(ValueError, match="no known kind"):
        graph_data.split_node_id("tier:K1")
