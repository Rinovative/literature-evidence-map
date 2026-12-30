**[Open the demo knowledge graph](https://rinovative.github.io/literature-evidence-map/demo/diffusion.html)**: twelve open-access papers on diffusion models, live in your browser.

# Literature Evidence Map

**From a research question to a literature map you can check, quote by quote.** You work with an AI agent (an LLM such as Claude, in Claude Code) in a chat. It searches OpenAlex, fetches open-access PDFs, reads and classifies the works with you and files every statement with a quote. The code checks each quote verbatim in the PDF and marks what it cannot confirm as unverified. Whether a statement follows from its quote is the agent's judgement, so read the quote before you rely on it.

[![The whole knowledge graph of a demo project: four guiding questions lead through method groups and building blocks to twelve papers, grouped into four topic clusters and linked by what builds on what](docs/images/network-overview.png)](https://rinovative.github.io/literature-evidence-map/demo/diffusion.html)

## 📌 Overview

A build gives, by default:

- **Knowledge graph (HTML):** an interactive page that opens with a short answer to each guiding question and leads from question to method to work, with the links between the works.
- **Workbook (xlsx):** for filtering and comparing: every work with its result and limit, a sheet per rating matrix, the works by method, which works build on which, and how each one realises a method, with page and check status.
- **Deck (pptx):** the short answers and a table of the works by topic, followed by detail slides of the works the agent or you choose, with figures cut from their PDFs, and on request diagrams of how the works build on each other and compare, with what each one takes over and its page; a project that sorts its works into tiers (how central a work is to it) gets a chapter per tier.
- **BibTeX (`.bib`):** for biber, BibTeX, Citavi and Zotero.

The project lists which of the knowledge graph, workbook and deck it wants; the `.bib` and a check report come with every build.

**Who does what.** The agent does the judgement: it talks the scope through with you, reads and classifies the works and picks the quotes. This is what uses your Claude plan. The code does the mechanics without a model call: it gathers the literature you already have, searches OpenAlex, ranks the hits, downloads open-access PDFs, names every PDF and files it by topic, finds which works cite each other, and builds the outputs.

A project is written in English or German, and its outputs can be built in both. The tool was developed and tested with Claude Code. Other agents with shell access can follow the skill's Markdown guide, but this is untested.

<table>
  <tr>
    <td width="50%"><img src="docs/images/network-paper.png" width="100%" alt="A selected paper with its direct neighbours, in the light theme"></td>
    <td width="50%"><img src="docs/images/network-quotes.png" width="100%" alt="The detail panel of a paper: every statement with its checked quote, page and place, one further passage unfolded"></td>
  </tr>
  <tr>
    <td>Select a paper and the map lights up the papers it builds on, cites or is cited by, and the blocks it shows.</td>
    <td>Every statement with its quote, page and place, checked in the PDF.</td>
  </tr>
</table>

The pictures show a demo project with twelve open-access arXiv papers on diffusion models for image generation. [Open the demo knowledge graph](https://rinovative.github.io/literature-evidence-map/demo/diffusion.html) in your browser, or download its [deck](docs/demo/diffusion.pptx) and [workbook](docs/demo/diffusion.xlsx). The demo leaves out the PDFs, so a PDF link only shows where the project files the PDF, and its deck has no figures. Its tab "Architecture" builds up a small text-to-image system in four stages, each block with the papers it comes from; a project gets this tab only when you ask for it.

<details>
<summary><strong>Show the demo's PDF folders</strong></summary>

```text
pdfs/
├── 01_Foundations/
│   ├── 2020_Ho_Jain_etal_Denoising_Diffusion_Probabilistic_Models.pdf
│   ├── 2020_Song_SohlDickstein_etal_Score_Based_Generative_Modeling_through_Stochastic_Differential_Equations.pdf
│   └── G/                 # the works of a tier that is not core, here «Foundations»
│       ├── 2015_SohlDickstein_Weiss_etal_Deep_Unsupervised_Learning_using_Nonequilibrium_Thermodynamics.pdf
│       └── 2019_Song_Ermon_Generative_Modeling_by_Estimating_Gradients_of_Data_Distribution.pdf
├── 02_Sampling/           # four works
├── 03_Guidance/           # two works
└── 04_Architectures/      # two works
```

</details>

## ⚙️ Setup

You need [Claude Code](https://code.claude.com/docs/en/setup) on Linux, or on Windows inside [WSL](https://learn.microsoft.com/windows/wsl/install). macOS is not supported yet. A project uses noticeably more of your Claude plan than an ordinary chat and can take several sessions.

Once, in a Linux or WSL terminal:

```bash
mkdir ~/literature && cd ~/literature
claude plugin marketplace add Rinovative/literature-evidence-map --scope project && claude plugin install literature-evidence-map@literature-evidence-map --scope project
```

Then start `claude` in that folder and write what you want to do. The agent sets up the rest, and updates or removes the tool when you ask.

Two free additions are optional. In the first session the agent explains them, lets you choose and leads you through the setup:

- **[OpenAlex](https://openalex.org) key:** the search finds more papers.
- **[Zotero](https://www.zotero.org)** with [a small plugin](zotero-plugin/README.md): looks by itself for PDFs that are not freely available.

Questions, problems or ideas: [open an issue](https://github.com/Rinovative/literature-evidence-map/issues).

## 💬 Usage

Order literature you have (folders with PDFs, `.bib` or `.ris` lists, Zotero collections, other projects of this tool), discuss an idea or a question, or go on from an earlier chat; one project or many at once. The agent names the options, recommends a setting for each, and works by itself after your confirmation. Messages could read:

```text
Start a new literature project on <topic>.
Start a project from this conversation: <path to an exported chat>.
Take my Zotero collection <name> as the literature, without searching for more.
Set up Zotero, so that it looks for the missing PDFs by itself.
Make a project of each of my collections <X>, <Y> and the folder <Z>, one after the other, without asking me in between.
Import the PDFs I put into projects/<project>/inbox/.
Continue <project>: search for more work on <direction> and fetch the open-access PDFs.
Build the outputs.
Build the outputs in English as well.
Cut the .bib to the citations of my paper <paper>.aux.
```

The [user guide](plugins/literature-evidence-map/skills/literature-evidence-map/GUIDE.md) lists everything else you can ask for, from the start of a project to its outputs, each with an example of what to say. Or ask the agent: it knows the guide.

<details>
<summary><strong>Show the workspace folders</strong></summary>

```text
~/literature/
├── .cache/            # API answers and page texts, shared by all projects
├── .secrets/api.env   # optional: your keys for OpenAlex and Zotero, never printed by the agent
└── projects/
    └── <project>/             # one folder per literature project
        ├── <project>/         # the folder to pass on or download
        │   ├── outputs/       # what you open: knowledge graph, workbook, deck and .bib of the last build
        │   └── pdfs/          # the PDFs of the works, in a folder per topic cluster and sub-theme
        ├── inbox/             # your own PDFs, to be imported; emptied once they are filed
        └── records/           # kept by the agent: settings, works, taxonomy, candidates, reports
```

To share a project, pass on the inner `<project>/` folder as a whole: the links from the outputs to the PDFs work inside it. `records/` stays with you, since it holds your conversations with the agent. Many papers are under a licence that does not allow passing their PDFs on; then share `outputs/` alone, where the links to the PDFs lead nowhere but the quotes with their pages still stand. On Windows keep the folder at a short path such as `Downloads`.

</details>

## 📂 Repository Structure

- **Development:** [docs/development.md](docs/development.md)
- **ICE cluster at OST** (team-internal): [docs/ice.md](docs/ice.md)

<details>
<summary><strong>Show repository structure</strong></summary>

```text
.
├── .claude-plugin/
│   └── marketplace.json              # plugin marketplace of this repository
├── .github/workflows/
│   └── quality.yml                   # CI: history guard, lint, format, types, tests
├── docs/
│   ├── demo/                         # the demo's knowledge graph, deck and workbook (GitHub Pages)
│   ├── images/                       # pictures of this README
│   ├── zotero/                       # the built Zotero plugin (GitHub Pages)
│   ├── .nojekyll                     # GitHub Pages: serve docs/ as it is
│   ├── 404.html                      # GitHub Pages: answers the demo's PDF links
│   ├── development.md                # checkout, releases, dependencies, map layout
│   └── ice.md                        # the ICE cluster at OST (team-internal)
├── ice/
│   ├── AGENTS.md                     # rules for agents on the ICE cluster
│   └── provision_native.sh           # builds the Python environment in a Slurm job
├── literature_evidence_map/          # the command `literature-evidence-map`
│   ├── cli/                          # subcommands
│   ├── common/                       # paths, atomic writes, project locks
│   ├── evidence/                     # quote check, OCR, figure crops
│   ├── extraction/                   # PDF page texts, files for reading agents
│   ├── layout/                       # map layout
│   ├── outputs/                      # knowledge graph, workbook, deck, .bib, status and build
│   ├── project/                      # data model, keys, candidates, store
│   ├── sources/                      # OpenAlex and Crossref, collect, search, rank, fetch, import, citations
│   ├── __init__.py
│   └── __main__.py                   # `python -m literature_evidence_map`
├── plugins/literature-evidence-map/  # the Claude Code plugin
│   ├── .claude-plugin/
│   │   └── plugin.json               # plugin manifest
│   ├── agents/
│   │   ├── reader.md                 # the reading agent: reads page texts, writes update files
│   │   └── writer.md                 # the writing agent: answers the open files of `translate` and `connections`
│   └── skills/literature-evidence-map/
│       ├── sites/
│       │   └── ice.md                # site rules for the ICE cluster
│       ├── GUIDE.md                  # everything a user can ask for and choose
│       ├── REFERENCE.md              # contracts: folders, commands, data model, quote check, outputs
│       ├── SETUP.md                  # first session: OpenAlex and Zotero explained, chosen and set up
│       ├── START.md                  # starting projects: ways to start, settings, how to settle them
│       └── SKILL.md                  # the agent's guide to the toolbox
├── scripts/                          # internal tools of the author
│   ├── demo_site.py                  # pictures and link check of the published demo
│   └── zotero_plugin.py              # builds the Zotero plugin
├── tests/                            # unit and browser tests
├── zotero-plugin/                    # source of the Zotero plugin that searches by itself
├── .gitignore
├── AGENTS.md                         # rules for agents working on the code
├── LICENSE.md                        # MIT License
├── pyproject.toml                    # dependencies, entry point, tool settings
├── README.md
└── uv.lock                           # locked dependency versions
```

</details>

## 📄 License

This project is released under the [MIT License](LICENSE.md).
