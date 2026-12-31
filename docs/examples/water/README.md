# Planning a plant: getting PFAS out of a groundwater well

[All examples](../README.md)

Marc is a chemical engineer at a regional water utility. One groundwater well contains PFAS above the limit that will apply, short-chain ones among them. There is an old activated carbon filter on the site. He knows adsorption, ion exchange and membranes, but not the literature on PFAS, and he does not want to only move the problem.

![The plant in the Architecture tab, all stages: solid frames belong to the first stage, dashed ones are added later, orange ones are alternatives](images/water_plant.png)

*The plant in the Architecture tab, all stages: solid frames belong to the first stage, dashed ones are added later, orange ones are alternatives*

**What came out:** [Knowledge graph](https://rinovative.github.io/literature-evidence-map/examples/water/outputs/PFAS_Well_Treatment.html) · [Reference list](outputs/PFAS_Well_Treatment.bib)

**What this example shows**

- **Talking an idea through first:** nothing is searched before the question is clear, and his numbers for the well change the question.
- **The Architecture tab for a plant:** three stages from the simplest one that already helps, the streams between the blocks, and the papers behind each block.
- **A critical question pays off:** he finds a conversion that was too simple; the answer corrects it, on the page too.
- **A change of the plan:** a second way to run the ion exchanger stands beside the first, with its own stream and what the papers say about it.
- **What is not known** is said: papers read from their abstract only, and steps nobody measured.

> Both sides of this conversation were played by AI agents: Marc by one that knew only the README and a card with the person's situation, Claude by one that had only the installed plugin. The messages are unchanged. What the agent did between them (searching, reading, checking) is left out; the pictures show the finished files. Nobody checked the content as an expert, so do not cite it.

## The conversation

**Marc**

> Hi, I'm a chemical engineer at a regional water utility and I'd like to talk an idea through before we search for anything. In one of our groundwater wells we found PFAS, including short-chain ones like PFBA and PFBS, above the limit that will apply to us, and I have to plan a treatment for that well, roughly 40 m³/h. There is an old activated carbon filter on the site. I know adsorption columns, ion exchange and membranes well, but I have never treated PFAS and don't know that literature, and I have no papers. What I can't judge: is the carbon filter enough, or does ion exchange or a membrane have to come behind it? And what happens with the loaded carbon or the concentrate afterwards, because I don't want to just move the problem somewhere else.

---

**Claude**

Good, let's talk first. I have searched nothing yet, so what follows is process knowledge and arithmetic. Treat every statement about PFAS below as something the literature still has to confirm.

**"Is the carbon enough?" is probably a question about run time.** Fresh carbon will take up most PFAS at first. What decides is which compound reaches the limit first, and after how many bed volumes. I expect that to be PFBA, then PFBS: a short chain adsorbs weakly and can be pushed off again by better-adsorbing compounds and by natural organic matter.

For your plant, every 10,000 bed volumes at 10 minutes of empty bed contact time (6.7 m³ of carbon at 40 m³/h) last about 70 days. So the number to look for is the bed volumes to breakthrough of PFBA and PFBS in real groundwater, not a removal percentage from a batch test.

**The three processes do not simply line up behind each other:**
- **Ion exchange** can stand behind the carbon or replace it. A resin used once leaves a solid, a regenerated one leaves a brine. Sulfate, nitrate and organic matter compete for the sites.
- **A tight membrane** (reverse osmosis or tight nanofiltration) is more an alternative than a polishing step. It should hold back short chains too, but the PFAS end up in a concentrate: for 40 m³/h of product at 80 % recovery that is 10 m³/h, all year.

**Your last question should therefore be part of the choice.** Carbon and single-use resin leave a small solid stream, a membrane leaves a large liquid one. For each I would ask whether the PFAS were shown to be destroyed, at what scale, and whether the short chains were measured afterwards. Otherwise they may only have moved, or been cut into shorter ones.

So I see three questions so far:
1. How long does activated carbon hold PFBA and PFBS back, compared with the long chains?
2. What do ion exchange or a membrane gain over carbon alone, under which water conditions?
3. What has been shown to destroy the PFAS in spent carbon, resin, brine or concentrate?

Four things from you would change what I look for. Rough answers are fine, and so is "don't know":
1. **The limit:** is it a sum that includes PFBA and PFBS, or values for single compounds? And which compounds are above it, by about how much?
2. **The water:** roughly how much dissolved organic carbon, sulfate and nitrate?
3. **The old filter:** how much carbon does it hold, or how large is the vessel, and is it still in use for something else?
4. **The residues:** could you discharge a brine or a concentrate anywhere, or must everything leave the site as a solid?

Do the three questions match what you have to decide, or is one missing, for example cost?

---

**Marc**

> Yes, those three are the right questions; cost can wait, I first need to know what works. Roughly: the limit is the sum of 20 PFAS at 0.1 µg/L, PFBA and PFBS count in it, we measure about 0.16 µg/L in total and the two short ones are a good third of that. DOC is around 1 mg/L, sulfate about 40, nitrate about 20 mg/L. The old filter is a pressure vessel with about 8 m³ of bed, the carbon is years old and was put in for pesticides, it's still in the line. A concentrate I can't get rid of, there is only a small sewer connection and the wastewater plant won't thank me for PFAS, so solids leaving the site would be much easier. What I'd like in the end is a drawing of the plant, block by block with the streams between them (water, loaded material, concentrate if there is one), starting with the simplest thing that already helps and growing from there, with the papers behind each block. A small selection is enough, six to eight papers, pilot or full-scale plants rather than beaker tests where they exist, and only the page please, no slides and no table.

---

**Claude**

Your numbers change the question, and they correct something I said.

**It is the sum that has to stay below 0.1 µg/L, not PFBA.** A good third of 0.16 is about 0.06 µg/L for PFBA and PFBS together, so the other compounds make up about 0.10. If the carbon held back only those others and let both short ones through completely, you would be at about 0.06 and within the limit. The first breakthrough of PFBA therefore need not end the run. Two things can spoil this:
- Short chains can leave a loaded bed at a higher concentration than they enter, when other compounds push them off.
- The other 0.10 may contain compounds that also break through early, such as PFPeA or PFHxA. Your lab report with the single values would tell; I can start without it.

**Your vessel:** 8 m³ at 40 m³/h is 12 minutes of contact time, and 10,000 bed volumes last about 83 days. The old carbon has seen up to about 44,000 bed volumes per year, so I would not count on it. A sample before and after the filter would show whether it still does anything or even releases PFAS.

**The drawing I would make, in three stages:**
1. **Fresh carbon in the old vessel.** Streams: well water, treated water, loaded carbon leaving the site for thermal treatment.
2. **Ion exchange behind it,** used once and not regenerated, so that only a solid leaves the site.
3. **Membrane as the alternative,** with its concentrate cleaned on an adsorber. I would draw it although you can't get rid of a concentrate, because it shows what would be left: the PFAS end up on a solid, but the salty water still needs an outlet.

Each block gets the papers it rests on, with quote and page. It is a drawing of the concept, not a design.

A first look on the web, with nothing read yet, found pilot or full-scale work for all three stages, for example a [441-day pilot with carbon and resins on groundwater](https://pmc.ncbi.nlm.nih.gov/articles/PMC11330578) and a [membrane pilot with treatment of the concentrate](https://pub.epsilon.slu.se/24903/). For the loaded carbon I found [one test in a full-scale furnace](https://docs.rwu.edu/fcas_fp/1090), written by the manufacturer, so I will look for independent evidence.

**What I would set up:**
- **Project:** "PFAS in a groundwater well: carbon, ion exchange, membrane and their residues", in English. It answers our three questions.
- **Papers:** I search for six to eight, pilot or full scale first, a laboratory study only where nothing larger exists. I read all of them in full and note result, limits and test conditions (scale, contact time, water).
- **Papers that are not free:** I choose ones that anyone can read in full where possible. If an important one is not, it stands on the map from its abstract only, and I tell you.
- **Output:** only the page, an interactive map that opens in your browser, with the plant drawing in a tab of its own. No slides and no table, as you wish; a small reference list (`.bib`) always comes with it.
- **Sorting:** I decide on topics and methods, and you can change them later. The alternative is that you confirm them first, which costs you one more round.
- **Look:** dark. Light is possible.

It takes roughly 20 to 30 minutes. Reading the papers in full uses most of your Claude plan, and there are no other costs unless you pay Claude by use. Claude Code may ask you for permission in between, and the work stands still until you answer, so look in now and then.

Shall I start like this? "Yes" is enough, or tell me what you want different; "settings" shows every setting in a table.

---

**Marc**

> Yes, start like that, and decide the sorting yourself. Light look please, I'll show it to colleagues on a projector. Good point with the sum, I'll dig out the lab report with the single values tomorrow. One thing for the loaded carbon: I want to see what actually came out of the furnace, not only that it went in.

---

**Claude**

**Fresh carbon in your old vessel is the right first step, and because your limit is a sum, it can be enough for a while. How long depends on the single values in your lab report.** In the one direct comparison I found, a resin held PFBA no longer than the carbon did; its gain starts at PFHxA. A membrane held back both short compounds, but would leave you 4 to 10 m³/h of concentrate without an outlet. For the loaded carbon, the furnace results look good, but they come from the manufacturer and from a set of slides.

Open this file in your browser, tab **Architecture**, and step through the stages with the arrows:
`projects/PFAS_Well_Treatment/PFAS_Well_Treatment/outputs/PFAS_Well_Treatment.html`
A click on a block shows its papers. Under each stage there is a figure with the numbers.

**What was measured, stage by stage**

**1. Fresh carbon** (Riegel 2023, pilot column on PFAS-contaminated groundwater, coconut-shell carbon, 8 min contact time)

| 10 % of the inlet reached | Bed volumes | In your vessel (8 m³, 40 m³/h) |
|---|---|---|
| PFBA | 6,000 | 50 days |
| PFPeA | 11,000 | 92 days |
| PFHxA | 16,000 | 133 days |
| PFOA | 23,000 | 192 days |

- The days are my conversion, not a forecast. Sulfate and nitrate were close to yours, but their water held roughly ten times more PFAS, and DOC was 0.7 mg/L.
- The bed volumes are single values; the paper gives no spread.
- From 11,000 bed volumes on, more PFBA left the bed than entered it. This is the displacement I mentioned.
- There is no run time for PFBS.

**2. Ion exchange behind the carbon**
- Same study, weak-base resin, 2.4 min contact time: 10 % of PFBA after 4,000 bed volumes, of PFHxA after 25,000. The resin bed is much smaller, so in days PFHxA came earlier than on the carbon (42 against 89).
- In a second groundwater pilot with the resin behind the carbon, PFBA and PFPeA broke through the resin too (Tisler 2025).
- The type of resin and the water matter. On membrane permeate, another resin reached 10 % PFBA only after 19,700 ± 3,300 bed volumes, carbon after 820 ± 475 (Griffin 2026, small columns). A resin would need a test on your water.

**3. Membrane**
- Nanofiltration held back more than 92 % of PFBA and PFBS at 90 % recovery (Griffin 2026, pilot). That was wastewater effluent with added PFAS, not groundwater.
- An adsorber can take PFAS out of the concentrate, and resins did this better than carbons (Franke 2021). The salty water remains: about 39,000 m³ a year at 90 % recovery, 88,000 at 80 %.

**What came out of the furnace**

| | Drinking-water carbon, two full-scale kilns, six tests (Mayerberger 2025) | Groundwater carbon, pilot furnace (Potter 2024, US EPA) | Firefighting foam, full-scale waste incinerator (Blotevogel 2026) |
|---|---|---|---|
| Solid | no targeted PFAS on the carbon | > 99.99 % removed | ash: at most 0.35 ng/g above the run without foam |
| Exhaust gas | > 99.9 % removed | > 99.9 % removed, residues included | 0.62–1.86 ng/m³, about as much as without foam |
| Volatile by-products | none detected | not stated | none detected |
| Fluorine found again as fluoride | not stated | not stated | about 89 % (one run, error 10–15 %) |
| Kind of source | manufacturer, abstract only | slides, not reviewed, no concentrations | preprint, one author from BASF |

- **"Removed" is not yet "destroyed".** Only the fluorine balance shows that, and on this page only the foam study has one.
- In the EPA pilot, long-chain PFAS appeared only behind the 1100 °C afterburner, so new compounds can form there.
- **None of these papers measured the burning of loaded resin.** That is a real gap for stage 2.

**Results that point the other way.** I know these from their abstracts only. They concern other materials or an earlier test, so they are not on the page:
- A sewage sludge furnace let about 5 % of the PFAS (molar) out of the stack, mostly as shorter chains (Winchell 2024).
- An earlier full-scale test by the same carbon manufacturer reported > 99.99 % destruction, but found only 61 % of the fluoride again (DiStefano 2022).
- In a landfill leachate pilot, the short chains mainly passed the nanofiltration (Anasori Movahed 2026).

My advice, not from a paper: ask the reactivation company for stack measurements that include short chains and volatile by-products, and for a fluoride balance.

**How far you can rely on it**

- It is a selection, not the state of the field: 923 hits, judged by title and abstract, eight papers on the page.
- I read five of the eight in full. **Tisler, Franke and Mayerberger stand from their abstracts only**, because the publishers refuse downloads by a program. That is less than I promised.
- The 441-day pilot I mentioned earlier (Chow 2022) had the same problem and is left out for now.
- All four are free to read in a browser. `PFAS_Well_Treatment-without-pdf.html`, next to the page, has the links. Save the PDFs into `projects/PFAS_Well_Treatment/inbox/` and tell me; I then read them and update the page. Mayerberger is the most useful one, for your furnace question.
- The page is a concept drawing, not a design. If you want to test my work, `projects/PFAS_Well_Treatment/records/reports/build.md` lists ten randomly drawn statements with quote and page.
- To pass the page on outside your utility, send only the `outputs` folder, since not every licence allows passing on the PDFs beside it. The links to the publishers still work then.

**What I need from the lab report**

The values for **PFBA, PFBS, PFPeA and PFHxA**, and the sum of the rest. If the other 0.10 µg/L is mostly PFOA, PFOS and longer, carbon alone may last for several months, going by Riegel's numbers. If much of it is PFPeA and PFHxA, the sum passes the limit much earlier, and stage 2 becomes interesting. Send me the numbers and I will work it out for your vessel.

![A click on a block shows what it does here and the papers behind it](images/water_block.png)

*A click on a block shows what it does here and the papers behind it*

![The knowledge graph with the eight papers; pale circles are papers known only from their abstract](images/water_map.png)

*The knowledge graph with the eight papers; pale circles are papers known only from their abstract*

---

**Marc**

> Thanks, I went through the stages and followed a few quotes into Riegel and the incineration preprint, they are where the page says. One thing in the carbon block I don't get: the 50 days for PFBA are the 6,000 bed volumes at 8 min, converted one to one to my 12 min. But the same paper says that going from 8 to 24 min made the throughput until full PFBA breakthrough 23 % worse. So does a deeper bed help me for the short ones or not, and in which direction does it shift that my water has about a tenth of their PFAS? And a small thing in the drawing: the carbon has a dashed frame, which the legend calls optional, while the text below says "always". Which is it?

---

**Claude**

You found a real gap: I carried the bed volumes over unchanged, and the page did not say so clearly. In short:
- **A deeper bed runs longer in days, but each m³ of carbon treats less water** before PFBA passes fully.
- **I would not count on your lower PFAS level to lengthen the run.** The papers do not even agree on the direction.
- **The carbon belongs to the core.** The dashed frame was my mistake.

**Deeper bed**

The 23 % are bed volumes, so the time still goes up. Riegel's Fig. 6, converted to your 40 m³/h:

| Carbon | Contact time | Bed volumes until PFBA passes fully | Days |
|---|---|---|---|
| your 8 m³ | 12 min | about 10,600 (between their 8 and 16 min) | 88 |
| 16 m³ | 24 min | about 8,500 | 142 |

- Twice the carbon gives about 1.6 times the days. Riegel explains the loss by competition: in the upper part of the bed other compounds push PFBA off again.
- From 8 to your 12 min the loss is only about 4 %. The values are read off a bar chart.
- **Your 50 days are the 10 % point, and the paper does not report how that one shifts with contact time.** Two effects oppose each other: in a deeper bed the mass transfer zone takes up a smaller share, which delays the first breakthrough, and displacement brings it forward. If it shifted like the full breakthrough, 50 days would become 48.
- They tested this for PFBA only, not for the longer chains.

**Lower PFAS level**

First a correction. I said "roughly ten times more"; their Table 3 gives about 2.4 µg/L without PFPrA, so it is **about fifteen times** your sum. For PFBA alone the gap is much smaller: 0.19 µg/L against at most 0.06 in your water, so about a third.

- **Theory says longer.** Riegel's isotherm for PFBA (Freundlich exponent 0.72, demineralised water) would give about 1.4 times the bed volumes at a third of the concentration.
- **That isotherm does not describe the real column.** At full breakthrough their carbon held at most 4.4 µg/g of PFBA, while the isotherm gives about 250 (my calculation; the isotherm was measured on another carbon, powdered). Other substances take most of the sites. You have fewer competing PFAS, but slightly more DOC (1 against 0.7 mg/L).
- **The one direct comparison in our papers points the other way.** On the same kind of membrane permeate, 10 % of PFBA came after 820 ± 475 bed volumes with the little PFAS the membrane had let through, and after 3,130 ± 560 with PFAS added (Griffin 2026). These were small columns with another carbon, and 10 % of a very low inlet is hard to measure, so I would not turn this into a rule either.

So keep the 50 days as an order of magnitude. A column test with your water and your carbon, sampled at several bed depths, would answer both questions.

**Where your low level does help is the sum.** At its peak, Riegel's column released PFBA at about 1.25 times the inlet (read off Fig. 5). Even if your whole third were PFBA, that would be about 0.075 µg/L, still below 0.1. That leaves about 0.025 µg/L for all the others, so their breakthrough ends your run, and a second vessel only for PFBA would be poor value.

**The frame**

"Always" is right. Solid now means part of stage 1: well, carbon, reactivation and what leaves it, network. Dashed means added later: ion exchange, waste incineration with its ash and scrubber water, membrane and its concentrate. The one exception is stage 3, where the membrane would replace the carbon; the text says so now.

**Changed on the page**

Reload `projects/PFAS_Well_Treatment/PFAS_Well_Treatment/outputs/PFAS_Well_Treatment.html`:
- The frames are corrected.
- The figure of stage 1 says that the bed volumes are taken over unchanged, and shows the comparison of 8 and 16 m³.
- "Ten times" is now "fifteen times".
- The Griffin comparison stands behind the carbon block, with quote and page.

![The text of stage 1 after his question, with the comparison of two bed sizes](images/water_stage1_text.png)

*The text of stage 1 after his question, with the comparison of two bed sizes*

---

**Marc**

> That answers it, and the comparison of 8 and 16 m³ in the figure is exactly what I'll be asked, thanks. The frames are right now. One change to the plan: the resin block says "used once", but the resin that Riegel measured is the regenerable one, and the regenerate there is a few bed volumes at several thousand times the concentration. That is a small volume I could have collected by a tanker, quite unlike 10 m³/h of membrane concentrate. Please show regeneration on site beside "used once" as the other way to do this step, with the regenerate as its own stream and where it would go, and what the papers say about how well it worked.

---

**Claude**

You are right on both points: the run times on the page belong to the regenerable resin, and its regenerate is a small volume. **Regeneration worked well in the pilot, but only with 45 % ethanol in the liquid. What a tanker collects is therefore a flammable, acidic or salty liquid, and none of our papers tested how to destroy it.**

Stage 2 now shows both ways side by side: "Used once" and "Regenerated". The regenerate is a stream of its own, from the resin to a tank on site and by tanker to waste incineration. Reload `projects/PFAS_Well_Treatment/PFAS_Well_Treatment/outputs/PFAS_Well_Treatment.html`.

**How well it worked**

**Pilot column** (Riegel 2023, weak-base resin, one bed, regenerated four times in this order):

| Regeneration | Volume | PFAS washed off | Run afterwards |
|---|---|---|---|
| 1: salt in water | 3 bed volumes | none | outlet unchanged |
| 2 and 3: salt in 45 % ethanol | 3 | 60–80 % of each | PFPeA and PFHpA in the outlet from the start |
| 4: hydrochloric acid in 45 % ethanol | 6 | nearly all acids from C4 to C8 | 10 % of PFBA after 7,000 bed volumes, of PFPeA after 12,000 |

- The last run was about as good as the first (4,000 and 10,000), but at 10 instead of 25 bed volumes per hour, so the two are not strictly comparable.
- The good result rests on one regeneration. There are no values for PFBS or PFOS.
- The strong-base resin that held single short chains longer could not be regenerated. For a resin used once, the paper therefore gives no run times for your compounds.

**Full scale** (Kempisty 2024, new on the page): a groundwater plant of about 45 m³/h, close to your size.
- 26 regenerations since 2019 without loss of performance. The PFAS recovered matched the PFAS taken up within 2.5 %, which the authors call an estimate.
- **They do not regenerate at the well.** The loaded vessel goes by truck to a central plant that serves three sites, on average every 8 months, and a stand-by vessel takes its place.
- It is not proof for your case. The limits there were for PFOS, PFHxS and PFOA. The sum of 28 PFAS in the treated water still averaged 0.27 µg/L, from 16 µg/L at the inlet. Sulfate and nitrate were far lower than yours (at most 3 and 1.3 mg/L).
- The authors work for the supplier.

**How much liquid**

My calculation for 40 m³/h, with Riegel's 10 bed volumes per regeneration and the resin alone on the water:

| Regenerated when 10 % passes of | Regenerate per year |
|---|---|
| PFHxA | 140 m³ |
| PFPeA | 350 m³ |
| PFBA | 880 m³ |
| for comparison: membrane, 90 % recovery | 39,000 m³ |

A 1.6 m³ bed (2.4 min, as in the pilot) would give 10 to 16 m³ each time, so roughly one tanker: every 42 days if PFHxA sets the interval, every 7 days if PFBA does. Behind the carbon the resin would fill more slowly.

**Where it would go**

- **To waste incineration, as drawn.** This is my assumption, not a tested route. The closest measurement is the incinerator with firefighting foam, which is also a PFAS liquid.
- **Usual practice is to distil first** (Ling 2025, Kempisty 2024): the alcohol is used again, and the rest is loaded onto an adsorber. At the full-scale plant that left about 500 kg of solid a year, which went to thermal treatment. Destruction was not measured there either.

**What I would clarify first**

1. Will a disposal company take a liquid with 45 % ethanol, acid and PFAS, and at which plant?
2. Is there a regeneration service that swaps vessels? That would keep ethanol off your site. With ethanol on site you need explosion protection (my remark, not from a paper).
3. Could you do without ethanol? Behind the carbon the resin would mainly see the short chains. In a batch test with another weak-base resin, 1 M caustic soda took off about 80 % of PFBA and nearly all PFPeA, but less than a tenth of the longer ones. With 2 M it was under 40 % (read off Fig. 9), so this is only an idea for a test.

**One paper swapped**

To stay at eight papers, I took Franke 2021 (membrane, read from its abstract only) off the page to make room for Kempisty 2024, which I read in full. The block "Adsorber on concentrate" now rests on what Griffin 2026 reports about earlier studies, and the remark that resins did better there than carbons is gone. If you prefer nine papers, tell me and Franke comes back.

Six of the eight are now read in full. Tisler and Mayerberger still stand from their abstracts, and the list of links in `PFAS_Well_Treatment-without-pdf.html` is up to date.

![Stage 2 after his change: the resin used once or regenerated, with the regenerate as a stream of its own](images/water_stage2.png)

*Stage 2 after his change: the resin used once or regenerated, with the regenerate as a stream of its own*

![The text of stage 2: run times, how well regeneration worked, and how much liquid leaves](images/water_stage2_text.png)

*The text of stage 2: run times, how well regeneration worked, and how much liquid leaves*
