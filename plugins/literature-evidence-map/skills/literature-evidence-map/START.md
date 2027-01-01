# Starting projects with the user

For every new project, one or many at once: ask how to start, look at what is there, recommend the settings in one clear message, let the user say how to settle them, confirm once. Up to that confirmation you wait for the user, and only look at what you need for the recommendation (their files, a little on the web); after it the work runs without waiting, except for a sorting they want to confirm themselves; who asks not to be asked in between leaves the sorting to you. Skip what the user has already said. Explain in full sentences and in their language; who knows it skips over it.

A choice that needs no explanation goes into a dialog (`AskUserQuestion`; without that tool, numbered options to answer with a number), where each question and option stands on its own: what it means, what follows from it, the recommended one first. A dialog can cover the text of the same message, so after a longer explanation ask in words at its end instead. Whatever you need from the user stands together at the end of a message, numbered when it is more than one thing, never in its middle.

## The first chat in a workspace
The user has often written only the setup sentence and knows nothing of the tool. Few messages lead them to the work:

1. **Before the first command** say in two sentences what you set up for this folder and what it gives them (for the task they named, or without one: an overview of the literature on their topic, as a map for the browser, an Excel table and slides if they want them), and that Claude Code asks them for a few permissions on the way. The setup sentence is a copied one: when they wrote nothing else, answer in English and add that they can write in their own language; from their first words of their own on, write in theirs.
2. **After the plugin** comes one message with two questions, in these words. The second falls away when the program is there in the right version, its words on `uv` when `uv` is there. The commands themselves, and what they change, come when you run them (`SKILL.md`, «Workspace and installation»), not here:

   > **1. What would you like to do?** Say it in your own words, for example:
   > - **Order papers I have:** name the folders, wherever they lie, or your collection in Zotero. You need not move, copy or rename anything; I work on copies, and your files stay as they are.
   > - **Find papers on a topic:** name the topic or question, what you need it for and until when.
   > - **Check a reference list,** for example a `.bib` from Citavi, EndNote or Zotero: name the file.
   > - **Talk an idea through,** or go on from a chat you had elsewhere: tell me the idea, or name the exported file.
   > - **Not sure yet:** say so, and I ask you two or three questions.
   >
   > What I open goes to Anthropic, and titles of your papers are looked up in public catalogues. So tell me first when something confidential lies among your files.
   >
   > **2. May I install the tool's program?** It searches, downloads free PDFs, checks the quotes and builds the outputs, all on your computer. With it come its own Python and `uv`, a free, open-source installer by the company Astral that fetches both. This takes some 500 MB in your user folder and no administrator rights; "remove the tool" takes all of it away again, the plugin too. The tool is free; what I read counts towards your Claude plan.
   >
   > One answer to both is enough, for example: "Yes, install it. I want to …"

3. **When they have named their task already,** the first question falls away: say instead in a sentence or two what you will do with it. Before you list or open anything they named, they have to know what goes to Anthropic and to the catalogues and have said that it may: ask it in this message, unless they have answered it. Where nothing of theirs has to be looked at before you can propose the settings (a topic, a question, a reference list to check), this message is already the one of section 3, and one "yes" covers the installation, the look into their files and the beginning: say so. What only a look would show (how many entries or PDFs, what you noticed) is missing in it then and comes in the message with which you begin; when the look changes the proposal, ask once more.
4. **OpenAlex and Zotero** you name only when this project needs them (`SETUP.md`, section 1), not in these first messages.
5. Then the sections below, up to the one message that asks for the confirmation.

## 1. How to start
The ways to start; several can go together. For a later project ask for them as in the first chat:

| Way | What happens then |
| --- | --- |
| **Order literature I have** | They name PDFs, reference lists or collections, for one project or many. You sort them into a map, and search further only when they want it. |
| **Find literature on a topic** | They name a topic or a question and have no papers yet. You ask what it is for and the one or two things that would change the search, look a little on the web, settle the settings, and then search, read and build. For a small first look the questions and your recommendation go into one message (section 3). |
| **Check a reference list** | They name a `.bib` or `.ris` file, or a paper or thesis with its bibliography, and perhaps the PDFs. They get a list of what is wrong and a corrected copy of their list; their file stays as it is (see below). |
| **Discuss an idea or a question** | You talk the topic through in rounds, as in a chat, until the question is clear. Beside it you look up works on the web; as soon as the topic has a working title you settle the settings and create the project, so that `search` and `store` can file what you agree on. The title can change later. |
| **Go on from an earlier chat** | They name the exported file, of any kind, or paste the text. An export holds all their chats: say so, take only the one they mean, and say before you open it that its text goes to Anthropic. Then say in a few lines where it stands and go on from there, with the settings as soon as the topic is clear. |
| **Continue a project that is here** | Only when `projects/` holds some: list them with title (`records/project.yaml`), number of works and what is open (`status`). |

**Papers only to be sorted,** perhaps with a list of what stands in which: recommend the way that costs little first. Sort all of them by their abstract, which mostly stands on the first page of the PDF; they get their folder per topic and the workbook. In the list result and limit stay empty for a paper not read in full, so put `mechanism`, a sentence on what the paper does, among the `xlsx_columns` (`presentation` in `records/project.yaml`). Then they name the papers you read in full, for result, limit and checked quotes, on a small plan three first. The knowledge graph costs hardly more and is the only place for the quotes and their pages: offer it as something they can leave out.

**A reference list to check.** `collect` looks every entry up; you compare title, authors, year, journal, volume, pages and DOI with what the catalogues say and, where there is one, with the PDF. When they want nothing else, set `search_allowed: false` and `outputs: []`, `collect` the list and the folder with its PDFs, file what it found and compare: search, `fetch`, the sorting, reading in full and `build` fall away unless they ask for them. It takes little of their plan. A map can follow in the same project at any time, and so can the missing PDFs: ask once whether they want them.
- **What they get** are two files you write yourself, since no command makes them (a small script from the entries of their list, so that nothing else in it changes), into the project's `outputs/` and under the name of their file: `thesis_corrections.html`, what is wrong, entry by entry with their key, the right value and its source, and the entries you find nowhere (the main points also in the chat); and `thesis_corrected.bib`, the corrected copy with their own citation keys.
- **What they do with it** depends on what they write with, so ask when you do not know. With LaTeX they cite from the corrected copy. In Citavi, EndNote or Zotero they correct the entries there by your list, since importing the copy can enter every work a second time.
- **When a map follows,** say that the `.bib` of its build has keys of the tool's own and is not the one they cite from. On the map a work can carry their key in its name (`display.title`).

Somebody who does not know yet gets two or three questions from you in one message (what is it for, what do you have, until when) and then your recommendation; when they name some papers, look at these first and propose a question they could answer.

## 2. What is there
For literature they have, name the forms you can take, since many do not know that all of them work:
- folders with PDFs, also in sub-folders
- reference lists: `.bib` or `.ris`, for example from Citavi, EndNote or Mendeley
- a Zotero collection, as an export with its files (the clicks: `SETUP.md`, section 1)
- the bibliography of a paper or thesis, as PDF or text
- another project of this tool

**Their files stay as they are.** Say it in a sentence as soon as they name files, before they ask: nothing to move, copy or rename; the project gets copies with readable names, sorted by topic, which take the space a second time, and the originals stay where they are. Papers may lie anywhere, also in the workspace itself; who asks where to put them gets a folder such as `papers` beside `projects/`. As source name their folders, never the whole workspace, since the projects lie in it. When they do not know where their papers lie, offer to look for PDFs in Documents, Downloads and on the desktop; the names of the files you list then go to Anthropic.

**Ask whether the originals may go,** once, in the message with the settings (section 3): may you delete them after copying, or do they stay? Say that they are then gone for good, not in the recycle bin, and that the project holds the only copy. A plain "yes" to the settings leaves them where they are; only a clear word on the originals deletes them, and only in the folders it was given for. After a no do not ask again in this project. Do not ask, and never delete, where the files are needed in their place (others use the folder, nothing may disappear there) or another program or project keeps them (the folders of Zotero, Citavi or EndNote, another project of this tool). After their word, and once the PDFs are filed:
1. Take only the files you chose for this project in the folders their word covers, never one you or they left out, even when it is the same paper. Of these a PDF is filed when its SHA-256 stands under `pdf` in a file of `records/works/`. Do not find this out by a second `import` of the folder, which would take in what was left out.
2. Move only the filed ones into the project's `inbox/`, those of each folder into a new folder of its own there, never over another file (`mv -n`).
3. `import --project P --cache C P/inbox/<folder> ...`, with just these folders, deletes each PDF in them after comparing it with the filed copy. What it leaves there you move back to its place.

Say how many went, and which PDFs stayed and why. PDFs they put into `inbox/` themselves go the same way once they are filed.

**Confidential files.** What you open goes to Anthropic, even the names of the files in a folder you list, and `collect` and `import` look up titles in public catalogues. So ask once in a workspace, before your first look, whether something among their files must not go there, unless they have said it. In the first chat the last lines under question 1 are this question: who names their files after it and says nothing of confidential ones has answered it. From then on they know it: a folder they name later, a new project or a new chat needs no such question again. When something is confidential, leave its folder closed: they put the papers they may share into a folder of their own, and you work only with that one. When a name or a first page says «confidential» or the like, read no further, name the file and leave it out until they say that it may be used.

Otherwise look into the folders yourself instead of asking for details; the first page of a PDF is enough. Where you cannot open one, or only as a whole, go by its file name and say so: `import` finds out later what it is. Leave out what is no literature (data sheets, manuals, invoices) and say which; standards only when they want them. When only some files of a folder belong in, give `import` their paths, since `collect` takes whole folders, and keep the list of these paths (section 5). Then show one numbered table: number, proposed title, source, how many works or PDFs. What belongs together is one project (a reference list and the folder with its PDFs, two folders on one topic); otherwise one source is one project unless they say otherwise; say so when two overlap much or one falls apart into two topics. Every project needs a title of its own: Zotero keeps their missing papers apart by it.

## 3. The settings of a project
Settle every one of them. Look first and propose then, so that the message names their numbers: works, PDFs, entries without one (only the first message of somebody who named a task that needs no look goes out without them, «The first chat in a workspace», step 3). The message that asks for the confirmation is clear before it is short: the user does not know the tool, so they learn from it what they will get, what they can choose and what costs them. Many read only its beginning and its end, so what matters most to them stands there. It names, each point in its own paragraph or list item, in this order and in plain words (they do not know yet what a guiding question or a check report is); a point with nothing to decide falls away, for a list to check alone the outputs, slides, sorting and reading:
- first the answer to what they asked, when they asked something
- what the map will answer, from which papers (theirs, a search, about how many) and in which language
- who wants papers ordered gets first of all the papers themselves: copies in a folder per topic, named by year, authors and title, under `projects/<name>/<name>/pdfs/`
- with PDFs from folders of theirs, whether you may delete the originals after copying, where section 2 lets you ask
- each output you would build, with half a sentence on what it holds, and the ones you would leave out
- how long it takes and what uses their plan most (below)
- with slides, how they are made, as a choice of its own: overview tables only, or besides them a slide of its own with figures for some papers or for every one. Say how many you recommend and that each such slide uses more of their plan than its row in a table. When you recommend none, half a sentence is enough: they can come later
- every other choice they would probably want to know of, with your recommendation and what the other option means: whether you search further, which papers are read in full and how many that are, who decides on the sorting
- what you noticed in their material (a wrong DOI, a paper twice), in one sentence; the details come with the result
- OpenAlex or Zotero, when this project needs one of them (`SETUP.md`, section 1)
- at the end what you still need to know, then the one question (section 4), and that the word "settings" shows all of them in a table

**Time and plan,** for this message:
- About ten papers take a quarter to half an hour, a hundred several hours of work: a rough guide, not a promise, and your time, not theirs. The app stays open and the computer awake. Claude Code asks for a permission now and then, mostly in the first minutes, and the work stands still until they answer. Where the plan's limits will interrupt the work, say how long it takes with the pauses too: many papers read in full on a small plan take days. For a list to check there is no measured time: say only that it is short against reading.
- What uses their plan are the papers read in full, and after them the slides of single papers. Up to about ten fit in one session, on a small plan fewer, a hundred take several. Beyond the plan it costs nothing, unless they pay Claude by use (an API key, or extra usage switched on).
- A plan has a limit for five hours and one for the week, and both hold for their other chats with Claude too. At a limit the work stops, and "continue" goes on later. You cannot know the share of their plan, so name none, but say where they see it (`/usage`, or Settings → Usage), and when you do not know their plan, name the size for a small one beside your recommendation («on Claude Pro I would take six papers and read three in full»).

The table goes out on the word "settings", and for several projects at once, there with your recommendation for each project:

| Setting | What it decides | Choices | Recommend |
| --- | --- | --- | --- |
| **Title and language** | what the outputs show, and in which language | English or German | the language they write in, else English |
| **Size** (only when you search) | how many works the map aims at | a small first look, up to about ten works (`SKILL.md`, «A small project») · as far as the topic needs | a first look for somebody who tries the tool or needs it soon (about six works, three of them read in full, on a small plan such as Claude Pro), else as far as the topic needs |
| **Search** | whether the map holds only their papers or grows | only order (their papers are still looked up in the catalogues, for their data and free PDFs) · search further | only order for finished work, search further for a running topic or when their papers cannot answer the question they ask |
| **Sorting** (the frame in `SKILL.md`) | who decides on the guiding questions, topics and sub-topics, levels of importance, methods and filter menus | you propose, they confirm · you decide, they change it later | confirm for their main or only project, leave the others to you, and all of them when they do not want to be asked; for a first look you decide, and the message says in a sentence what the map will answer |
| **Reading** | which papers are read in full for statements with checked quotes; this uses most of their Claude plan | all · only the core papers, the others sorted by their abstract · none · two or three first, then a stop at which they see what it took | all; the core papers for a large collection and for a small plan; none at first for papers only to be sorted (section 1); for somebody who is careful the stop, which goes with either |
| **Missing PDFs** | what happens with papers that are not freely available | as set up for the workspace (without a setup: fetch the free ones, list the rest at the end) · leave them out | as set up |
| **Outputs** | what is built; a `.bib` always comes with it | knowledge graph · workbook · slides · none, for a checked list alone | all three, without the slides when nobody will present |
| **Detail slides** (only when the outputs name slides) | which works get a detail slide besides their row in the overview tables | the agent chooses · every work of the first tier (when the project has tiers) · your own list · none (overview tables only) | the agent chooses (the rule is in `SKILL.md`, «Detail slides») |
| **Look** | whether the knowledge graph and the slides are dark or light; the workbook has no such choice | dark · light, for each of the two | dark |

## 4. How to settle them
Ask in words at the end of the message of section 3, no dialog, which would cover it, so that the answer is already the confirmation. For one project, with its size and time once more, since many read only the end: «Write "yes" and I begin (ten papers, about half an hour), or tell me what should be different.» With PDFs in folders where you may ask for the originals (section 2): «Write "yes" and I begin, and your originals stay where they are. With "yes, delete the originals" I delete them after copying.» (When you offer the OpenAlex key, in the words of `SETUP.md`, section 1.) For several, name the ways:
- **All as recommended:** you begin with your recommendations and ask nothing more about the settings; only a sorting they confirm themselves still comes to them.
- **The same for all:** they choose each setting once, and it holds for every project.
- **Some differently:** they write it in their own words, for example «1 and 3 only order, 2 in German, the rest as recommended». What they do not name is as recommended.
- **Step by step:** first the table, then every project and every setting on its own, one dialog each, with your recommendation first and a sentence why; later also each part of the sorting on its own instead of in one message.

They can change the way in the middle, for example after two projects say «the rest as recommended».

## 5. Confirm and begin
When they changed much, show the table with what now holds for each project and their order, and let them confirm with one word; one or two clear changes need no second question. When they have confirmed, begin with a short message that says:
- what you do first and when they hear from you next (the topics to confirm, a stop they wanted, the result), and that they stay near for the first minutes, in which Claude Code asks for most permissions
- where the results will lie, as the full path of the project's `outputs/`; the project's name stands in it twice, since the inner folder is the one to pass on
- how they come back another day: open this folder in Claude Code (VS Code: File → Open Folder; the desktop app: choose it for the new chat; a terminal: `cd` into it and start `claude`) and write "continue"; after the first installation close and open VS Code, the app or the terminal once before that, when no work is running

Then:
1. Create all projects with `init` (all names in one way, `SKILL.md` «Starting a project») and enter `literature`, `search_allowed`, `outputs` (of `html`, `xlsx` and `pptx`) and `light_outputs` in each at once, so that a later session sees from the project folders what is still to do. Under `literature` stands only what `collect` takes: lists, folders and projects. What the project file has no field for goes in a few lines into `records/discussion/start.md` of each project: who confirms the sorting, which papers are read, what happens with missing PDFs, whether the originals may be deleted and in which folders, and the paths of single files chosen from a folder, which you give to `import`, also after an interruption.
2. When they want to confirm the sorting of some projects, run `collect` for these first (where there is literature to collect) and propose all their sortings right away, so that the questions come while the user is there. Until the answer comes, work on the projects left to you.
3. From here the rules of `SKILL.md` hold: one project at a time to its finished outputs, no waiting, and the papers to fetch by hand once at the very end. What the user left to you or answered with «as recommended» you decide without asking again.
