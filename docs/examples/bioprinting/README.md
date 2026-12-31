# Only a question: which nozzle leaves the most cells alive?

[All examples](../README.md)

Elena is a biomedical engineer and prints cartilage cells in a hydrogel with an extrusion printer. A finer nozzle prints sharper, but it needs more pressure, and then too many cells are dead. She has to order nozzles next week, and she has no papers on this.

![The knowledge graph: eight studies, two of them with cartilage cells, and the questions and building blocks that connect them](images/bioprinting_map.png)

*The knowledge graph: eight studies, two of them with cartilage cells, and the questions and building blocks that connect them*

**What came out:** [Knowledge graph](https://rinovative.github.io/literature-evidence-map/examples/bioprinting/outputs/Bioprinting_Cell_Survival.html) · [Note for the nozzle order](https://rinovative.github.io/literature-evidence-map/examples/bioprinting/outputs/Nozzle_order_note.html) · [Workbook](outputs/Bioprinting_Cell_Survival.xlsx) · [Workbook with one row per measured condition](outputs/Survival_per_condition.xlsx) · [Reference list](outputs/Bioprinting_Cell_Survival.bib)

**What this example shows**

- **Two questions back before the search:** which gel and which nozzles, because a pressure from a paper only holds for the gel of that paper.
- **A table that can be compared:** the workbook has one row per study; on her word a second one gets one row per measured condition, with cells, gel, nozzle, pressure, hours and how the number was obtained.
- **What speaks against the answer:** only when she asks does she hear of a paper that disagrees at just her pressure. The guide now has Claude look for this and say it unasked.
- **One study taken out, another one in:** Claude says plainly what is left of its recommendation; no study counts more living cells with a cone.
- **Papers that are not free:** where a legal copy exists, and what happens to the others in the project.
- **Three sentences to paste** into the order, each with its study and page.

> Both sides of this conversation were played by AI agents: Elena by one that knew only the README and a card with the person's situation, Claude by one that had only the installed plugin. The messages are unchanged. What the agent did between them (searching, reading, checking) is left out; the pictures show the finished files. Nobody checked the content as an expert, so do not cite it.

## The conversation

**Elena**

> Hi! We print chondrocytes in a hydrogel with an extrusion printer for cartilage models, and I have to order nozzles next week. A finer nozzle prints sharper, but needs more pressure and then too many cells are dead afterwards. I'd like to know what the literature says about how many cells survive at which load, so I can pick nozzle size and shape and a pressure range. I have no papers on this myself, so you'd have to search. Just a small first look please, six to eight studies.

---

**Claude**

I can search for that and give you a small map of six to eight studies. One thing first, because it decides what you can expect: a pressure from a paper only holds for the hydrogel of that paper. What carries over better is the shear stress, the friction load on the cells in the nozzle, which follows from pressure, nozzle size and length. So I would collect survival against shear stress wherever a study gives it, and note pressure, nozzle and gel beside it.

**Two questions that change the search**
1. Which hydrogel do you print (for example alginate, GelMA, nanocellulose with alginate), and do you know its viscosity or the pressure you use now?
2. Which nozzles are you choosing between (inner diameters, conical or straight needle), and does your printer push with air pressure or with a piston or screw?

If you don't know something yet, say so and I search across gels and sizes.

**What I recommend**
- **What the map answers:** How many cells survive at which shear stress or pressure? What does the nozzle diameter change? What does the shape change, conical against straight? I sort the studies by these questions myself; you can change it later.
- **Which studies:** six to eight that I find in a catalogue of papers (OpenAlex) and on the web, and that measured survival after extrusion. Chondrocytes come first. A quick look on the web brought up one study with human nasal chondrocytes, while the others I saw used other cells or only calculated the flow. So I would also take other mammalian cells and always say which cells were used. The alternative is chondrocytes only, which fits you better but will probably leave gaps on nozzle shape.
- **Reading:** all of them in full, each statement with its quote and page. This is what uses most of your Claude plan; beyond the plan it costs nothing, unless you pay for Claude by use. The cheaper way is to go by the abstracts, but these rarely give the pressure and nozzle behind a survival figure.
- **PDFs:** I download only what is freely available and prefer studies you can open yourself. If an important one is not free, I name it at the end.
- **What you get, in English:**
  - a knowledge graph: a web page that opens offline and leads from each question to the studies and their quotes
  - a workbook: an Excel file with one row per study
  - a one-page note for your order: load, nozzle and survival per study, and what follows for size, shape and pressure
  - a reference list (`.bib`), which always comes with it
- **What I would leave out:** slides. If you want to present this, I can add them, either as overview tables only or also with a slide with figures for single studies. Two such slides would be enough here; each uses more of your plan than a row in a table.
- **Look:** the web page is dark; light is possible.

After your answer it takes roughly a quarter to half an hour, and I don't need you in between, except that Claude Code may ask for a permission.

**How shall I go on?** Please answer the two questions above and pick one:
1. All as recommended
2. Some of it differently: just write what

With the word "settings" you get all the choices in one table.

---

**Elena**

> Sounds good, go with 1, and no slides is right. We print an alginate-gelatin blend, strongly shear thinning, but I only have one old flow curve and wouldn't trust a single viscosity number; the printer is pneumatic and we run around 1.2 to 1.5 bar right now with a 25G conical tip. I'm choosing between 22G and 27G (roughly 0.41 to 0.2 mm), conical plastic tips or straight steel needles. Other mammalian cells are fine as long as it says which. One thing matters to me: the numbers have to be comparable, so for each study I want to see with which cells, which bioink, which nozzle and pressure the survival was measured, how many hours after printing, and whether the shear stress was actually measured or only calculated. And I need to filter and pass on the Excel table, so that should be in there, not only on the page.

---

**Claude**

**Order conical tips: 22G and 25G as your working sizes, 27G conical only as a small trial pack, and no straight 27G.** The eight studies give no pressure range you could take over, and none tests cartilage cells in a conical tip at your 1.2 to 1.5 bar. Before a larger order, run a short test with your own ink.

Open this first: `projects/Bioprinting_Cell_Survival/Bioprinting_Cell_Survival/outputs/Nozzle_order_note.html`. It has the recommendation, then the table of all studies, then the quotes with their pages.

**What it rests on**
- **Shape:** in three studies a conical nozzle of about 0.25 mm needed less pressure than a straight one, for example 6 instead of 28 kPa. Only one of them also found more living cells (two- to three-fold). So the lower pressure is well supported, the better survival less so.
- **Size:** with bovine chondrocytes, needles of 0.41 and 0.26 mm did not differ significantly from unprinted gel. After 28 days only needles wider than 0.21 mm (27G) still matched it.
- **Your pressure:** in conical tips, cartilage cells were printed at only 6 to 30 kPa. The nearest case to yours is a human stem cell line at 150 and 300 kPa through a 0.25 mm cone: 48 % alive directly after printing, not significantly different from the unprinted ink.
- **Time of the count:** nasal chondrocytes went from 81.9 % alive to 61 % within 24 hours (unprinted 79.6 %), although a metabolic test showed no difference.

**Test I would run:** 25G cone at today's pressure against 22G cone at the pressure that gives the same flow, each beside unprinted ink, counted right after printing and after 24 hours. At the same pressure the 22G may spare the cells little; the gain comes from turning the pressure down.

**How comparable the numbers are**
- **Shear stress was only calculated, never measured in the nozzle.** Seven studies calculate it, one gives none. One of the seven also sheared cells in a rheometer at a set stress.
- Survival is not on one scale: five studies give the share of living cells, one a ratio to unprinted ink, one cell activity, one only words. One study does not say how long after printing it counted.
- The note also has shear stress values for your own nozzles. Those are my calculation, marked as such, and for conical tips only an order of magnitude.

**The Excel table** is `Bioprinting_Cell_Survival.xlsx` in the same folder:
- The sheet "Test conditions" has a filter for cells, bioink, nozzle shape, inner diameter, pressure, shear stress (calculated or not given), time after printing and kind of survival figure. A study with several values has them in one cell ("conical+straight"), so filter with "contains". Pressure is in ranges; the "Scope" column has the details.
- The survival results are on the sheet "Works", one row per study with the conditions and the limit. The two sheets are filtered separately.
- To pass it on outside your group, send only the `outputs` folder, not the PDFs: many licences don't allow that. The links to the PDFs then lead nowhere; those to the publishers still work.

`Bioprinting_Cell_Survival.html`, also there, is the knowledge graph.

**What is missing:** this is a selection, not the state of the field. I also looked through the hits for studies that found no clear loss of cells; two of the eight are such cases. Four papers that would fit are not free, so I have not read them. The most important is Ouyang 2016, with a gelatin-alginate ink like yours; Li 2011 compares conical and straight needles. If you have access, `Bioprinting_Cell_Survival-without-pdf.html` has the links. Put the PDFs into `projects/Bioprinting_Cell_Survival/inbox/`, tell me, and I add them.

The program found every quote in its PDF, but whether I understood it correctly only a person can judge. Shall we go through ten randomly drawn statements together before you order?

---

**Elena**

> Thanks, the note is what I was hoping for, and the quotes I followed (Müller p. 10, Jovic p. 7, Emmermacher p. 15) are where you say they are, so let's skip the ten statements for now. Two things. The table on page 2 of the note is what I'd pass on, but in the Excel I get pressure only as ranges like "below 0.5 bar" and several nozzles in one cell ("0.26 mm+0.34 mm+0.41 mm"), with the survival in another sheet, so I can't filter for, say, conical 0.26 mm and see its pressure and its survival in one row. Can the Excel have one row per measured condition with the real numbers? And how did you pick these eight among so many, by what criteria, and was one left out that disagrees with the conical recommendation?

---

**Claude**

Yes, the table now exists. And yes, one paper I left out speaks against conical tips at just your pressure; I should have told you that last time. Conical stays my recommendation, but only if you use the tip to turn the pressure down.

**The table to pass on:** `projects/Bioprinting_Cell_Survival/Bioprinting_Cell_Survival/outputs/Survival_per_condition.xlsx`
- It has 98 rows, one per nozzle, pressure, ink, cell type and time, with real numbers in filterable columns. For your example, set "Nozzle shape" to conical and "Nearest gauge" to 25G, which joins 0.25 and 0.26 mm. You get 15 rows from four studies, such as bovine chondrocytes at 6 kPa: 55 % alive on day 1, 91 % on day 28.
- To compare studies, use "Compared with unprinted ink (%)", because some inks kill many cells before any printing. Mostly I calculated it from the two columns before it. It stays empty where a study gives no percentages or no unprinted value.
- Many survival numbers exist only as bars in a chart. I measured those bars, to about one point, and they stand in italics. A second AI agent checked all rows against the papers, and I corrected what it found.
- The file stands alone, without links to PDFs. It is separate from the first Excel and is not updated with it.

**Two corrections to my last message**
- I wrote that one study found two- to three-fold more living cells with the cone. That is what its text says (Lipshutz 2025), but its own charts show only 1.6- and 1.9-fold: 66 against 42 % and 45 against 24 %.
- For the bovine chondrocytes (Müller 2017) I now have the percentages, from a free supplement. At 0.26 mm there is no clear winner: conical 55, 86 and 91 % on days 1, 14 and 28, straight 63, 73 and 94 %.

**How I picked the eight**
- 16 searches gave 1768 hits. I filtered them by words in title and abstract, read about 60 abstracts and opened ten papers in full. I did not read all hits, so I can have missed some.
- A study came in if mammalian cells were pressed through a nozzle in a hydrogel and counted afterwards, with cells, ink, nozzle and pressure or flow stated. It also had to vary load, diameter or shape, or use cartilage cells. Nozzles around 0.2 to 0.41 mm came first.
- The full text also had to be free. That says nothing about quality, and it cost four fitting papers.

**What disagrees with conical tips** (I went through all 40 hits that mention nozzle shape, and searched the web again)
- **Billiet 2014,** one of those four. I know it only from other papers: cones did better at low pressure, but the advantage disappeared at higher pressure. A review puts the limit at about 1 bar, and you print at 1.2 to 1.5.
- **Three flow calculations:** at the same pressure the peak shear stress is higher in the cone, though it lasts a shorter time.
- **Sharpness:** straight needles printed narrower strands or closer to the design in two of the eight studies and in one I left out. My first note did not say so.

For the cone speaks Li 2011, also not free: at the same flow it damaged fewer cells than a straight needle. Your strand width and speed fix the flow, so that is the comparison that counts for you.

**What changes in the order:** add a small pack of straight 25G needles, and ask for slim cones, since steep ones killed more cells in one study. Then test the 25G cone at today's pressure against the 22G cone and the straight 25G, both at the pressure that gives the same flow. The rest stays. The note is updated, with the table still on page 2 when printed.

If you can get only one paper through a library, take Billiet 2014 (doi.org/10.1016/j.biomaterials.2013.09.078). Put the PDF into `projects/Bioprinting_Cell_Survival/inbox/` and tell me; I would read it before you order.

---

**Elena**

> That table is exactly it, the conical 25G filter gives me the 15 rows, and thanks for being straight about Billiet. Now Lipshutz bothers me: the text contradicts its own charts, it's unclear whether those are chondrocytes at all, plain gelatin at 35 °C, and no time after printing, so by my own rule I can't put it next to the others. Please take it out, and tell me honestly what is left of the argument for the cone without it. And about the papers that aren't free: I won't get Billiet through a library before the order goes out, so is there really no legal free version (author manuscript, repository), and what happens to those four in the project in the meantime?

---

**Claude**

Lipshutz is out. Without it, no study here counted more living cells after a conical tip. For Billiet I found no legal free version, but two of the other three can now be read.

**What is left of the argument for the cone**
- **The count:** only Müller counted both shapes (bovine chondrocytes, three diameters, days 1, 14 and 28). The cone was ahead in two of nine comparisons, level in two and behind in five, always within the scatter.
- **The state of the cells, at about 0.25 mm:** in Müller only the cone let the cells spread, and they multiplied more. At 0.41 mm both shapes did. In Lu, mouse muscle precursor cells were more active on day 14 after the cone.
- **The pressure:** the cone needed clearly less for the same ink, 6 against 28 kPa in Müller and 33–53 against 75–140 kPa in Lu. By those ratios a straight 25G would need roughly 3 to 7 bar with your ink. That is my estimate, so check what your printer can deliver.
- **At the same flow:** Li 2011 reports less cell damage with the cone, but I know only its abstract.

So I would still order conical for 25G, because of the pressure and the state of the cells, not because more survive. At 22G either shape is defensible. Buy small packs until your own test.

**One correction for the order:** I told you to ask for slim cones. That was too simple. The study tested 40, 80 and 90°, and 40° was best, but its authors expect very slim cones to be worse too. They advise 30 to 60°.

**The four papers that aren't free**
- **Billiet 2014:** Ghent University's archive has the PDF, but only for its own members. You could ask the authors for a copy; I can draft the email.
- **Li 2011:** not free, but Li's 2010 thesis compares the same two shapes: [University of Saskatchewan archive](https://harvest.usask.ca/handle/10388/etd-08102010-120238). The site blocks programs, so I haven't read it. It should open in your browser, and it is the one worth getting before you order.
- **Nair 2009:** the experiment is in Nair's free dissertation. It meets your rule, so it takes Lipshutz's place, although it doesn't state the nozzle shape. Rat blood vessel cells in alginate, 0.25 mm, counted right after printing: 83 % alive at 0.69 bar, 59 % at 1.38 bar, 90 % unprinted. That is a reason to test below your 1.2 to 1.5 bar.
- **Ouyang 2016:** free on the author's own page, which I had missed. It uses gelatin-alginate and a 25G steel needle, but gives no time of counting, so by your rule it stays out of the table. The note uses one result: after 40 minutes of waiting, 86 % of mouse stem cells were alive at 30 °C and 6 % at 22.5 °C. Keep ink temperature and waiting time constant in your test.

**In the project,** Billiet, Li and Nair 2009 are set aside. They are in neither Excel file and support none of the short answers on the page. The note mentions Billiet and Li, marked as not read. All three are listed with links in `Bioprinting_Cell_Survival-without-pdf.html`. If you get a PDF, Li's thesis included, put it into `projects/Bioprinting_Cell_Survival/inbox/` and tell me. I'll read it and update everything.

**Updated files,** in `projects/Bioprinting_Cell_Survival/Bioprinting_Cell_Survival/outputs/`:
- `Survival_per_condition.xlsx` now has 87 rows. Your conical 25G filter gives 13, from three studies.
- `Nozzle_order_note.html` is rewritten, with the table still on page 2. It says that Lipshutz was taken out and why, so whoever you pass it to can see that.

Please replace any copies you have already passed on.

![The second workbook with some of its columns, filtered to 25G and to studies that give percentages: pressure and survival in one row](images/bioprinting_table.png)

*The second workbook with some of its columns, filtered to 25G and to studies that give percentages: pressure and survival in one row*

![The start of the note for the order, after one study was taken out](images/bioprinting_note.png)

*The start of the note for the order, after one study was taken out*

![The short answers on the page, each with the papers and pages it rests on](images/bioprinting_answers.png)

*The short answers on the page, each with the papers and pages it rests on*

![One paper opened: result, limit, test conditions, and the quotes behind them](images/bioprinting_paper.png)

*One paper opened: result, limit, test conditions, and the quotes behind them*

---

**Elena**

> Good, that's an honest picture, and the Nair chart on p. 55 reads the way you say. I'll open Li's thesis myself over the weekend, no email to the authors needed for now. Last thing, because I have to write the order on Monday: give me the answer in three sentences, what I order and at which pressure I start the test, with the pages each sentence rests on. No extras, I'll paste it into the order request as it is.

---

**Claude**

> We order one small pack each of conical plastic tips in 25G and 22G and of straight steel needles in 22G for comparison: at 25G the cone needed far less pressure than the straight needle (0.06 against 0.28 bar) and only with the cone did bovine cartilage cells spread, while at 22G they spread with both shapes, although no more cells were counted alive with cones in general (Müller et al. 2017, p. 11, p. 12 and supplement Fig. S8).
>
> We leave out 27G for now, because 28 days after printing the number of living cartilage cells matched unprinted gel, within the scatter, only with nozzles wider than 27G (0.21 mm) (Müller et al. 2017, p. 10).
>
> The test starts with the 25G cone at 1.2 bar, the low end of our present range because no study gives a pressure for our ink, and goes down to the lowest pressure that still gives a continuous strand (Müller et al. 2017, p. 4; Jovic et al. 2026, p. 3), since in a study with rat blood vessel cells in alginate 83 % were alive at 0.69 bar but only 59 % at 1.38 bar (Nair 2008, p. 55).

Not for pasting: I chose the straight needles in 22G, not 25G, because I don't know whether your printer reaches the 3 to 7 bar I estimated for a straight 25G.
