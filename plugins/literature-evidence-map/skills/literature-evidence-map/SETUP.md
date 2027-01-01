# Setting up the workspace with the user

Two free additions, OpenAlex and Zotero, set up once per workspace: when a project needs one of them (section 1), and whenever the user asks. (A key a service refuses while you work on a project is no reason to stop: name it once, go on with what does not need it, and renew it by step 3 when the user is there.) Everything here is optional and free, and serves all projects.

**Once they want something set up, you wait.** Explain, let the user choose, then set up one step after the other. Begin no other work beside it until the setup is done or the user puts it off. (An offer they have not answered holds nothing up, and in the work on a project you never wait for a key or a PDF.)

**What was chosen** you keep as a comment line in `<workspace>/.secrets/api.env`, for example `# setup 2026-01-31: OpenAlex key, Zotero by itself`. `grep '^# setup' <file>` shows it without the keys. The commands need the file for `--env-file`, so make it with the first project even when nothing is set up (`# setup 2026-01-31: nothing yet`; `mkdir -p <workspace>/.secrets && chmod 700 <workspace>/.secrets`, the file with mode 600). On Windows these modes change nothing: a folder in the user's own profile, such as `C:\Users\<name>` with its OneDrive, is normally closed to other accounts; on a network share, another drive or in a folder the user shares, others may be able to read the key file, so say that before a key is stored there. What the line says they do not want you offer no more unless they ask; what it says is put off you name once more when it begins to matter. What is set up already is not offered: `grep -c '^OPENALEX_API_KEY=.' <file>` (or `ZOTERO_API_KEY`) prints 1 for a key that is there, never its content.

## 1. When to offer them
The tool works without both. Name an addition only when it helps this project, in one or two sentences with your recommendation:
- **OpenAlex key:** before a search that is to go further than a small first look. It belongs into the message on the settings (`START.md`, section 3), since it has to stand before the search begins. Its question then reads: «Write "yes" and I begin without the key, or "yes, set up OpenAlex" and we do that first; "explain" tells you more.»
- **Zotero:** when more than a handful of PDFs are missing and not free. Mostly that is known only after `fetch`, so offer it then, with the number of missing papers, and go on meanwhile with what needs no PDF; earlier when their list already shows it or they ask.
- **Neither** for papers they bring complete, for a checked list or for a small first look: then it is half a sentence at most.

They answer with a word:
- **"set up":** section 2 when something is still to choose, else section 3.
- **"later":** you go on without it and note it in the comment line (`# setup 2026-01-31: OpenAlex put off`).
- **"explain":** you send the explanation below, or the part of it they asked for, and they choose after it.

**They use Zotero already?** Their collections come as an export, which only reads: right click on the collection → Export Collection, format **BibTeX** with "Export Files", into a folder of its own in the workspace, one per collection; once the projects are built they can delete these folders. That needs neither group nor key, so look into the exports first and propose the settings with their numbers; the addition comes after that, when many PDFs are missing. Before they decide on it, tell them the whole in a few sentences, since they fear for their library:
- The missing papers go into a private group that only they see, in their Zotero a library of its own beside «My Library». Their Zotero looks for the PDFs there while it is open, and the tool takes them from there into the project folder, not into their library.
- Their library is neither changed nor uploaded; the entries of the missing papers and their PDFs do pass through the group on Zotero's servers.
- It takes an account (free, with an e-mail address) and five short steps, once for all projects. One of them is a small plugin in Zotero, another one than the plugin in Claude Code; it is written to look at this group only (its code is public; Zotero itself sets a plugin no bounds).
- Without it they fetch the missing PDFs at the end by hand or with a list, without an account.

**The explanation** goes out only on that word: in their language, complete, not shortened to keywords, without what is set up already. End it with: «Ask me whatever is unclear. Otherwise write what you want to set up, or "later", then we go on without it.» A dialog in the same message could cover the text.

> **What is this about?**
> You need neither of the two. They make the tool find more: **OpenAlex** helps to find papers and pays off before a wide search, **Zotero** helps to get their PDFs and pays off when many are missing. You set each up once, for all your projects, and you can also do it later.
>
> **OpenAlex: finding papers**
> - **What it is:** a free public catalogue of scientific papers with titles, authors, abstracts and who cites whom. The papers themselves are not in it. The tool searches there.
> - **With a free key** the search reads the first 200 hits of every search phrase, or more when you want. **Without it** it reads only the first 100, and papers further down are missed.
> - **Who needs it:** everyone who wants the tool to search. When it only sorts papers you already have, you can do without.
> - **What you do:** create a free account, copy the key, paste it once.
> - **What OpenAlex sees:** the search phrases and the titles the tool looks up.
>
> **Zotero: getting PDFs that are not freely available**
> - **The problem:** to support a statement with a quote, the tool needs the paper's PDF. It tries to download every freely available PDF by itself; some publishers refuse a program even those. Many papers are only at the publisher, behind a subscription, and those it cannot fetch.
> - **What Zotero is:** a free program for your computer that collects papers. It can look for the PDF of a paper by itself, in more places than the tool, and from your computer: inside your university's network or VPN some publishers let it through. It is no way around a subscription, and a login in the browser does not help it: papers that need one you open yourself from a list.
> - **How the two work together:** the tool puts the missing papers into a private group in Zotero. Zotero looks for their PDFs while it is open. The tool takes what was found, files it in your project and clears it out of the group. You do nothing for that.
> - **What is left** you get as one list at the very end and decide whether you want to fetch it.
> - **What stays yours:** the tool works only in this one group; the entries of the missing papers and the PDFs found pass through it on Zotero's servers. Your own Zotero library stays closed to the tool and is not uploaded for it. Zotero's free storage of 300 MB is enough, because the group is emptied again and again.
> - **What you do:** five steps, once: account and program, group, key, sync settings, a small plugin.
>
> **If you do not want that, there are three other ways for these PDFs:**
> - **Zotero with a list:** no account and no key. You open a list from me in Zotero, click «Find Full Text» and give me the export. You do this again for every round.
> - **By hand in the browser:** at the end you get a page with links, log in at the publisher and save each PDF yourself.
> - **Leave them out:** the few that matter much stay in the map, sorted by their abstract and without checked quotes. The others leave it, and each comes back by itself when you get its PDF one day.

## 2. Let them choose
When something is still open after their word, open a dialog (`AskUserQuestion`; without that tool, numbered options to answer with a number). Each question says in one sentence what it decides, each option what it brings and what they have to do, the recommended one first:
1. **OpenAlex key** (how far the search reads): set it up now · later · without.
2. **Missing PDFs** (how papers that are not freely available get their PDF): Zotero by itself · Zotero with a list · by hand at the end · leave them out. Recommend the first, but by hand for a handful of papers or a first small try.
3. **How we go** (only when something is to be set up): step by step together · all steps at once, for those who know both services.

When they are unsure, ask what they have (a Zotero account? a university login? how many papers?) and recommend one way with a reason.

## 3. Set up
First say in a line how many steps there are and what comes after them. Then one step per message, with its number («step 2 of 5»), or several that belong to one website together when they are at ease with it: what it is for in a sentence, its link, exactly what to click, in the menu names of their language, and what they should see then. Say where a setting protects something of theirs. End your turn after each step and wait for their word; look at a picture they send, check yourself what you can, and answer a question before you go on. Give no step that is done already. With «all steps at once» send the whole list and check at the end.

**How a key gets to you.** Never through the chat, and you never print or read the key file. The command `literature-evidence-map store-key openalex --env-file <workspace>/.secrets/api.env` (or `zotero`) asks for it in a terminal without showing it, checks it with the service and keeps it only then. The user should only have to paste the key, so take the first way that works:
1. When you can open a terminal tab in their app, open one with this command; they paste the key and press Enter.
2. Otherwise prepare the file: make it when it is missing (folder mode 700, file mode 600), append the line `ZOTERO_API_KEY=` (or `OPENALEX_API_KEY=`) unless one is there, and open it in their editor when you can (`code <file>` in VS Code, on Windows also `notepad <file>`, on a Mac `open -e <file>`). They paste the key right behind the `=` and save. Then run the same `store-key` command yourself: without a terminal it asks nobody but checks the key that stands in the file.
3. As the last resort they open a terminal on this machine themselves and paste the finished command, which you give them with absolute paths.

### OpenAlex key
1. **Account and key:** <https://openalex.org/settings/api>, sign in or create a free account, copy the key.
2. **Paste it** as above.

Without a key write `search: {pages_per_query: 1, citation_pages_per_parent: 1}` into `records/project.yaml` right after every `init`, because OpenAlex then serves only the first page. Note this in the project's `records/discussion/start.md`; when a key comes later, take the two values out again where that note stands and they are still 1. A key OpenAlex refuses is wrong or expired: store a new one the same way, which replaces it and leaves the other key alone.

### Zotero by itself
1. **Account and program:** a free account (<https://www.zotero.org/user/register>) and the program on their own computer (<https://www.zotero.org/download/>). The program does the searching; the website cannot. When they have it already, they bring it up to date first (Help → Check for Updates...): Zotero 10.0 to 10.0.5 fails to download some publishers' PDFs, and its "Find Full Text" can stand still. In the program they do not log in yet, that comes in step 4; ask whether they are logged in there already.
2. **Group,** the place where you and their Zotero exchange PDFs; one serves all projects. <https://www.zotero.org/groups/new>: name exactly `literature-evidence-map`, type "Private Membership", create. The settings page that follows is right as it stands (Private; reading, editing and files for any group member): "Save Settings".
3. **Key,** which lets you into the group and not into their own library. <https://www.zotero.org/settings/keys/new?name=literature-evidence-map&library_access=0&notes_access=0&write_access=0&all_groups=write>: nothing is ticked under Personal Library, Default Group Permissions stands on "Read/Write" (set it when it does not). The tool works only in this one group, but such a key would open every group they are in or join later. Say so; when they have others or want it strict, "Default Group Permissions" is "None", and under "Per Group Permissions" only `literature-evidence-map` gets "Read/Write". "Save Key", copy it, paste it as above. The answer names the group the key opens.
4. **Sync settings,** so that the program sees the group and brings the PDFs back. In the program Edit → Settings → Account (before Zotero 10 the page is called Sync), on a Mac Zotero → Settings. When they are not logged in yet, say before they log in: **keep this window open until every tick is set, in one go, and change nothing in Zotero meanwhile.** Zotero begins its first sync only when the window closes (so in the code of Zotero 7 to 11), so there is no hurry. After "Log In" the settings for the sync appear on the same page. Set them in this order, so that their own library is not uploaded:
   - "Choose Libraries...": take the tick from My Library, leave it at `literature-evidence-map`. Somebody who synchronises their own library anyway leaves it as it is.
   - "Sync attachment files in My Library": no tick. "Sync attachment files in group libraries": tick.
   - "Sync automatically": ticked; it is so from the start.
   - Close the settings and click the round arrow at the top right once; the group appears at the bottom left.
   - Somebody who keeps their own library off the web looks at <https://www.zotero.org/mylibrary>: it is empty when nothing was uploaded.
5. **Plugin,** which starts the search, so that nobody has to click. Download <https://rinovative.github.io/literature-evidence-map/zotero/literature-evidence-map.xpi> (in Firefox right click → Save Link As), in Zotero Tools → Plugins, the gear at the top right, "Install Plugin From File...", choose the file. Without the plugin the user starts each search: in the group's collection one entry, Ctrl+A, right click → "Find Full Text".

Whether it all works shows in the first round of a project: after `zotero-find` entries stand in the group, and over the next minutes to hours they get their PDF or the tag `no-pdf-found`. Do not wait for that; tell the user what they will see, that Zotero has to be open for it, best in the network or VPN of their university, and look at the numbers of the next round. For the last PDFs by hand the user can add Zotero's browser button (Zotero Connector, <https://www.zotero.org/download/connectors>): one click on the page of a paper saves it, with its PDF where the page gives one, into the selected collection, and `zotero-find` files it. Every other PDF goes into the project's `inbox/`.

### Zotero with a list
For a single round, without account and key: `missing --project P` writes `<name>-without-pdf.bib` into the project's `outputs/`. The user imports it into Zotero as a new collection, marks all entries, right click → "Find Full Text", then right click on the collection → Export Collection, format **BibTeX** with "Export Files", and puts the folder into `P/inbox/`; you run `collect --project P --cache C P/inbox/<folder>` and the commands it prints. An attachment without an entry needs "Create Parent Item" first.

### Publishers directly
There is no key for them. Elsevier and IEEE have interfaces of their own, but they hand out licensed full texts only under an agreement with the user's institution, which its library has to ask for (IEEE's terms for its interface also forbid collecting its content for use in an AI system), and the tool does not use them. Such papers come through Zotero or by hand.

## 4. Close
Say in a few sentences what is set up, what now runs by itself, what is left to them, and that they can change it at any time by asking. Write the comment line, then go on where you were in `START.md` or in the work on the project.
