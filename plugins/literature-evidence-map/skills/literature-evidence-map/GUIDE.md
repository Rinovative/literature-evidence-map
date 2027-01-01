# User guide: everything you can ask for

This file lists every possibility and option; the README has the basics, the agent explains the rest in the chat. Say things in your own words.

## Contents

**Set up**
- [Ways to start](#ways-to-start): the first session, your starting point and what you can bring
- [Settings of a project](#settings-of-a-project): title, language, size, who sorts, which outputs

**Collect, read and order**
- [Finding literature](#finding-literature): keywords, citations, gaps, datasets, single papers
- [PDFs that are not free](#pdfs-that-are-not-free): through Zotero, by hand, or left out
- [Reading and checking](#reading-and-checking): how much is read, second readings, corrections
- [Ordering the literature](#ordering-the-literature): questions, topics, building blocks, ratings, relations

**Use the results**
- [The knowledge graph](#the-knowledge-graph): search, views, filters, check status
- [The workbook](#the-workbook): comparison, ratings, methods, implementations
- [The deck](#the-deck): tables, diagrams, figures, your own design
- [The bib file and your paper](#the-bib-file-and-your-paper): current data, only the cited entries
- [A second language](#a-second-language): English and German side by side

**Keep and share**
- [Keeping a project up to date](#keeping-a-project-up-to-date): its state, new literature, fresh outputs
- [Several projects](#several-projects): many at once, without interruptions
- [Sharing](#sharing): with a group or with others
- [Keys, updates, removal and your Claude plan](#keys-updates-removal-and-your-claude-plan)
- [Limits](#limits): what the tool does not do

## Ways to start

**Your starting point**

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Order your papers | "Sort the PDFs in <folder>" | Copies in a folder per topic and a list or map of what they say; further search only if you want it. On a small plan they can first be sorted by their abstracts, and you choose which are read in full. |
| Check a reference list | "Check the entries of thesis.bib" | What is wrong in it, and a corrected copy with your citation keys; the missing PDFs and a map if you want them. With LaTeX cite from the copy; in Citavi, EndNote or Zotero correct the entries by the list, since an import can double them. |
| Find papers | "Start a project on <topic>" | A few questions, a short look on the web, then search and reading. |
| Sharpen an idea | "Let's discuss my question" | Discussion with papers looked up alongside. |
| Use an earlier chat | "Start from <chat export>" | A summary of where it stands, then work goes on. |
| Continue | "What projects do I have?" | Titles, paper counts and open points. |
| Advice | "Where do I begin?" | Two or three questions, then a recommendation. |

You can bring:

- PDFs: folders with subfolders, wherever they lie, archives (the agent unpacks them), or files given in the chat.
- Reference lists ending in .bib or .ris (from Citavi, EndNote, Mendeley and others).
- A Zotero collection, best exported with its files.
- The reference list of your paper or thesis, as PDF or text.
- Another project of this tool.

**Your files stay as they are.** You need not move, copy or rename anything: the project works on copies, with readable names and sorted by topic, which take the space a second time. The agent asks once whether it may delete the originals after copying. With "yes, delete the originals" those it took for the project go for good, once an identical copy is filed; without that word they stay. Folders that others use or that belong to Zotero, Citavi or EndNote are never touched. PDFs you put into the project's `inbox` folder leave it once they are filed.

**Confidential files:** what the agent reads goes to Anthropic, file names included, and it looks up the titles of papers in public catalogues. Say beforehand what must not go there, or keep it in a folder you do not name.

**Two free additions** make the tool find more, for all your projects. You need neither to start; the agent offers them when a project needs one.

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Deeper search | "Set up OpenAlex" | With a free key (a personal access code) each search phrase reads 200 hits, without it 100. Recommended before a wide search. |
| Missing PDFs | "Set up Zotero" | A program that looks for them by itself ([below](#pdfs-that-are-not-free)). Recommended when many are missing. |
| An explanation first | "Explain" | Then you choose. |
| Guidance | "Step by step" | One step per message (recommended), or all steps at once. |

## Settings of a project

Before it begins, the agent says what you will get, what you can choose and what uses your plan most. Say "settings" to see all settings with their choices.

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Title and language | "Call it <title>, in English" | English or German; recommended: the one you write in, else English. |
| Size, when searching | "A small first look" | Up to about ten papers, without tiers (levels of importance) or sub-topics (recommended to try the tool), or as far as the topic needs (otherwise recommended). |
| Search or not | "Only order my papers" | Only order (recommended for finished work; your papers are still looked up in the catalogues, for their data and free PDFs) or search further (recommended for a running topic). |
| Who sorts | "You sort, I change later" | The agent proposes and you confirm (recommended for your main project), or it decides (recommended for further ones). |
| Reading in full | "Only the core papers" | All (recommended), only the core papers (recommended for large collections you only order and for a small Claude plan), none, or two or three first, so that you see what it uses. Others are sorted by their abstract. |
| Missing PDFs | "Don't chase them" | As set up for your workspace, the folder you start in (default), or no further fetching. |
| Outputs | "Graph and workbook only" | Knowledge graph (interactive web page), workbook (Excel file), deck (slides): any of them, or none when you only have a list checked. All three are recommended when you will present, otherwise the first two. A `.bib` and a check report always come with them. |
| Detail slides (one paper per slide) | "For every first-tier paper" | The agent chooses (recommended: mainly papers your work builds on or is measured against); every first-tier paper; your list; none. |
| Look | "Light slides" | Dark (default) or light, separately for graph and slides. |

| You want to answer by | Say for example | What happens |
| --- | --- | --- |
| Taking the proposals | "All as recommended" | Work starts. |
| One choice for all projects | "The same for all" | You choose each setting once. |
| Exceptions | "Project 2 in German, rest as recommended" | What you don't name stays as recommended. |
| Deciding everything | "Step by step" | One question per setting. |

After one confirmation the agent works on its own and comes back only with a sorting you want to confirm, a stop you asked for and, before the first slides, the question whether you want diagrams of the connections. Ten papers take roughly a quarter to half an hour, a hundred several hours. Look in now and then: a permission request stops the work until you answer.

## Finding literature

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Keyword search | "Search for <direction>" | Several phrasings, ranked and judged by abstract. |
| Follow citations | "Follow the core papers' references" | What they cite and who cites them. |
| Search wider | "Read more hits" | Up to 1,000 per phrase, and more papers to follow citations from. |
| Set what belongs | "Only field studies after 2018" | Your inclusion rules. |
| Find gaps | "Where is the map thin?" | Topics and questions with little literature. |
| Search the web | "Find papers with public code" | Works the catalogue misses, free versions, code, weights (a trained model's files). |
| Datasets and software | "List the benchmarks too" | On the map, linked to papers. |
| Someone's publications | "List the work of <name>" | A person's or institute's list. |
| One paper | "Add <DOI, arXiv number or title>" | A DOI is a paper's permanent identifier; arXiv a free preprint server. |
| Remove or restore | "Leave out <paper>" | It leaves all outputs, its PDF the shared folder; both can come back. |

A preprint (not yet peer-reviewed) and its published version count as one paper.

## PDFs that are not free

The tool downloads every openly available PDF, and the agent looks for other free versions. A paper still without one is sorted by its abstract. For the rest:

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Zotero searches by itself (recommended) | "Set up Zotero" | Once: program and account, a private group only you see, a key, sync settings, a small add-on. It searches while open, best in your university network; what it finds goes into your project folder. Your own library stays closed to the tool and is not uploaded for it. |
| A stricter key | "Only that one group" | The key opens no other group. |
| Zotero with a list | "Give me a list for Zotero" | No key: import the list, click "Find Full Text", export with files into the project's `inbox` folder. |
| By hand (recommended for a handful, a first try, or papers that need a login in the browser) | "Which PDFs are missing?" | A page of links that opens five at once and marks the free works; for the others you sign in through your institution. Save one at a time. |
| Leave them out | "Don't chase what isn't free" | They stay on the map without checked quotes (exception below). |
| Hand over PDFs | "Import my inbox" | Any file names, in `inbox` or in the chat. |
| Save from the browser | "Can I save with one click?" | Zotero's browser button saves into the project's collection. |
| Search again | "I'm on the university network now" | Zotero retries the failed ones. |
| Priorities | "Which missing papers matter?" | Zotero tags them "worth getting", with tier and citation count in your project. |
| Fetch early | "I'll get them by hand now" | Instead of at the very end. |
| Keep collecting in Zotero | "Take over what I added" | Works with a collection in a group. |

At the end, a paper nobody can read in full online leaves the outputs unless it matters much, for example one you asked for. It stays listed as missing and returns with its PDF. You can object.

## Reading and checking

The code checks that each quote stands word for word in the PDF, not that the statement follows from it. Unconfirmed statements are marked "unverified", those without a quote "missing".

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Read more | "Read <paper> in full" | Statements with quotes. |
| A stronger reader | "Read the core papers with Opus" | Sonnet reads by default. In a test (December 2026) Opus was slightly more complete, at nearly twice the cost. |
| A second reading | "Read it again for <aspect>" | Additions only. |
| Other points per paper | "Also note the hardware" | Result and limit (default); also use, setup, hardware, release, role, takeaway, use in your slides. |
| A wider check | "Check the core papers" | A sample is always checked first. Then the most important papers, step by step; each step costs somewhat more than reading them did. Recommended after two or more errors. |
| Check yourself | "Show the spot check" | Ten random statements with quote and page. |
| Correct | "This author name is wrong" | Statements, names or sorting are fixed. |
| A scanned PDF | "Recover its text" | Text recognition, so quotes can be checked. |

## Ordering the literature

The agent proposes a frame from titles and abstracts. You can rename, add, split, merge or remove entries at any time.

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Guiding questions | "Add a question about cost" | The questions your map answers. |
| Tiers | "Core, important, background" | Levels by role in your project, each core or not; or none. |
| Topics | "Split this topic" | Topics and sub-topics, which also sort the PDF folders; a paper can name several. |
| Building blocks | "No blocks here" | Reusable parts of methods, grouped under questions; optional. |
| Methods | "Merge these two" | A short list, grouped into families. |
| Own filters | "Filter by sensor" | Keyword lists as filter menus; you can also name areas and keywords. |
| Rating tables | "Rate every paper's inputs" | Your criteria, marks, meanings and colours; "–" not applicable, "?" unclear. Several tables possible. |
| Labels on implementations | "Tag how mature each is" | An extra workbook column; an implementation is how one paper realises a block. |
| Relations | "What builds on this?" | Citations are found automatically; "extends", "uses", "compares with" are judged, with a quote. |
| Short answers | "Answer the questions" | Per question and project, with supporting papers. |
| Architecture view | "Show my system" | An extra tab for a system you build, stage by stage, as in the [demo](https://rinovative.github.io/literature-evidence-map/demo/diffusion.html); only on request. |
| Short names | "Call it <model name>" | A term and what the work is: the authors' own abbreviation and its words ("FNO · Fourier Neural Operator"), else its one method and a short form of the title ("FEM · Crack growth in welded joints"), else the kind of paper ("Comparison · NeRF and photogrammetry on a church portal"); never translated, unless you wish another name. Used on map and slides; the full title stays. |

## The knowledge graph

One file that opens offline in a browser. German projects show German labels; menus appear only when they have content.

| You want | In the page | What you get or can choose |
| --- | --- | --- |
| Find | Search box | Questions, blocks, papers, resources. |
| Details | Click an item or line | Statements, quotes, pages, neighbours, PDF. Escape closes. |
| Overview | Select nothing | Below the map: "In short"; "Guiding questions, methods and blocks", which unfolds from a question to its papers; "Most used works", where each paper unfolds to the ones that build on, compare with or cite it, with their quotes. |
| Views | "Topic clusters" (start), "Radial hierarchy", "Architecture" | Different layouts. |
| One question | Question chooser | Lights up the papers that answer it; a click on a method group or a block does the same for its papers. |
| One topic | Topic strip; click a name | Isolate it, or highlight all its papers. |
| Filter | "Methods", "Availability", "Keywords", own menus | Availability: public code, weights, no PDF. "one suffices" or "all required" (rating menus start with all); "Reset". |
| Hide types | Legend | Click; Shift-click shows only one; "All", "None". |
| Colours | "Year" or "Tier" | Year by default; the agent can change the start. |
| Core papers at a glance | "Tier ring" in the legend | A coloured ring around the papers of the core tiers; on at the start. |
| Important papers | Look at the size | The more papers build on, compare with or cite a paper, the larger it is drawn. |
| Line strength | Ask the agent | Weight per kind of link. |
| Check status | Legend | All, verified, unverified, missing. |
| Surroundings | "Neighbours only", "Compact" | Choose the number of steps. |
| Move | Drag, Ctrl + wheel, + and − | Fit, full screen, overview map, "Whole network". |
| Light or dark | Button at the top | Remembered. |
| Return to an item | Bookmark it while selected | The address points to it. |
| Help | "Using the network" | Controls and symbols. |
| Architecture tab | Stage chooser, "Adjust blocks" | Stages, optional parts, and what each block takes from which paper. |

## The workbook

| You want | Where or say | What you get or can choose |
| --- | --- | --- |
| Compare | Sheet "Works" | A row per paper with result, limit and links; filterable. |
| Other first columns | "Method and year first" | Citation, year, tier, topic, method, area, contribution type, mechanism (the description's first sentence; off by default). |
| Ratings | One sheet per table | Coloured marks. |
| Methods | "By method" | Families, methods, papers. |
| Foundations | "Builds on" | Which papers build on or use which. |
| Implementations | "Implementations" | By question and building block. |
| Marks | "Legend" | Grey italics: not confirmed. |

Grouped rows open with the plus at the margin. The citation opens the PDF, the key in the last column the web page. For a dark view use Excel's own setting.

## The deck

Short answers, paper counts, then an overview table per tier with its detail slides, and at the end, if you want them, diagrams of how the papers build on each other and compare.

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Table columns | "Add year to the overview" | Same choices as the workbook; default citation, method, mechanism. |
| Diagrams | "Draw how the papers connect" | Boxes and arrows with what each paper extends, takes over or compares, with its page; also what a paper builds on itself, its code and its data. The agent asks first; the few words per arrow cost very little. |
| Figures | "Use Figure 4" | Figures from the PDF, up to three slides per paper, one or two each. |
| A badly cut figure | "Labels are cut off" | The area is marked by hand. |
| Detail slides | "Drop this paper's slide" | Add or remove; each covers problem, core idea, results, scope. |
| Own design | "Use my template" | 16:9 PowerPoint (33.87 × 19.05 cm) with a layout holding only date, footer and slide number; one for light, one for dark. |
| Date | "Date it 15 March" | Default: today. |

PDF links work only while the deck stays in `outputs`, in PowerPoint only from the saved file.

## The bib file and your paper

Every build writes a .bib file, a reference list for biber, BibTeX, Citavi and Zotero. Its data come from public databases, unchecked against the PDFs.

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Current data | "Refresh the publication data" | For example after a preprint is published. |
| Only cited entries | "Cut the .bib to my paper" | From your LaTeX .aux (preferred) or .tex file, or a list of keys. |

A list you brought keeps its own citation keys, which can differ from these.

## A second language

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| English and German side by side | "Also build it in English" | Graph, workbook and deck in both; the project stays in one language. Its texts are translated once, with a table of terms so names stay the same. |
| Another wording | "Call it <word> in English" | Changed and rebuilt. |
| Later updates | "Build again" | Only new and changed texts are translated. |

Quotes, titles and the papers' short names stay as printed. The second files end in `_en` or `_de`; the .bib exists once.

## Keeping a project up to date

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| The state | "What is still open?" | Filled, missing, hints. |
| New literature | "Search for newer work", "Add this folder" | Found, fetched and read as set. |
| Fresh outputs | "Build the outputs" | Replaces the old ones; a file you edited is kept under another name. |
| Drop an output | "No more slides" | The old file is deleted only with your consent. |
| Resume | "Continue" | Goes on where it stood, also after a usage limit. |
| Folders | "Where is what?" | What to open, where the PDFs lie, where yours go in, and what the agent keeps. |
| Rename | "Rename the project" | Title, or folder and file names. |

## Several projects

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Many at once | "A project for each of these folders" | First a numbered list; one source is one project unless you say otherwise. Each needs its own title. |
| No interruptions | "Don't ask until all are done" | One project after another, a short report each; missing PDFs once at the end. |

## Sharing

The inner folder, named like the project, holds `outputs` and `pdfs`.

| You want | What to pass on |
| --- | --- |
| To yourself or a group allowed to have the papers | The whole inner folder; PDF links work. |
| To others | Only `outputs`, since many licences forbid passing PDFs on. Quotes and publisher links remain; PDF links lead nowhere. |
| To somebody who goes on working on it | The whole project folder, with the agent's records and so your conversations; they set the tool up on their computer. To look at the outputs nobody needs the tool. |

Keep the agent's records to yourself: they hold your conversations. From a remote computer, copy the folder to yours; on Windows use a short path.

## Keys, updates, removal and your Claude plan

| You want | Say for example | What you get or can choose |
| --- | --- | --- |
| Add or replace a key | "New Zotero key" | Never via the chat: paste it into a terminal or a file the agent opens for you. |
| Another model for a step | "Use Haiku for reading" | The agent follows a [recommendation](SKILL.md#models-for-agents) for each step; what you name goes first. |
| Codex for reading | "Let Codex read the papers" | With the Codex command line and a ChatGPT plan: in a test on one project it read as well as Sonnet for about a third of the price, and it spares your Claude plan. It can also check and translate. Tried on Linux only. The texts go to OpenAI. |
| Update | "Update the literature tool" | Takes effect in a new session. |
| Remove | "Remove the tool with everything installed for it" | Says what goes and asks once: plugin and program, and uv with its download cache and Python when they came with the tool and nothing else needs them. Deleting your projects too needs a second yes. |

Reading in full is what uses your plan most. How many papers fit depends on the plan, the model and the length of the papers. A plan has a limit for five hours and one for the week, and both hold for your other chats with Claude too. At a limit the work stops; later "continue" goes on where it stood.

## Limits

- Windows, macOS or Linux. Tested with Claude Code.
- The folder lies on a disk of your computer, also where OneDrive or iCloud syncs it, or on Windows on a network drive, also one without a drive letter (`\\server\share`). Not on a network drive on macOS or Linux, nor on a USB stick.
- In a synced folder work on a project from one computer at a time, and let the sync finish before you go on at another; otherwise it can keep two versions of a file. It copies your keys in `.secrets/` too. Tried with OneDrive on one Windows computer; iCloud is untested.
- On Windows keep project names short and the folder's path to about 60 characters, such as `C:\Users\kim\OneDrive - Company\literature`: Windows opens no path beyond 259, and projects and PDFs need the rest.
- On Windows close a workbook or deck some seconds before you build it again: Windows does not let an open file be replaced.
- Projects and outputs in English or German only.
- No logins or interface keys at publishers.
- A search can miss work. OpenAlex sees the search phrases and looked-up titles.
- A paper found by the agent enters only if a public catalogue (OpenAlex or Crossref) knows it or its PDF is there; your own papers are filed without that when title, authors and year are known.
- A filed PDF is not replaced.
- A verified quote does not prove the statement. Outputs are a first overview, not a basis for citing: read the source.
