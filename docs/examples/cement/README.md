# A reference list to check: is low-clinker cement ready for reinforced concrete?

[All examples](../README.md)

Daniel is a civil engineer and writes a short conference paper with a colleague who reads no German: is LC3, a cement in which calcined clay and limestone replace half of the clinker, ready for reinforced concrete? His reference list comes partly from a chatbot, and he does not trust it. The list and the draft were made for this example, with errors on purpose.

![The picture for the talk, slide 2 of the English slides: four studies at a glance](images/cement_comparison.png)

*The picture for the talk, slide 2 of the English slides: four studies at a glance*

**What was there before:** [literatur.bib](paper/literatur.bib) · [artikel.tex](paper/artikel.tex)

**What came out:** [Knowledge graph (German)](https://rinovative.github.io/literature-evidence-map/examples/cement/outputs/LC3_Stahlbeton_Eignung.html) · [Knowledge graph (English)](https://rinovative.github.io/literature-evidence-map/examples/cement/outputs/LC3_Stahlbeton_Eignung_en.html) · [Check report on his list and draft (German)](https://rinovative.github.io/literature-evidence-map/examples/cement/outputs/Pruefbericht_Liste_und_Entwurf.html) · [Slides (German)](outputs/LC3_Vortrag_mit_Vergleichsbild.pptx) · [Slides (English)](outputs/LC3_Vortrag_mit_Vergleichsbild_en.pptx) · [Workbook (German)](outputs/LC3_Stahlbeton_Eignung.xlsx) · [Workbook (English)](outputs/LC3_Stahlbeton_Eignung_en.xlsx) · [Reference list of the project](outputs/LC3_Stahlbeton_Eignung.bib) · [Reference list of the draft](outputs/literatur_artikel.bib) · [His list, corrected](outputs/literatur_korrigiert.bib) · [His draft, corrected](outputs/artikel_korrigiert.tex)

**What this example shows**

- **The list is checked first:** one paper does not exist, one entry stands there twice, one DOI leads to a paper on dental aligners, and years and authors are wrong.
- **The draft, too:** which cited sentence the paper really supports, and an English wording where it does not.
- **A summary sentence that was too coarse:** asked for test age and absolute values, Claude corrects its own statement.
- **One picture for the talk** that compares the studies, added as a slide on his word.
- **Page, slides and workbook in German and in English,** and at the end the draft with a list of only the works it cites.

> Both sides of this conversation were played by AI agents: Daniel by one that knew only the README and a card with the person's situation, Claude by one that had only the installed plugin. The messages are unchanged; they are in German. What the agent did between them (searching, reading, checking) is left out; the pictures show the finished files. Nobody checked the content as an expert, so do not cite it.

## The conversation

**Daniel**

> Hoi, ich bin Bauingenieur (Tragwerke, Stahlbeton) und schreibe mit einem Kollegen einen kurzen Konferenzartikel: Ist LC3, also Zement mit kalziniertem Ton und Kalkstein, reif für Stahlbetontragwerke, bei der Festigkeit und vor allem bei der Dauerhaftigkeit (Chlorid, Karbonatisierung)? Hier im Ordner liegen literatur.bib und artikel.tex, der Entwurf zitiert aus der Liste. Die Liste habe ich aus einem Chatbot, einem älteren Bericht und dem Gedächtnis zusammengetragen, ich traue ihr ehrlich gesagt nicht ganz. Kannst du sie prüfen und eine Literaturkarte daraus machen? Bitte nichts über die Liste hinaus suchen, ausser es fehlt offensichtlich etwas.

---

**Claude**

Hoi! Ja, beides geht. Ich habe die acht Einträge eben schon gegen das DOI-Verzeichnis Crossref gehalten, und dein Misstrauen ist berechtigt: Eine Arbeit steht doppelt in der Liste, eine DOI führt zu einer Arbeit über Zahnschienen, zwei Einträge haben falsche Angaben (Jahr, Autoren), und **`brunner21`, die Zehnjahresstudie, finde ich weder bei Crossref noch in der Zeitschrift noch im Web.** An ihr hängt in deinem Entwurf der Satz, dass die Karbonatisierung kein Problem sei.

So würde ich vorgehen:

**Was die Karte beantwortet.** Wie weit trägt LC3 bei der Festigkeit, beim Chloridwiderstand und bei der Karbonatisierung, unter welchen Bedingungen wurde das gemessen, und welche Rolle spielt der Kaolinitgehalt des Tons (dein TODO in der Diskussion)? Die Karte ist auf Deutsch, Titel und Zitate bleiben im Original.

**Aus welchen Arbeiten.** Aus den sechs echten deiner Liste. Weil `brunner21` wegfällt, fehlt offensichtlich etwas: gemessene Karbonatisierung unter natürlicher Bewitterung statt im Schnelltest. Dafür würde ich gezielt ein bis zwei echte Arbeiten suchen, sonst nichts. Ohne diese Suche bliebe die Karte bei den sechs, und die Lücke würde nur benannt.

**Was du bekommst:**
- einen **Wissensgraphen**: eine Seite für den Browser, mit kurzen Antworten und zu jeder Aussage das wörtliche Zitat mit Seitenzahl
- eine **Excel-Tabelle**: eine Zeile pro Arbeit mit Ergebnis, Einschränkung und Links
- einen **Prüfbericht**: was an jedem Eintrag deiner Liste stimmt oder nicht, und ob die zitierte Arbeit den Satz in deinem Entwurf wirklich trägt
- eine **korrigierte Kopie der Liste** mit deinen Zitierschlüsseln, damit der Entwurf weiter funktioniert. `literatur.bib` und `artikel.tex` selbst fasse ich nicht an.

**Folien** würde ich weglassen, du schreibst ja einen Artikel. Falls ihr sie für den Vortrag wollt, lassen sie sich später aus denselben Daten bauen: nur Übersichtstabellen oder zusätzlich Einzelfolien mit Abbildungen, die mehr von deinem Claude-Plan brauchen.

**Was ich sonst entscheiden würde:**
- **Lesen:** alle Arbeiten ganz, soweit das PDF frei zugänglich ist. Das braucht am meisten von deinem Plan, ist bei sieben, acht Arbeiten aber überschaubar. Die Alternative wäre, nur die wichtigsten ganz zu lesen und den Rest nach der Zusammenfassung einzuordnen.
- **Fehlende PDFs:** Was hinter einer Bezahlschranke liegt, ordne ich nach der Zusammenfassung ein, ohne geprüfte Zitate, und nenne es dir am Schluss. Wenn du Zugang hast, kannst du das PDF nachreichen.
- **Sortierung** nach Fragen und Themen: mache ich, du änderst nachher, was dir nicht passt. Oder du bestätigst sie vorher.

**Dauer:** grob eine Viertelstunde ab deinem Ja, ohne Gewähr.

Passt das so?
1. **Ja, alles wie empfohlen.** Dann lege ich los.
2. **Teilweise anders:** Schreib mir einfach, was. Was du nicht nennst, mache ich wie empfohlen.

Mit dem Wort «Einstellungen» zeige ich dir alle Wahlmöglichkeiten in einer Tabelle.

---

**Daniel**

> Oha, Zahnschienen. Und Brunner soll es gar nicht geben? Die Zehnjahresstudie kam vom Chatbot, auf ihr steht mein ganzer Satz zur Karbonatisierung. Wie sicher bist du da, kann es nicht einfach sein, dass Crossref sie nicht führt? Sonst passt es wie empfohlen, auch die ein, zwei Arbeiten zur natürlichen Karbonatisierung darfst du suchen. Nur die Folien will ich doch: Wir halten den Vortrag an der Konferenz, Übersichtstabellen genügen, Abbildungen aus den Arbeiten brauche ich nicht. Leg los.

---

**Claude**

**Zu Brunner: Ich bin sehr sicher, dass es die Studie so nicht gibt.** Dass nur Crossref sie nicht führt, ist kaum möglich:
- Die Artikel dieser Zeitschrift stehen in Crossref. Für Band 147 sind es 29 Fachartikel; keiner hat diesen Titel, keiner ist von Brunner oder Halloran.
- Auch OpenAlex und eine Websuche kennen sie nicht.
- Für zehn Jahre im Freien bis 2021 hätte man 2011 betonieren müssen. Der früheste LC3-Beton im Freien, den ich fand, stammt aus einem Werksversuch von 2013 in Kuba.

Ganz beweisen lässt sich ein Fehlen nie. Den Satz kannst du aber nicht stehen lassen, denn die echten Arbeiten sagen etwas anderes.

**Ist LC3 reif?**
**Beim Chlorid ja, bei der Karbonatisierung nur mit Vorbehalt.** Und zu deinem TODO: Nein, das gute Ergebnis beim Chlorid gilt nicht auch für die Karbonatisierung.

- **Chlorid:** Alle sechs Arbeiten, die es untersuchen, sehen LC3 vorn. Im Migrationsversuch war der Koeffizient von LC3-Beton rund halb so gross wie bei CEM I (Dhandapani 2025). Gesichert ist der Vorteil ab etwa 40 bis 50 % Kaolinit im Ton (Dhandapani 2024).
- **Karbonatisierung:** Im Schnelltest ist LC3 schneller. Bei normaler Luft (650 Tage, 20 °C, 57 % Luftfeuchte) hielt von drei Tonen nur jener mit 70 % Kaolinit mit CEM I mit:

  | Beton | Tiefe nach 650 Tagen | auf 50 Jahre hochgerechnet |
  | --- | --- | --- |
  | CEM I | 6.8 ± 1.5 mm | 36 mm |
  | LC3, Ton mit 70 % Kaolinit | 7.7 ± 1.9 mm | 41 mm |
  | LC3, Ton mit 50 % Kaolinit | 10.6 ± 1.6 mm | 56 mm |
  | LC3, Ton mit 20 % Kaolinit | 9.3 ± 1.7 mm | 49 mm |

  Das ist eine einzige Arbeit (Dhandapani 2025), im Klimaraum statt im Freien, und die Streuung ist gross. Die Richtung ist klar, die Millimeter sind es nicht.
- **Festigkeit:** «Within a week» steht nicht in `yu24`. Dort waren es nach 7 Tagen 21.4 statt 23.4 MPa, gleichauf erst nach 28 Tagen. Bei `ram_kaolinit` erreichte LC3 nach 28 Tagen nur 82 % (Ton mit 42 % Kaolinit) und 69 % (18 %) von CEM I.
- **Korrosion der Bewehrung:** offen. Die beiden Übersichten in der Karte kommen nicht zum gleichen Schluss.

**Deine Liste**
| Eintrag | Befund |
| --- | --- |
| `scrivener18`, `ram_kaolinit` | stimmen |
| `bautista26` | echt, Titel unvollständig (es ist eine Übersicht) |
| `li25` | echt, in der DOI zwei Ziffern vertauscht, daher die Zahnschienen |
| `dhandapani22` | echt, aber von 2024 und mit 15 Autoren |
| `yu24` | echt, aber von 2025 und mit vier Autoren |
| `serdar23` | sehr wahrscheinlich dieselbe Arbeit wie `ram_kaolinit`, gestrichen |
| `brunner21` | nicht auffindbar, gestrichen |

Dazugekommen sind zwei Arbeiten: Dhandapani 2025 (die Tabelle oben) und Martirena 2019 (Betonblöcke an der Küste Kubas).

**Was du öffnest**
Alles liegt in `projects/LC3_Stahlbeton_Eignung/LC3_Stahlbeton_Eignung/outputs/`:
1. **`Pruefbericht_Liste_und_Entwurf.html`** zuerst: jeder Eintrag, jeder zitierte Satz deines Entwurfs, mit Belegstelle und einem englischen Vorschlag, wo der Satz nicht hält.
2. **`literatur_korrigiert.bib`**: mit deinen Schlüsseln. `brunner21` fehlt darin, LaTeX meldet das Zitat also, bis der Satz geändert ist.
3. **`LC3_Stahlbeton_Eignung.html`**: die Karte. Dazu `.xlsx` mit dem Vergleich LC3 gegen Portlandzement und `.pptx` mit sechs Folien, nur Tabellen. Die Folien konnte ich nur als Text prüfen, schau sie bitte einmal durch.

**Was offen ist**
- **Zwei Arbeiten kenne ich nur aus der Zusammenfassung:** `scrivener18` (Bezahlschranke) und Martirena 2019. Letztere ist [frei lesbar](https://docs.lib.purdue.edu/icdcs/2018/icc/21), lässt sich aber nur von Hand herunterladen. Sie hat die Karbonatisierung im Freien gemessen, das PDF lohnt sich also.
- **Eine dritte könnte dir das liefern, was Brunner versprach:** [Rathnakumar u. a. 2026](https://doi.org/10.1016/j.cemconres.2026.108279), bis zu 12 Jahre natürliche Karbonatisierung von Mischzementen, frei lesbar. Ob LC3 dabei ist, sagt die Zusammenfassung nicht.

  Leg die PDFs in `projects/LC3_Stahlbeton_Eignung/inbox/`, dann lese ich sie und führe alles nach.
- Die Karte ist eine Auswahl von acht Arbeiten, nicht der Stand der Forschung. Dass jedes Zitat wörtlich im PDF steht, ist geprüft. Lies die Stellen trotzdem selbst nach, bevor du sie zitierst.

Falls ihr den Vortrag auf Englisch haltet: Ich kann Folien und Karte auch auf Englisch bauen, sag einfach Bescheid.

![The check report (German): every entry of his list with the finding and what to change](images/cement_check.png)

*The check report (German): every entry of his list with the finding and what to change*

![The knowledge graph (English version): eight papers in three topics](images/cement_map.png)

*The knowledge graph (English version): eight papers in three topics*

---

**Daniel**

> Danke, der Prüfbericht ist genau, was ich brauche. Die Tabelle 9 und 10 bei Dhandapani 2025 und die Stelle bei Yu habe ich im PDF nachgeschlagen, das stimmt so. Peinlich, dass mein Karbonatisierungssatz auf einer erfundenen Quelle stand. Eine Frage zum Chlorid: «rund halb so gross» im Migrationsversuch, in welchem Prüfalter und bei welchem w/b? Bei solchen Zementen macht es ja viel aus, ob man nach 28 oder nach 90 Tagen prüft, und mich interessieren die absoluten Werte, nicht nur das Verhältnis. Und zu den Folien: Die Tabellen sind recht textlastig. Für den Vortrag hätte ich gern ein einziges Bild, das die Studien auf einen Blick vergleicht: pro Studie die Mischung (wie viel Klinker ersetzt ist), was geprüft wurde (Festigkeit, Chlorid, Karbonatisierung) und ob LC3 besser oder schlechter als Portlandzement abschnitt. Geht das?

---

**Claude**

**«Rund halb so gross» war zu grob, das korrigiere ich.** Der Satz steht so im Fazit von Dhandapani 2025, passt aber nicht zu den Messwerten derselben Arbeit. Je nach Ton und Prüfalter hatte LC3-Beton 5 bis 55 % des Werts von CEM I. Und ja, das Bild geht, es ist fertig.

**Chloridmigration: die Werte**
Dhandapani 2025: Beton mit w/b 0.50, NT BUILD 492, geprüft nach 28, 90 und 180 Tagen. Migrationskoeffizient in 10⁻¹² m²/s, ± Standardabweichung, in Klammern der Anteil am Wert von CEM I im gleichen Alter:

| Beton | 28 Tage | 90 Tage | 180 Tage |
| --- | --- | --- | --- |
| CEM I | 9.2 ± 1.3 | 7.2 ± 0.4 | 7.5 ± 0.4 |
| LC3, Ton mit 20 % Kaolinit | 5.0 ± 0.4 (55 %) | 3.2 ± 0.3 (45 %) | 2.4 ± 0.5 (32 %) |
| LC3, Ton mit 50 % Kaolinit | 3.0 ± 0.1 (33 %) | 1.7 ± 0.2 (24 %) | 0.60 ± 0.06 (8 %) |
| LC3, Ton mit 70 % Kaolinit | 0.77 ± 0.24 (8 %) | 0.43 ± 0.05 (6 %) | 0.38 ± 0.03 (5 %) |

Im PDF stehen die Werte nur als Balken (Fig. 7, S. 9). Die Zahlen stammen aus den [offenen Daten der Autoren](https://doi.org/10.5518/1675). Wie viele Probekörper dahinterstehen, sagt die Arbeit nicht.

**Zum Prüfalter hast du recht:** CEM I verbessert sich nach 90 Tagen nicht mehr, LC3 schon. Eine Prüfung nach 28 Tagen zeigt den Vorteil von LC3 hier also zu klein.

Die beiden anderen Arbeiten haben nur nach 28 Tagen geprüft:
- **Ram 2023**, Beton, w/b 0.40: CEM I 12.3, LC3 6.2 (Ton mit 42 % Kaolinit) und 9.2 (18 %). Aus Fig. 10 abgelesen, auf etwa 0.1 genau.
- **Li 2025**, Mörtel, w/b 0.40: Portlandzement 13.3, LC3 1.0 bis 1.4.

Vergleiche die absoluten Werte nur innerhalb einer Studie. CEM I liegt bei Ram trotz tieferem w/b höher als bei Dhandapani, Zement und Mischung sind eben andere.

**Falls du meinen englischen Satz zum Chlorid schon übernommen hast, ersetze ihn bitte.** Dort stand, mit 18 bis 20 % Kaolinit sei der Gewinn nach 28 Tagen klein. Für Dhandapani 2025 stimmt das nicht, es sind 45 %. Der neue Satz steht im Prüfbericht in Abschnitt 3, die Werte unter [11] und [12]. Die Karte ist ebenfalls nachgeführt.

**Das Bild für den Vortrag**
Es ist **Folie 2** in `projects/LC3_Stahlbeton_Eignung/LC3_Stahlbeton_Eignung/outputs/LC3_Vortrag_mit_Vergleichsbild.pptx`. Pro Studie eine Zeile:

| Studie | ersetzt | Festigkeit, 28 Tage | Chlorid | Karbonatisierung |
| --- | --- | --- | --- | --- |
| Dhandapani 2025 | 46–48 % | schlechter | besser | meist schlechter |
| Li 2025 (Mörtel) | 50 % | schlechter | besser | schlechter |
| Ram 2023 | 45 % | schlechter | besser | nicht geprüft |
| Yu 2025 | 50 % | gleich | nicht geprüft | nicht geprüft |

Auf der Folie ist die Mischung ein Balken aus Zement, Ton, Kalkstein und Gips. Die Urteile sind farbige Felder mit Wort und Pfeil, darunter stehen die Werte in Prozent von Portlandzement. Alles lässt sich in PowerPoint bearbeiten, die Quellen mit Seitenzahl stehen in den Notizen.

Das solltest du dazu wissen:
- **Ersetzt** heisst: Anteil am Bindemittel, der nicht Portlandzement ist. Das ist nicht ganz dasselbe wie Klinker, denn auch CEM I enthält etwas Gips.
- **Nur Laborstudien.** Die Übersichtsarbeiten haben keine eigene Mischung. Die Feldstudie aus Kuba (Martirena 2019) kenne ich nur aus der Zusammenfassung. Legst du mir ihr PDF in `projects/LC3_Stahlbeton_Eignung/inbox/`, prüfe ich, ob sie als fünfte Zeile taugt; Messwerte aus dem Freien täten dem Vortrag gut.
- **Eine Annahme bei Ram:** Für die Mischung mit dem 18-%-Ton druckt Tabelle 4 340 kg/m³ Zement. Das geht mit dem Bindemittelgehalt nicht auf, ich halte es für einen Druckfehler und rechne wie bei der anderen Mischung mit 45 %.
- **Bitte einmal in PowerPoint anschauen.** Ich habe die Folie nur als Nachzeichnung mit einer anderen Schrift gesehen.
- Die Datei ist eine Kopie der Folien. Ändert sich die Karte, muss ich die Kopie neu erzeugen, das geschieht nicht von selbst.

![The short answers on the page, each with the papers and pages it rests on](images/cement_answers.png)

*The short answers on the page, each with the papers and pages it rests on*

---

**Daniel**

> Das Bild ist genau, was ich mir vorgestellt habe, und danke, dass du die «halb so gross» von dir aus korrigiert hast. Den Druckfehler bei Ram sehe ich gleich wie du: 340 kg Zement plus 102 Ton plus 51 Kalkstein gibt nie 340 kg Bindemittel. Zwei Dinge zum Bild: Der Gipsanteil ist auf dem dunklen Grund kaum zu sehen, und es fehlt mir ein Hinweis, dass alle Studien bei gleichem w/b vergleichen, nicht bei gleicher Festigkeitsklasse. In der Praxis würde man das w/b senken, bis die Festigkeit stimmt, und dann sähe auch die Karbonatisierung anders aus. Hat das eine der Arbeiten gemacht? Und mein Kollege liest kein Deutsch: Kannst du Seite und Folien samt dem Bild auch auf Englisch bauen? Das PDF aus Kuba hole ich später, das muss heute nicht mehr hinein.

---

**Claude**

**Für die Karbonatisierung hat das keine der sechs gelesenen Arbeiten gemessen, für Chlorid gibt es eine Studie.** Beides am Bild ist geändert, und Seite und Folien gibt es jetzt auch auf Englisch.

**Gleiche Festigkeit statt gleiches w/b**
- **Chlorid, gemessen:** Die RILEM-Übersicht (Dhandapani 2024, S. 16) berichtet von Betonen, die auf die Festigkeitsklassen M30 und M50 eingestellt wurden, mit Portlandzement und mit LC3 (Ton mit 50 % Kaolinit). Der Migrationskoeffizient von LC3 war rund zehnmal tiefer, und das blieb bis 1400 Tage so. Die erreichten Festigkeiten und das w/b dieser Mischungen nennt die Übersicht nicht. Der Text gibt als Quelle [Dhandapani 2018](https://doi.org/10.1016/j.cemconres.2018.02.005) an.
- **Karbonatisierung, nur empfohlen:** Dhandapani 2025 (S. 10) rät für LC3 mit metakaolinarmem Ton zu tieferem w/b und mehr Bindemittel, damit es für XC3 bis XC5 taugt. Geprüft haben sie das nicht.
- **Festigkeit, nur gerechnet:** Laut Yu 2025 (S. 11) müsste das w/b bei 50 % Ersatz von 0.50 auf 0.47 sinken, um 28-Tage-Festigkeiten um 36 MPa zu halten. Chlorid und Karbonatisierung kommen dort nicht vor.

Deine Vermutung ist also plausibel, mit diesen Arbeiten aber nicht belegt. In den Treffern meiner früheren Suche fand ich dazu zwei Arbeiten, die nicht in der Karte sind und von denen ich nur die Zusammenfassung kenne:
- **[Gettu u. a. 2019](https://docs.lib.purdue.edu/icdcs/2018/keynote/1)** rechnet die Lebensdauer von Brückenpfeiler und Träger. Bei Chlorid hält LC3 rund zehnmal länger als Portlandzementbeton ähnlicher Festigkeitsklasse. Bei Karbonatisierung könnte es laut wenigen Messdaten kürzer halten. Ob auch dort die Festigkeitsklasse gleich war, wird aus der Zusammenfassung nicht klar.
- **[Elgalhud u. a. 2016](https://doi.org/10.1680/jmacr.16.00371)** stützt deine Überlegung, aber für Kalksteinzement ohne Ton: Bei gleicher Festigkeit karbonatisiert er weniger stark als bei gleichem w/z.

**Mein Vorschlag:** Gettu 2019 passt genau zu deiner Frage und liegt im selben Tagungsband wie das PDF aus Kuba. Lade später beide herunter und lege sie in `projects/LC3_Stahlbeton_Eignung/inbox/`, dann lese ich sie und führe Karte und Bild nach.

**Was am Bild neu ist**
- **Gips** ist jetzt weiss, und sein Anteil steht als Zahl neben dem Balken. Bei Ram ist das eine Prozent Gips dazugekommen, das vorher nur in den Notizen stand.
- **Gleiches w/b** steht zuoberst: «Vier Laborstudien bei gleichem w/b, nicht bei gleicher Festigkeit». Unten steht, dass man in der Praxis das w/b senken würde und keine der vier Studien Chlorid oder Karbonatisierung so gemessen hat.

Denselben Hinweis habe ich in die Kurzantworten der Karte und in den Prüfbericht aufgenommen. **In den englischen Vorschlägen zu Festigkeit und Karbonatisierung (Abschnitt 3) steht er nun auch.** Falls du sie schon übernommen hast, vergleiche sie bitte noch einmal.

**Für deinen Kollegen**
Alles liegt in `projects/LC3_Stahlbeton_Eignung/LC3_Stahlbeton_Eignung/outputs/`:

| Was | Englisch | Deutsch |
| --- | --- | --- |
| Folien mit dem Bild | `LC3_Vortrag_mit_Vergleichsbild_en.pptx` | `LC3_Vortrag_mit_Vergleichsbild.pptx` |
| Seite (Karte) | `LC3_Stahlbeton_Eignung_en.html` | `LC3_Stahlbeton_Eignung.html` |
| Tabellen | `LC3_Stahlbeton_Eignung_en.xlsx` | `LC3_Stahlbeton_Eignung.xlsx` |

Gib ihm am besten den ganzen Ordner `LC3_Stahlbeton_Eignung/LC3_Stahlbeton_Eignung/`, denn die Links öffnen die PDFs daneben. Auch die Notizen zum Bild sind englisch.

- **Die Übersetzung** habe ich ganz durchgelesen und dabei Fehler behoben. Aus «20-%-Ton» war etwa ein Tonanteil von 20 % geworden statt ein Ton mit 20 % Kaolinit. Schaut die Fachwörter trotzdem kurz durch.
- **Die Folien** habe ich wieder nur als Nachzeichnung gesehen, nicht in PowerPoint.
- **Der Prüfbericht** ist nur auf Deutsch, die Satzvorschläge darin sind englisch. Soll ich ihn für deinen Kollegen auch übersetzen?

![The workbook, sheet «LC3 versus Portland cement»: B better, G equal, S worse, U mixed, depending on the clay or the test](images/cement_table.png)

*The workbook, sheet «LC3 versus Portland cement»: B better, G equal, S worse, U mixed, depending on the clay or the test*

---

**Daniel**

> Sehr gut, das englische Bild und die Seite habe ich angeschaut, das kann ich so weitergeben. Den Prüfbericht brauchst du nicht zu übersetzen, die Satzvorschläge sind ja englisch. Die Stelle mit M30 und M50 in der RILEM-Übersicht habe ich nachgelesen, die nehme ich in die Diskussion. Zum Abschluss: Ich übernehme deine vier Satzvorschläge. Kannst du sie in eine Kopie des Entwurfs einsetzen und mir dazu eine saubere Literaturliste geben, in der nur noch steht, was der Artikel dann wirklich zitiert? Und was mache ich mit brunner21 und dem alten Satz: einfach streichen, oder muss ich dem Kollegen und im Artikel etwas dazu sagen? Er hat den Entwurf mit dem Satz schon gesehen.

---

**Claude**

**Im Artikel einfach streichen, dem Kollegen aber sagen.** Entwurf und Literaturliste sind bereit.

**Brunner und der alte Satz**
**Im Artikel** braucht es keinen Hinweis: Ein Entwurf ist nicht veröffentlicht, und der Satz ist ersetzt. Zwei Dinge sind trotzdem wichtig:
- **Habt ihr schon etwas eingereicht**, etwa eine Kurzfassung mit diesem Satz oder dieser Quelle? Dann müsst ihr es dort berichtigen.
- **Schreibt nicht, es gebe keine Langzeitstudie.** Ich habe nur eng gesucht. [Rathnakumar u. a. 2026](https://doi.org/10.1016/j.cemconres.2026.108279) misst Mischzemente bis zu 12 Jahre; ob LC3 dabei ist, ist offen.

**Deinem Kollegen** solltest du es sagen. Er hat den Satz gelesen und könnte ihn weiterverwenden, und eure Antwort auf die Titelfrage ändert sich: Aus «kein Problem» bei der Karbonatisierung wird «braucht Aufmerksamkeit». Hier ein Text zum Kopieren:

```
I have to correct something in the draft you have seen. The sentence that carbonation is no concern, with the ten-year field study (brunner21), is out. The reference came from a chatbot, and it is not in Crossref, OpenAlex or a web search. Please do not use it anywhere else.

The studies I could check say something different. In accelerated tests, LC3 carbonates faster than Portland cement. In air of normal CO2 content, after 650 days in a climate chamber, only concrete with a clay of 70% kaolinite performed similarly to CEM I. So our answer changes: LC3 is better against chloride, but carbonation needs attention.

The claim that LC3 reaches the strength of Portland cement within a week was also wrong, and so were several entries in the reference list. The new draft and list are attached; comments in the .tex file name the page behind each statement. The new sentences were drafted with an AI tool, so please check them against the papers too.
```

**Klärt auch, was die Konferenz zu KI verlangt.** Viele Verlage wollen eine Angabe, wenn KI bei Text oder Literatursuche geholfen hat. Bei euch trifft beides zu: Die erste Liste kam zum Teil von einem Chatbot, die neuen Sätze sind von mir.

**Die beiden Dateien**
Sie liegen in `projects/LC3_Stahlbeton_Eignung/LC3_Stahlbeton_Eignung/outputs/` und gehören in denselben Ordner:
- **`artikel_korrigiert.tex`**: der Entwurf mit den neuen Sätzen. Dein `artikel.tex` ist unverändert.
- **`literatur_artikel.bib`**: genau die sieben Arbeiten, die der Text zitiert. Die Feldstudie aus Kuba (`martirena19`) fehlt, weil kein Satz sie zitiert.

Was du beim Durchlesen siehst:
- **Drei Sätze sind neu, der erste zu LC3 blieb**, weil er stimmt. Aus dem einen Absatz wurden vier, weil die neuen Sätze länger sind.
- **Leicht angepasst** habe ich zwei Stellen: w/b ist beim ersten Mal ausgeschrieben, und CEM I ist als Portlandzement eingeführt.
- **Nach jedem Absatz** steht als Kommentar die Seite im PDF. Vor dem Einreichen löschen.
- **Die Diskussion** ist leer bis auf dein TODO. Für M30 und M50 kannst du `dhandapani22`, S. 16, zitieren, der Eintrag ist schon in der Liste. Schreib «as reported in», denn die Originalstudie haben wir nicht gelesen.

**Vor dem Einreichen**
- **`scrivener18` habe ich nur in der Zusammenfassung gesehen.** Schau die Stelle im PDF nach, falls ihr Zugang habt.
- **«Clinker causes most of the emissions of concrete»** hat keine Quelle. Yu 2025, S. 11, rechnet für seinen Beton ohne LC3 mit 83.9 % der Emissionen aus dem Zement. Das würde den Satz stützen, wenn du «cement» statt «clinker» schreibst.
- **Die 45 bis 92 %** beim Chlorid habe ich aus den [offenen Daten von Dhandapani 2025](https://doi.org/10.5518/1675) gerechnet, die 50, 25 und 10 % bei Ram aus Fig. 10 abgelesen. Erwähnt das im Artikel kurz.
- **Einmal übersetzen:** LaTeX gibt es hier nicht. Geprüft habe ich, dass jedes Zitat seinen Eintrag hat und umgekehrt.

Kommen die PDFs aus Kuba und von Gettu dazu, führe ich Karte, Bild und auf Wunsch den Artikel nach. Viel Erfolg an der Konferenz!
