**[Open the demo knowledge graph](https://rinovative.github.io/literature-evidence-map/demo/diffusion.html)**: twelve open-access papers on diffusion models, live in your browser.

# Literature Evidence Map

**From a research question to a literature map you can check, quote by quote.** You work with an AI agent (an LLM such as Claude, in Claude Code) in a chat. It searches OpenAlex, fetches open-access PDFs, reads and classifies the works with you and files every statement with a quote. The code checks each quote verbatim in the PDF and marks what it cannot confirm as unverified. Whether a statement follows from its quote is the agent's judgement, so read the quote before you rely on it.

[![The whole knowledge graph of a demo project: four guiding questions lead through method groups and building blocks to twelve papers, grouped into four topic clusters and linked by what builds on what](docs/images/network-overview.png)](https://rinovative.github.io/literature-evidence-map/demo/diffusion.html)

## 📌 Overview

A finished project gives you, by default:

- **Knowledge graph (HTML):** an interactive page that opens with a short answer to each guiding question and leads from question to method to work, with the links between the works.
- **Workbook (Excel):** a row per work with its result, its limit and the number of unchecked statements, and further sheets by method, by what builds on what, and for your own rating tables. The quotes and their pages are in the knowledge graph.
- **Slides (PowerPoint):** the short answers, a table of the works by topic and detail slides with figures from the PDFs; on request diagrams of how the works build on each other.
- **Reference list (`.bib`):** for LaTeX, Citavi and Zotero.

You choose which of the knowledge graph, workbook and slides you want; the reference list and a check report always come with them.

**Who does what.** The agent does the judgement: it talks the scope through with you, reads and classifies the works and picks the quotes. This is what uses your Claude plan. The code does the mechanics without a model call: it gathers the literature you already have, searches OpenAlex, ranks the hits, downloads open-access PDFs, names every PDF and files it by topic, finds which works cite each other, and builds the outputs.

A project is written in English or German, and its outputs can be built in both. The tool was developed and tested with Claude Code. Other agents with shell access can follow the skill's Markdown guide, but this is untested.

<table>
  <tr>
    <td width="50%"><img src="docs/images/network-paper.png" width="100%" alt="A selected paper with its direct neighbours"></td>
    <td width="50%"><img src="docs/images/network-quotes.png" width="100%" alt="The detail panel of a paper: every statement with its checked quote, page and place, one further passage unfolded"></td>
  </tr>
  <tr>
    <td>Select a paper and the map lights up the papers it builds on, cites or is cited by, and the blocks it shows.</td>
    <td>Every statement with its quote, page and place, checked in the PDF.</td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/images/deck-answers.png" width="100%" alt="The deck's slide «In short»: four guiding questions, each with its answer and the pages it comes from"></td>
    <td width="50%"><img src="docs/images/workbook-works.png" width="100%" alt="The workbook's sheet «Works»: a row per paper with its citation, its theme and its result"></td>
  </tr>
  <tr>
    <td>The slides start with the short answers; each source opens the PDF at its page.</td>
    <td>The workbook has a row per paper, here with three of its columns, to filter and sort.</td>
  </tr>
</table>

The pictures show a demo project with twelve open-access arXiv papers on diffusion models for image generation. [Open the demo knowledge graph](https://rinovative.github.io/literature-evidence-map/demo/diffusion.html) in your browser, or download its [slides](docs/demo/diffusion.pptx) and [workbook](docs/demo/diffusion.xlsx). The demo leaves out the PDFs, so a PDF link only shows where the project files the PDF, and its slides have no figures.

<details>
<summary><strong>Planning a system of your own? Show the tab "Architecture"</strong></summary>

Ask the agent for this tab. It draws the system block by block and says for each block which papers it comes from. The demo plans a small text-to-image system this way:

![The Architecture tab of the demo at stage S4: a drawing of nine blocks joined by coloured arrows, with the block "Denoising network" chosen and its four papers beside the drawing](docs/images/architecture-drawing.png)

1. **Choose a stage** above the drawing. Each stage adds something to the one before; what is new has a blue frame, optional parts a dashed one, and alternatives to choose from are orange.
2. **Click a block.** Its papers appear beside the drawing, here four for the denoising network, and below stands what the block does and what it takes from each paper:

![The explanation of the chosen block: its role, its input, what is still to decide, and four papers, each with what the block takes from it](docs/images/architecture-block.png)

3. **Click a paper** to see its result, its limit and its quotes.

The texts of this tab are the agent's own; the checked quotes stand with each paper.

</details>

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

You need [Claude Code](https://code.claude.com/docs/en/overview) (in VS Code, the desktop app or a terminal) and [Git](https://git-scm.com/downloads) on Windows, macOS or Linux. The tool itself is free and runs on your Claude plan.

1. Make a folder for your literature, for example `literature`, and open Claude Code in it. A folder that already holds your papers is fine too.
2. Write in the chat:

   ```text
   Set up the plugin https://github.com/Rinovative/literature-evidence-map
   ```

3. Claude sets the plugin up for this folder only. Claude Code asks for your permission a few times on the way.
4. Claude asks what you want to do and whether it may install the tool's program. Answer both at once, in your own words and your own language:

| You have | Write for example | What happens |
| --- | --- | --- |
| **Papers as PDFs** | Sort the PDFs in Downloads and in the folder Pumps on my desktop, don't search for more. | You get copies in a folder per topic and a map of what they say. Name the folders where they lie: you move and rename nothing. |
| **Only a topic or a question** | What makes heat pumps quieter? I need a quick overview for Thursday. | Claude searches, downloads the free PDFs, reads and orders them. |
| **A reference list** (`.bib`, `.ris`) | Check the entries of thesis.bib. | Each entry is looked up. You get what is wrong and a corrected copy with your citation keys, and a map if you want one. |
| **Collections in Zotero** | Make a project of each of my three collections. | You export them once, which needs no setup; your library stays unchanged. |
| **An idea, or an earlier chat** | Let's discuss how to detect leaks in heating pipes. Here is my chat export: … | You talk it through, with papers looked up alongside. |
| **No plan yet** | I don't know yet what I can do with it. | Claude asks two or three questions and makes a proposal. |

Before the work begins, Claude says in one message what you will get, what you can choose and how long it takes, and waits for your yes. **Your files stay as they are:** the project works on copies, and Claude asks whether it may delete the originals after copying. **Confidential files:** what Claude reads goes to Anthropic, so keep them out of the folders you name.

Reading papers in full is what uses your Claude plan most, and the plan's limits hold for your other chats with Claude too. How many papers fit depends on the plan, the model and their length, so begin with a small first look, on Claude Pro with about six.

<details>
<summary><strong>Rather by hand, in a terminal</strong></summary>

In the folder (on Windows in PowerShell), then start `claude` there:

```bash
claude plugin marketplace add Rinovative/literature-evidence-map --scope project
claude plugin install literature-evidence-map@literature-evidence-map --scope project
```

</details>

<details>
<summary><strong>Steps for Claude, when a user asks you to set this up</strong></summary>

1. Look where this chat runs. In the user's home folder, the root of a disk or a folder with other work, such as a code repository, first propose a folder of its own, for example `literature` in the home folder; on a yes make it, run the commands there and go on in this chat with it as the workspace. A folder with the user's papers is fine as it is.
2. Say in two sentences what the tool gives the user (an overview of the literature on their topic: a map for the browser, an Excel table, slides if they want them) and that Claude Code now asks for a few permissions. Then run the two commands above and `claude plugin list --json` in that folder, also when the user names none, joined with `&&` in one call, so that it asks once. Clone nothing into it. When the shell knows no `claude` (only the VS Code extension or the desktop app is installed), call the program this chat runs on, in the Bash tool, on Windows too (in PowerShell the variable is empty): `"$CLAUDE_CODE_EXECPATH" plugin …`.
3. The list names the plugin's `installPath`. In `skills/literature-evidence-map/` below it read «Workspace and installation» of `SKILL.md` and `START.md` completely, and the rest of `SKILL.md` before the work on a project begins: they hold from here on.
4. Go on in this chat, without `/reload-plugins` or a new chat: check the folder and the program's version as «Workspace and installation» says, then continue with step 2 of «The first chat in a workspace» in `START.md`. In later chats in this folder the plugin loads by itself.

</details>

<details>
<summary><strong>What gets installed, and two free additions</strong></summary>

Claude asks before it installs the tool's program, which searches, downloads, checks the quotes and builds the outputs on your computer. With it come its own Python and, if it is missing, [uv](https://docs.astral.sh/uv/), a free, open-source installer by the company Astral that fetches both. All of it lies in your user folder (some 500 MB) and needs no administrator rights. Write "remove the tool" and it goes again, the plugin too; your projects stay.

Two free additions are optional. You need neither to start; Claude offers them when your project needs one, explains them and leads you through the setup:

- **[OpenAlex](https://openalex.org) key:** the search finds more papers.
- **[Zotero](https://www.zotero.org)** with [a small plugin](zotero-plugin/README.md): looks by itself for PDFs that are not freely available.

</details>

Questions, problems or ideas: [open an issue](https://github.com/Rinovative/literature-evidence-map/issues).

## 💬 Usage

After your yes the agent works by itself; look in now and then, since a question for permission stops the work. To go on another day, open the same folder in Claude Code and write "continue". Later messages could read:

```text
Continue <project>: search for more work on <direction> and fetch the open-access PDFs.
Import the PDFs I put into projects/<project>/inbox/.
Make a project of each of the folders <X>, <Y> and <Z>, one after the other, without asking me in between.
Set up Zotero, so that it looks for the missing PDFs by itself.
Build the outputs in English as well.
Cut the .bib to the citations of my paper <paper>.aux.
```

**See whole conversations.** Four [examples](docs/examples/README.md) show everything the user and Claude wrote, and the outputs that came of it:

| Example | Field | Shows | Language |
| --- | --- | --- | --- |
| [Five PDFs of my own](docs/examples/batteries/README.md) | electrical engineering | which slides to make and what they cost, a technical question before a decision, changes in a new chat | German |
| [Only a question](docs/examples/bioprinting/README.md) | bioengineering | search, free PDFs, test conditions as a table to filter, what speaks against the answer | English |
| [Planning a plant](docs/examples/water/README.md) | chemical engineering | an idea talked through, then drawn stage by stage with the papers behind each block | English |
| [A reference list to check](docs/examples/cement/README.md) | civil engineering | an invented paper and wrong entries, a picture for the talk, outputs in two languages, a corrected `.bib` | German |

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
        │   ├── outputs/       # what you open: knowledge graph, workbook, slides and .bib of the last build
        │   └── pdfs/          # the PDFs of the works, in a folder per topic cluster and sub-theme
        ├── inbox/             # your own PDFs, to be imported; emptied once they are filed
        └── records/           # kept by the agent: settings, works, taxonomy, candidates, reports
```

</details>

**Your data.** Projects stay in your folder. Anthropic receives what the agent reads and your chat, as in every Claude Code session; the catalogues OpenAlex, Crossref and arXiv receive search phrases, titles and ids of papers, and the sites that offer a free PDF, such as PubMed Central, the request for it. Zotero is asked only when you set it up. To share a project, pass on its inner `<project>/` folder as a whole, where the links to the PDFs work. Many papers are under a licence that does not allow passing their PDFs on; then share `outputs/` alone, which still shows the quotes with their pages. `records/` holds your conversations with the agent and stays with you.

## 📂 Repository Structure

- **Development:** [docs/development.md](docs/development.md)
- **ICE cluster at OST** (team-internal): [docs/ice.md](docs/ice.md)

<details>
<summary><strong>Show repository structure</strong></summary>

```text
.
├── .claude-plugin/
│   └── marketplace.json              # plugin marketplace of this repository
├── .github/
│   ├── workflows/quality.yml         # CI: history guard, lint, format, types, tests
│   └── run_tests.sh                  # CI: pytest, its failures shown as an annotation
├── docs/
│   ├── demo/                         # the demo's knowledge graph, deck and workbook (GitHub Pages)
│   ├── examples/                     # four example projects: the whole conversation and the outputs
│   ├── images/                       # pictures of this README
│   ├── zotero/                       # the built Zotero plugin (GitHub Pages)
│   ├── .nojekyll                     # GitHub Pages: serve docs/ as it is
│   ├── 404.html                      # GitHub Pages: answers the PDF links of the demo and the examples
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
