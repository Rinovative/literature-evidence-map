# Development

For developers of the tool. Users start with [README.md](../README.md). [AGENTS.md](../AGENTS.md) holds the boundaries and invariants for agents working on the code; the contracts of the project folders, commands, data model and outputs are in [REFERENCE.md](../plugins/literature-evidence-map/skills/literature-evidence-map/REFERENCE.md), beside the skill. On the OST ICE cluster, see [ice.md](ice.md).

## Checkout

Install the command from a checkout with Python 3.12 and uv:

```bash
uv tool install .
literature-evidence-map --help
```

If the shell does not find the command, run `uv tool update-shell` once and open a new shell.

## Systems

The tool runs on Linux, macOS and Windows. What differs between them (file locks, the file system of a folder, a new name for a file, files another program has open, the longest path) stands in `literature_evidence_map/common/common_system.py`; every other module is the same code everywhere. GitHub runs the whole suite on Linux, with a Chromium for the tests of the page, and on Windows and macOS without it. On Windows it runs the tests of files, locks and projects once more on a network share, and the installed command builds a project there.

## Releases

A release is a Git tag `v<version>` whose version equals `version` in `pyproject.toml` and in `plugins/literature-evidence-map/.claude-plugin/plugin.json`; the skill names the same version, and the agent installs the command from that tag. `tests/test_cli_release.py` checks that these version strings and the install commands agree; that the tag exists on the released commit is the job of step 4.

Release steps, in this order:

1. Set the same version in `pyproject.toml`, `plugins/literature-evidence-map/.claude-plugin/plugin.json`, `zotero-plugin/manifest.json`, the skill's version sentence and the two install commands (`SKILL.md`, `sites/ice.md`), then build the Zotero plugin (below).
2. Bring `uv.lock` to the newest allowed dependency versions with `uv lock --upgrade` (on ICE: [ice.md](ice.md)), set each lower bound in `pyproject.toml` to the version now in `uv.lock`, re-lock and run the full test suite.
3. Commit on the default branch and tag the commit `v<version>`.
4. Push the branch and the tag in one atomic push, so the skill never names a missing tag: `git push --atomic origin <default branch> v<version>`.

The dependency rule: each lower bound in `pyproject.toml` is the version a release was tested with, each upper bound the next major version; a bound is raised only with a full test run.

## Map layout

The page's map layout is the same for every literature project, needs no manual work and is a deterministic build step: the same data give the same layout on the same system (sorted input, fixed seed); another system's numerical library can arrange it otherwise, for example mirrored. Cluster centres come from the quotient graph of the topic clusters, then a stress layout runs inside each cluster, followed by overlap removal of node and label boxes. A non-work node of a cluster with sub-themes belongs to the sub-theme for which its summed link weights to the cluster's works are largest (a guiding question or method group counts the links of the nodes below it). Every node stands in one place only; its further themes and sub-themes (a work's recorded ones, for every other node those of its linked works with their number) do not change the layout but travel with the page data, and the page lights their regions for the selected node. A cluster whose nodes form two or more groups (its sub-themes and, when some nodes have none, the remaining nodes as one group) is laid out nested: each group gets its own frame, placed like the clusters at the top level. The published regions are rounded outlines around the node boxes: the convex hull of the boxes of a cluster's nodes (or of a sub-theme's nodes), its corners rounded by the region's margin (40 for a cluster, 12 for a sub-theme); ellipses remain only as the layout's internal frames, which keep the clusters and groups apart. The guarantee is the box containment: a sub-theme's outline encloses the box of every node of it and keeps clear of every other node of its cluster, and a cluster's outline holds its sub-theme outlines by construction. Edge-type weights pull strongly related nodes together, and edges between clusters are bundled through ports where the line between the outline centroids leaves each outline. Positions, paths, cluster captions and sub-regions of the topic-cluster overview are computed at build time and embedded; the radial view and the compact neighbour view are laid out in the browser, the latter with the same closed-form bundling, and below a map width of 740 px the browser places the overview's cluster captions. The names of the sub-themes are always placed in the browser, because they keep their size on the screen: none covers another one or a cluster's name, and one without room is shortened or waits until the map is zoomed in. The code is `literature_evidence_map/layout/`; its quality metrics (node and label overlaps, labels over other nodes, edge crossings, cluster separation, determinism hash) are tested in `tests/test_layout_*.py` on two anonymised example graphs in `tests/fixtures/layout/`, the separation of sub-theme outlines on a synthetic graph in `tests/test_layout_result.py`, the outlines themselves in `tests/test_layout_outline.py`.

## Demo and examples

The README's pictures and its demo link come from one demo project: twelve open-access arXiv papers on diffusion models (keys and arXiv ids in `docs/404.html`), kept by the author outside the repository with its PDFs. `docs/demo/` holds the knowledge graph, deck and workbook of its latest build under fixed names (`diffusion.html`, `.pptx`, `.xlsx`); with those of the examples they are the only built outputs in Git. Decks and workbooks were added once with `git add -f`, so `.gitignore` still ignores every other such file, and the CI history check exempts only their names. GitHub Pages serves `docs/` from the default branch (`.nojekyll` turns off Jekyll). The PDFs are not published, because most of the papers' licences do not allow redistribution: the page links each PDF where the project files it, and Pages answers such a link with `docs/404.html`, which shows that place and links the paper on arXiv. After rebuilding the demo, copy the three outputs under the same names, update the list in `docs/404.html` when works or PDF names change, take the README pictures of the page again with `python scripts/demo_site.py pictures` (its slide and its sheet, `deck-answers.png` and `workbook-works.png`, are drawn like those of the examples, with the author's scripts beside the example projects), and check every PDF link with `python scripts/demo_site.py check` (with `--live` after the push, on the published site).

`docs/examples/` holds four small projects with their whole conversation (`<name>/README.md`) and their outputs as version 0.4.4 built them (`<name>/outputs/`). Both sides were played by AI agents: one as a first-time user with only the README and a card with a person's situation, one as Claude with only the installed plugin. Some files the agent made itself on the user's word (a changed copy of a deck, a picture, a page for a meeting). They are snapshots: a later version does not rebuild them. Figures from papers appear only where the papers are under CC BY. `docs/404.html` answers their PDF links, too, and `demo_site.py check` follows them.

## Zotero plugin

The Zotero plugin that searches for PDFs by itself has its source in `zotero-plugin/`. After a change there or a new version, `python scripts/zotero_plugin.py` builds `docs/zotero/literature-evidence-map.xpi` and `updates.json`, which GitHub Pages serves and from which an installed plugin updates itself; a test fails when they do not match the source. For a new major version of Zotero, try the plugin there, then raise `strict_max_version` in the manifest.
