# Starting projects with the user

For every new project, one or many at once: ask how to start, look at what is there, recommend the settings in one clear message, let the user say how to settle them, confirm once. Up to that confirmation you wait for the user; after it the work runs without waiting, except for a sorting they want to confirm themselves; who asks not to be asked in between leaves the sorting to you. Skip what the user has already said. Explain in full sentences and in their language; who knows it skips over it.

Choices go into a dialog (`AskUserQuestion`; without that tool, numbered options to answer with a number). A dialog can cover the text of the same message, so send a longer explanation as a message of its own first, and let each question and option stand on its own: what it means, what follows from it, the recommended one first.

## 1. How to start
Ask how they want to start; several ways can go together:

| Way | What happens then |
| --- | --- |
| **Order literature I have** | They name PDFs, reference lists or collections, for one project or many. You sort them into a map, and search further only when they want it. |
| **Find literature on a topic** | They name a topic or a question and have no papers yet. You ask what it is for and the one or two things that would change the search, look a little on the web, settle the settings, and then search, read and build. For a small first look the questions and your recommendation go into one message (section 3). |
| **Discuss an idea or a question** | You talk the topic through in rounds, as in a chat, until the question is clear. Beside it you look up works on the web; as soon as the topic has a working title you settle the settings and create the project, so that `search` and `store` can file what you agree on. The title can change later. |
| **Go on from an earlier chat** | They give you the export or the log. You read it, say in a few lines where it stands, and go on from there. |
| **Continue a project that is here** | Only when `projects/` holds some: list them with title (`records/project.yaml`), number of works and what is open (`status`). |

Somebody who does not know yet gets two or three questions from you (what is it for, what do you have, until when) and then your recommendation.

## 2. What is there
For literature they have, name the forms you can take, since many do not know that all of them work:
- folders with PDFs, also in sub-folders
- reference lists: `.bib` or `.ris`, for example from Citavi, EndNote or Mendeley
- a Zotero collection, best as an export with its files
- the bibliography of a paper or thesis, as PDF or text
- another project of this tool

Look into the folders yourself instead of asking for details; the first page of a PDF is enough. Where you cannot open one, or only as a whole, go by its file name and say so: `import` finds out later what it is. Then show one numbered table: number, proposed title, source, how many works or PDFs. One source is one project unless they say otherwise; say so when two overlap much or one falls apart into two topics. Every project needs a title of its own: Zotero keeps their missing papers apart by it.

## 3. The settings of a project
Settle every one of them. The message that asks for the confirmation is clear before it is short: the user does not know the tool, so they learn from it what they will get, what they can choose and what costs them. It names, each point in its own paragraph or list item and in plain words:
- what the map will answer, from which papers (theirs, a search, about how many) and in which language
- each output you would build, with half a sentence on what it holds, and the ones you would leave out
- with slides, how they are made, as a choice of its own: overview tables only, or besides them a slide of its own with figures for some papers or for every one. Say how many you recommend and that each such slide uses more of their plan than its row in a table
- every other choice they would probably want to know of, with your recommendation and what the other option means: whether you search further, which papers are read in full, who decides on the sorting
- what you noticed in their material (a wrong DOI, a paper twice), in one sentence; the details come with the result
- how long it takes and what uses their plan most (section 5)
- one question at the end, and that the word "settings" shows all of them in a table

The table goes out on that word, and for several projects at once, there with your recommendation for each project:

| Setting | What it decides | Choices | Recommend |
| --- | --- | --- | --- |
| **Title and language** | what the outputs show, and in which language | English or German | the language they write in, else English |
| **Size** (only when you search) | how many works the map aims at | a small first look, up to about ten works (`SKILL.md`, «A small project») · as far as the topic needs | a first look for somebody who tries the tool, else as far as the topic needs |
| **Search** | whether the map holds only their papers or grows | only order · search further | only order for finished work, search further for a running topic or when their papers cannot answer the question they ask |
| **Sorting** (the frame in `SKILL.md`) | who decides on the guiding questions, topics and sub-topics, levels of importance, methods and filter menus | you propose, they confirm · you decide, they change it later | confirm for their main or only project, leave the others to you, and all of them when they do not want to be asked; for a first look you decide, and the message says in a sentence what the map will answer |
| **Reading** | which papers are read in full for statements with checked quotes; this uses most of their Claude plan | all · only the core papers, the others sorted by their abstract · none | all; the core papers for large collections they only want to order |
| **Missing PDFs** | what happens with papers that are not freely available | as set up for the workspace (without a setup: fetch the free ones, list the rest at the end) · leave them out | as set up |
| **Outputs** | what is built; a `.bib` always comes with it | knowledge graph · workbook · slides | all three, without the slides when nobody will present |
| **Detail slides** (only when the outputs name slides) | which works get a detail slide besides their row in the overview tables | the agent chooses · every work of the first tier (when the project has tiers) · your own list · none (overview tables only) | the agent chooses (the rule is in `SKILL.md`, «Detail slides») |
| **Look** | whether the knowledge graph and the slides are dark or light; the workbook has no such choice | dark · light, for each of the two | dark |

## 4. How to settle them
Ask in a dialog, for one project with the first and the third option only, since the word "settings" leads to the rest. The message of section 3 comes before it, so that this answer is already the confirmation:
- **All as recommended:** you begin with your recommendations and ask nothing more about the settings; only a sorting they confirm themselves still comes to them.
- **The same for all:** they choose each setting once, and it holds for every project.
- **Some differently:** they write it in their own words, for example «1 and 3 only order, 2 in German, the rest as recommended». What they do not name is as recommended.
- **Step by step:** first the table, then every project and every setting on its own, one dialog each, with your recommendation first and a sentence why; later also each part of the sorting on its own instead of in one message.

They can change the way in the middle, for example after two projects say «the rest as recommended».

## 5. Confirm and begin
When they changed much, show the table with what now holds for each project and their order, and let them confirm with one word; one or two clear changes need no second question. Say once what uses their plan: the papers read in full, and after them the slides of single papers. Beyond the plan it costs nothing, unless they pay Claude by use (an API key, or extra usage switched on). Up to about ten fit in one session, a hundred take several, and after a usage limit they write "continue"; you cannot know the share of their plan, so name none. Say also how long it takes, as a rough guide and not as a promise (about ten papers: a quarter to half an hour after their confirmation; a hundred: several hours of work). When they have confirmed, begin with one sentence: Claude Code may ask them for permission in between, for example to run a command or to open a web page, and until they answer the work stands still, so they look in from time to time, above all in the first minutes. Then:
1. Create all projects with `init` (all names in one way, `SKILL.md` «Starting a project») and enter `literature`, `search_allowed`, `outputs` and `light_outputs` in each at once, so that a later session sees from the project folders what is still to do. What the project file has no field for (who confirms the sorting, which papers are read, what happens with missing PDFs) goes in a few lines into `records/discussion/start.md` of each project.
2. When they want to confirm the sorting of some projects, run `collect` for these first (where there is literature to collect) and propose all their sortings right away, so that the questions come while the user is there. Until the answer comes, work on the projects left to you.
3. From here the rules of `SKILL.md` hold: one project at a time to its finished outputs, no waiting, and the papers to fetch by hand once at the very end. What the user left to you or answered with «as recommended» you decide without asking again.
