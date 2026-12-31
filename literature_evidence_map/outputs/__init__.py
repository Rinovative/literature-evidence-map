"""
Rendered outputs of a literature project (REFERENCE.md section 6).

Provides:
- agent_files: `marks`, `answer_path` and `read_lines`, the files an agent answers line by line
- bib: `render` and `select`, the `.bib` of a project's shown works with its diagnostics, and the verbatim selection of
  its entries by key
- bib_subset: `write_subset`, a built `.bib` cut down to the entries a paper cites, as a file in `outputs/`
- build: `build_outputs`, the page, the workbook, the deck and the `.bib` of a project written into
  its `outputs/`, also in its second language once translated, with the check report in `records/reports/`, under the project lock
- citations: `read_keys`, the keys a LaTeX `.aux` or `.tex` file or a key list cites
- checks: `item_status` with `STATUS_LABELS`, the one rule by which the outputs mark what the code could not confirm
  (`unverified`, `missing`; an item that needs no quote has no status), `bibliography_found`, whether OpenAlex or
  Crossref gave a work's bibliography, and `origin_sentence`, how the shown works got into the project
- connections: `connect`, a step in which an agent gives the connections of the deck's diagrams their few words, and
  `missing`, how many still lack them
- diagrams: `layout` and `places`, the slides of the connections at the end of the deck: boxes, arrows and texts with their places
- figures: `write_previews`, the crops of works' figures as the deck cuts them and every page with a figure, as images
  in the cache folder
- foundations: `foundations`, `bases`, `resources` and `names`, the works other works build on, with what they build on
  themselves, their resources and the names a diagram shows them by
- graph_data: `project_graph` and `to_json`, the projection of a project onto the nodes, edges, relation records and
  evidence items of the literature-network page, with `node_id` and `split_node_id`
- graph_layout: `compute_overview`, `get_layout_graph` and `to_json`, the overview geometry of a projection: positions, label
  and caption boxes, regions, routes, bands, bounds and their hash
- graph_payloads: `page_payloads`, the adapter of a projection and its overview geometry onto the payloads the page's
  renderer reads, with the evidence status of every shown item
- graph_page: `render_page`, the self-contained offline literature-network page of a projection and its overview geometry,
  and its diagnostics
- missing: `write_missing`, the works without a PDF as a `.bib` for a reference manager and as a page of links by publisher
- report: `render_report` and `record_hashes`, the check report of a build: counts, open items, hints, 10 statements to
  check against the PDF and the works new or changed since the previous build
- slide_texts: `Text` with `fit`, `one_line` and `line_count`, a text of the deck and the room it needs
- slides: `build_slides` and `has_texts`, the deck of a project from one template: the short answers, contents, topics by
  tier, per tier an overview table, detail slides and figure slides, and at the end the connections
- status: `project_status`, the counts of a project's state: works, evidence items by status and what is still open
- translation: `translate`, a step of the translation of a project's own texts by agents, and `second_set`, the project
  in its second language for `build`
- xlsx: `build_xlsx`, the workbook of a project: works, matrices, methods, relations and implementations, unverified items marked
"""

from . import outputs_agent_files as agent_files
from . import outputs_bib as bib
from . import outputs_bib_subset as bib_subset
from . import outputs_build as build
from . import outputs_checks as checks
from . import outputs_citations as citations
from . import outputs_connections as connections
from . import outputs_diagrams as diagrams
from . import outputs_figures as figures
from . import outputs_foundations as foundations
from . import outputs_graph_data as graph_data
from . import outputs_graph_layout as graph_layout
from . import outputs_graph_page as graph_page
from . import outputs_graph_payloads as graph_payloads
from . import outputs_missing as missing
from . import outputs_report as report
from . import outputs_slide_texts as slide_texts
from . import outputs_slides as slides
from . import outputs_status as status
from . import outputs_translation as translation
from . import outputs_xlsx as xlsx

__all__ = [
    "agent_files",
    "bib",
    "bib_subset",
    "build",
    "checks",
    "citations",
    "connections",
    "diagrams",
    "figures",
    "foundations",
    "graph_data",
    "graph_layout",
    "graph_page",
    "graph_payloads",
    "missing",
    "report",
    "slide_texts",
    "slides",
    "status",
    "translation",
    "xlsx",
]
