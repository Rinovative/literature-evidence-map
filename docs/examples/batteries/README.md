# Five PDFs of my own: how much capacity does an e-bike battery have left?

[All examples](../README.md)

Jana is an electrical engineer and builds battery packs for e-bikes. She wants to know the remaining capacity of a pack in service without discharging it fully. A colleague gave her five papers, and on Thursday the team decides which method to try first. She has the smallest paid Claude plan.

![The knowledge graph: five papers in three topics, with the questions, method groups and building blocks that connect them](images/batteries_map.png)

*The knowledge graph: five papers in three topics, with the questions, method groups and building blocks that connect them*

**What came out:** [Knowledge graph](https://rinovative.github.io/literature-evidence-map/examples/batteries/outputs/Akku_SoH_Schaetzung.html) · [Slides](outputs/Akku_SoH_Schaetzung_mit_Vergleich.pptx) · [Workbook](outputs/Akku_SoH_Schaetzung.xlsx) · [Reference list](outputs/Akku_SoH_Schaetzung.bib)

**What this example shows**

- **Your own PDFs, no search:** the folder is read in, whatever the files are called.
- **Which slides, and what costs much of the plan:** she hears both before anything starts and picks slides with figures only for the three papers whose measurement her charger can make itself.
- **A technical question before a decision:** how many cells would they have to age? The answer names page and table, and keeps what the papers say apart from what Claude suggests.
- **A slide of its own** where the overview tables are not enough, here a comparison of the methods.
- **A new chat some days later:** the team's own names for the papers, two clearer sentences, one slide less and one deck instead of two.

> Both sides of this conversation were played by AI agents: Jana by one that knew only the README and a card with the person's situation, Claude by one that had only the installed plugin. The messages are unchanged; they are in German. What the agent did between them (searching, reading, checking) is left out; the pictures show the finished files. Nobody checked the content as an expert, so do not cite it.

## The conversation

### First chat

**Jana**

> Hoi, ich bin Elektroingenieurin, wir bauen Akkupacks für E-Bikes. Wir möchten die Restkapazität (State of Health) eines Packs im Betrieb bestimmen, ohne es dafür einmal ganz zu entladen, denn darauf wartet kein Kunde. Ein Kollege hat mir fünf Paper in den Ordner `papers/` gelegt, die Dateinamen sagen leider wenig. Kannst du mir daraus eine Übersicht machen, welche Methode was braucht und wie gut sie ist? Am Donnerstag entscheiden wir im Team, was wir zuerst ausprobieren. Bitte nur diese fünf, nichts dazusuchen.

---

**Claude**

Hoi! Ja, das geht gut, und es bleibt bei diesen fünf Papern. Das steckt hinter den Dateinamen:

| Datei in `papers/` | Paper | Erstautor, Jahr |
| --- | --- | --- |
| `EIS_degradation_ML.pdf` | Identifying degradation patterns of lithium ion batteries from impedance spectroscopy using machine learning | Zhang, 2020 |
| `Jones_uneven_usage.pdf` | Impedance-based forecasting of lithium-ion battery performance amid uneven usage | Jones, 2022 |
| `voltage relaxation capacity 2022.pdf` | Data-driven capacity estimation of commercial lithium-ion batteries from voltage relaxation | Zhu, 2022 |
| `s41467-023-38458-w.pdf` | Deep learning to estimate lithium-ion battery state of health without additional degradation experiments | Lu, 2023 |
| `PINN battery (Teams).pdf` | Physics-informed neural network for lithium-ion battery degradation stable modeling and prognosis | Wang, 2024 |

Alle fünf sind in Nature Communications erschienen. Bisher habe ich nur das erste ganz angeschaut, von den anderen kenne ich erst den Titel. Schon am ersten sieht man, worauf es ankommt: Es schätzt die Kapazität aus einer Impedanzmessung, geprüft an Knopfzellen mit 45 mAh. Das ist weit weg von einem E-Bike-Pack. Ich halte deshalb bei jedem Paper auch fest, woran gemessen wurde.

**Mein Vorschlag**

- **Was die Übersicht beantwortet:** Was muss man für jede Methode messen und mitbringen (Signal, Ladezustand, Wartezeit, zusätzliche Hardware, Trainingsdaten)? Wie genau ist sie, und an welchen Zellen, Temperaturen und Lastprofilen wurde das gezeigt? Was fehlt bis zum Einsatz in einem Pack? Alles auf Deutsch, die Zitate bleiben englisch.
- **Lesen:** Alle fünf ganz. Zu jeder Aussage kommt die Textstelle mit Seitenzahl, und das Programm prüft, ob das Zitat wörtlich im PDF steht.
- **Keine Suche:** Ich ordne nur, was dein Kollege dir gegeben hat. Das ist also eine Auswahl und nicht der Stand der Forschung.
- **Sortierung:** Themen, Leitfragen und Vergleichsspalten lege ich fest, und du änderst nachher, was dir nicht passt. Du könntest sie auch vorher bestätigen, bei fünf Papern lohnt sich das aber kaum.

**Was du bekommst**

- **Eine Arbeitsmappe (Excel):** Eine Zeile pro Paper, dazu ein Blatt, das die Methoden Spalte für Spalte vergleicht. Das ist wohl das Wichtigste für euren Entscheid.
- **Folien (PowerPoint) für Donnerstag:** Zuerst die Kurzantworten, dann eine Übersichtstabelle aller fünf.
- **Eine Webseite zum Durchklicken:** Sie zeigt Paper, Methoden und Fragen als Netz, mit allen Zitaten. Sie läuft ohne Internet im Browser. Dazu kommt immer eine Literaturliste (`.bib`).

**Wie die Folien aussehen:** Ich empfehle neben der Tabelle drei oder vier Detailfolien mit Abbildungen aus den Papern, eine pro Messprinzip. Möglich ist auch eine für jedes der fünf oder gar keine. Jede Detailfolie braucht mehr von deinem Claude-Kontingent als eine Tabellenzeile. Seite und Folien sind dunkel, auf Wunsch hell, zum Beispiel zum Ausdrucken.

**Aufwand:** Als grober Richtwert eine Viertelstunde bis eine halbe Stunde nach deinem Ja. Am meisten Kontingent braucht das Lesen der fünf Paper, danach kommen die Detailfolien.

Wenn du magst, schreib gleich dazu, welche Zellen ihr verbaut (Chemie, Format) und was euer Batteriemanagement heute misst. Dann kann ich genauer sagen, was zu euch passt. Es geht auch ohne.

**Soll ich so anfangen?**
1. Ja, alles wie empfohlen.
2. Ja, aber einiges anders: Schreib einfach, was.

Mit «Einstellungen» zeige ich dir alle Wahlmöglichkeiten in einer Tabelle.

---

**Jana**

> Ja, mach so, aber bitte hell statt dunkel, wir schauen das am Beamer an. Die Seite und die Folien sind fürs Team gedacht. Bei den Detailfolien hätte ich es gern anders: eine eigene Folie mit Abbildung nur für die Paper, deren Messung unser Ladegerät selber machen könnte, also Spannung und Strom, ein Impedanzmessgerät haben wir nicht. Wir verbauen 18650er NMC-Rundzellen, 13s4p, geladen wird CC-CV mit rund 0,3C, das BMS misst die Spannung jeder Parallelgruppe, den Packstrom und zwei Temperaturen. Ich habe nur das kleine bezahlte Claude-Abo: reicht das für alles, oder soll ich etwas weglassen?

---

**Claude**

Die Übersicht ist fertig. **Ich würde zuerst das Ende der Ladung und die Ruhespannung danach ausprobieren.** Beides fällt bei derselben Vollladung an, braucht nur Spannung und Strom und wurde an NMC-Rundzellen 18650 geprüft. Der Haken: Alle fünf Paper haben an Einzelzellen gemessen, keines an einem Pack.

Öffne zuerst die Folien: `projects/Akku_SoH_Schaetzung/Akku_SoH_Schaetzung/outputs/Akku_SoH_Schaetzung.pptx`

**Was welche Methode braucht und wie gut sie ist**

| Methode | Messung | Daten vom eigenen Zelltyp | Fehler auf Testzellen | Geprüft an |
| --- | --- | --- | --- | --- |
| **Ladeende** (Wang 2024) | Spannung in den letzten 0,2 V, CV-Strom von 0,5 bis 0,1 A, dazu die Zyklenzahl | zum Nachlernen eine gealterte Zelle mit gemessener Kapazität | MAPE 0,65 bis 1,21 % je Datensatz (S. 7) | 387 Zellen: NMC, NCA, NMC+NCA, LFP |
| **Ruhespannung** (Zhu 2022) | Zellspannung, 30 min ohne Strom nach dem Vollladen | zum Nachlernen eine solche Zelle je Alterungsbedingung | RMSE 1,1 % auf NCA (S. 5), nach dem Nachlernen 1,7 % auf NMC (S. 8) | 130 Zellen 18650: NCA, NMC, NMC+NCA |
| **Teilladekurve** (Lu 2023) | geladene Ah zwischen 3,5 und 4,0 V bei Konstantstrom | nur Ladekurven ohne Kapazitätswert, auch die erste im Neuzustand | MAE innerhalb 1,43 %, Einzelfehler bis 8,87 % (S. 5) | 65 Zellen, fünf Typen |
| **Impedanz** (Jones 2022) | Spektrum mit 57 Frequenzen im leeren Zustand, dazu die geplanten Ströme | Alterungsversuche | 8,2 % im Median, als Prognose für den nächsten Zyklus (S. 3 und 7) | 88 Knopfzellen |
| **Impedanz** (Zhang 2020) | Spektrum mit 60 Frequenzen nach 15 min Ruhe | Alterungsversuche | R² = 0,88 auf einer Zelle bei 25 °C (S. 2), im Haupttext kein Fehler in Prozent | 12 Knopfzellen, 45 mAh, LCO |

**Die Fehler nicht direkt vergleichen:** RMSE gewichtet grosse Abweichungen stärker, MAE und MAPE mitteln den Betrag (MAPE in Prozent des Messwerts), und die Testzellen sind verschieden. Ohne Nachlernen lag die Ruhespannung auf anderen Zelltypen über 3,4 % RMSE (S. 8).

**Was ihr am eigenen Pack klären müsst**
Das sind meine Folgerungen, sie stehen so nicht in den Papern:

- **Spannungsauflösung:** In Zhus Abbildung 1b sinkt die Ruhespannung einer NCA-Zelle über 1000 Zyklen nur um rund 30 bis 45 mV (von mir abgelesen). Euer BMS müsste also wenige Millivolt sauber auflösen, und in der Ruhezeit darf kein Balancing laufen.
- **Ladestrom am Ende:** 0,5 bis 0,1 A pro Zelle sind bei 4p rund 2,0 bis 0,4 A Packstrom, wenn er sich gleich verteilt. Schaut nach, ob euer Ladegerät vorher abschaltet.
- **Parallelgruppen:** Ihr messt immer vier Zellen zusammen. Eine einzelne schwache Zelle kann darin untergehen.
- **Teilladekurve:** Das Fenster beginnt bei 3,5 V. Da ist die NMC-Zelle in Lus Abbildung 2b fast leer, der Akku müsste also fast leer ans Ladegerät. Dafür lud Lu die NCA-Zellen mit 0,3C, wie ihr.

**Ein günstiger erster Schritt** geht ohne Hardware: Zhus Alterungsdaten sind öffentlich, mit NMC-Zellen 18650 zu 3,5 Ah, und Wang hat seine Methode auch an diesen Daten geprüft. Wangs Code ist ebenfalls öffentlich, von Zhu nur der zur Datenverarbeitung. Damit könntet ihr beide Methoden nachrechnen, bevor ihr eigene Zellen altert.

**Dein Abo**
Für diese Übersicht hat es gereicht, weggelassen habe ich nichts. Wie viel vom Kontingent weg ist, sehe ich nicht. Das Teuerste, das Lesen der fünf Paper, ist gemacht. Fragen dazu kosten jetzt vergleichsweise wenig. Kommt einmal das Limit, bleibt alles gespeichert, und du schreibst danach «weiter».

**Was im Ordner `outputs/` liegt**
- **Folien** (11, hell): Kurzantworten auf Folie 2, alle fünf Paper auf Folie 5. Danach kommen je eine Textfolie und eine Folie mit Abbildung zu Wang, Lu und Zhu. Zur Impedanz gibt es keine, wie gewünscht.
- **Arbeitsmappe** (`.xlsx`): Die Blätter «Was die Methode braucht» und «Woran sie geprüft ist» vergleichen mit Kürzeln, erklärt im Blatt «Legende».
- **Webseite** (`.html`, hell): Ein Klick auf ein Paper zeigt Ergebnis, Grenzen und alle Zitate mit Seite.
- **Literaturliste** (`.bib`).

Fürs Team kopierst du den ganzen Ordner `projects/Akku_SoH_Schaetzung/Akku_SoH_Schaetzung/`, sonst öffnen die Links zu den PDFs nichts. Weitergeben darfst du ihn, alle fünf Paper stehen unter CC BY 4.0.

**Wie geprüft ist das?** Alle Zitate stehen wörtlich in den PDFs. Ob die Aussagen dazu passen, habe ich selbst am Text geprüft. Ein zweiter Agent hat die Kurzantworten kontrolliert und in jeder etwas Ungenaues gefunden, das habe ich korrigiert. Die Folien habe ich nur in einer groben Nachzeichnung gesehen, nicht in PowerPoint. Blättere sie vor Donnerstag bitte einmal durch.

**Eine Frage:** Die Vergleichstabelle von oben fehlt in den Folien, weil das Programm so eine Folie nicht kennt. Soll ich sie als eigene Folie in eine Kopie der Präsentation einbauen?

![The short answers on the page, each with the papers and pages it rests on](images/batteries_answers.png)

*The short answers on the page, each with the papers and pages it rests on*

![One paper opened: result, scope, how it was tested, and the quotes behind it](images/batteries_paper.png)

*One paper opened: result, scope, how it was tested, and the quotes behind it*

![A slide with a figure from the paper: voltage and current of one cycle, and the rest voltage falling over 1000 cycles (figure: Zhu et al. 2022, Nature Communications, CC BY 4.0)](images/batteries_slide_12.png)

*A slide with a figure from the paper: voltage and current of one cycle, and the rest voltage falling over 1000 cycles (figure: Zhu et al. 2022, Nature Communications, CC BY 4.0)*

---

**Jana**

> Danke, das hilft sehr. Ich habe die Folien durchgeblättert und auf der Seite ein paar Zitate bis ins PDF verfolgt, das passt, und ja, bitte bau die Vergleichstabelle als eigene Folie ein. Was ich für Donnerstag noch brauche: Wie viele eigene Zellen müssten wir altern, bis so ein Modell auf unserem Zelltyp taugt? Bei Zhu heisst es «eine Zelle je Alterungsbedingung»: wie viele Bedingungen waren das bei den NMC-Zellen, über wie viele Zyklen, und wie oft wurde dabei die Kapazität wirklich gemessen? Und bei Wang die eine Zelle: bis zu welchem SoH war die gealtert, und wie stark streut der Fehler von Testzelle zu Testzelle? Bitte mit der Stelle im Paper, damit ich nachlesen kann.

---

**Claude**

**Rechnet mit drei Zellen je Temperatur: zwei zum Nachlernen und eine, die das Modell nie sieht.** Bei der tiefsten und der höchsten Temperatur eures Betriebs sind das sechs Zellen. Das ist meine Empfehlung, keine Zahl aus den Papern. Dort reichten weniger: bei Zhu drei Zellen insgesamt, bei Wang eine.

Die Vergleichstabelle ist Folie 3 in dieser Kopie, nimm sie für Donnerstag: `projects/Akku_SoH_Schaetzung/Akku_SoH_Schaetzung/outputs/Akku_SoH_Schaetzung_mit_Vergleich.pptx`

«Anhang» heisst unten: die Supplementary Information des jeweiligen Papers, Links am Schluss.

**Zhu: drei Bedingungen, 19 Kapazitätswerte zum Nachlernen**
Die Bedingungen sind drei Temperaturen, immer mit 0,5C geladen und 1C entladen (S. 3, Tabelle 1, und S. 4, Abb. 1d).

| Temperatur | Gealterte Zellen | Zyklen bis 71 % Restkapazität | Gemessene Kapazitätswerte | Davon zum Nachlernen |
| --- | --- | --- | --- | --- |
| 25 °C | 23 | 250 bis 500 | 5490 | 2 |
| 35 °C | 4 | 1250 bis 1500 | 4712 | 13 |
| 45 °C | 28 | rund 1000 | 17 600 | 4 |

Alles von S. 3, die letzte Spalte aus dem Anhang, Tabelle 14 (S. 22).

- **Gemessen wurde in jedem Zyklus:** Jede Entladung mit konstantem Strom bis 2,5 V galt als Kapazitätsmessung (S. 3).
- **Zum Nachlernen** diente je Temperatur eine zufällig gewählte Zelle, davon nur jeder 100. Zyklus (S. 7). Die 4 Werte bei 45 °C passen nicht recht zu rund 1000 Zyklen, das Paper erklärt es nicht.
- **Ergebnis:** RMSE 1,7 % auf den übrigen NMC-Daten (S. 8, Tabelle 3). Mit allen Werten der drei Zellen sind es 1,4 % (Anhang, Tabelle 13, S. 22).
- **Ohne das Vortraining an 66 NCA-Zellen,** also nur mit den 19 Werten, kam dasselbe Verfahren auf 3,9 % (S. 8, Tabelle 3), in einer linearen Variante aber auf 1,9 % (Anhang, Tabelle 15, S. 23). Ein einfaches lineares Modell gehört also in euren Vergleich.

**Wang: eine Zelle, gealtert bis rund 80 %**
- **End-SoH:** Im Text steht nur «cycled to failure» (S. 4). Im Anhang, Abb. S.4 (S. 5), fällt die erste Zelle von knapp 2,0 auf rund 1,6 Ah nach etwa 390 Zyklen. Das sind rund 80 % der Nennkapazität, von mir aus der Kurve abgelesen.
- **Bedingung:** eine einzige, NMC-Zelle mit 2 Ah bei Raumtemperatur, 2C laden, 1C entladen (Anhang, S. 3). Das ist weit weg von euren 0,3C.
- **Fehler:** RMSE 1,00 bis 1,45 %, je nachdem, an welchem Datensatz vortrainiert wurde (S. 8, Tabelle 4).
- **Streuung zwischen den Testzellen:** Für diesen Fall nennt das Paper keine. Der Fehler ist ein Mittel aus zehn Trainingsläufen und stützt sich auf nur zwei Testzellen (Anhang, Tabelle S.2, S. 7).

Einen Anhaltspunkt gibt das voll trainierte Modell (rund 60 % der Zellen im Training) auf Zhus NMC-Zellen, mit 11 Testzellen (Anhang, Tabelle S.4, S. 9). Der MAPE je Zelle reicht von 0,42 bis 2,34 %. Mittel 1,19 % und Standardabweichung 0,66 Prozentpunkte habe ich daraus berechnet. Bei 25 °C liegt er höher (1,33 bis 2,34 %, vier Zellen) als bei 45 °C (0,42 bis 1,11 %, sechs Zellen).

**Wie ich auf sechs Zellen komme**
- **Zwei Zellen zum Lernen:** Wang hat ohne Vortraining sechs Lade- und Entladeprofile mit wenigen Zellen gerechnet (Anhang, Tabelle S.7, S. 12). Mit einer Zelle lag der MAPE je nach Profil zwischen 1,0 und 25 %, mit zwei zwischen 0,8 und 2,0 %. Mit Vortraining ist dieser Vergleich nicht gezeigt.
- **Die Randtemperaturen:** Fehlte Zhus NCA-Modell im Training die mittlere Temperatur, lag der RMSE bei 1,5 %. Fehlte eine äussere, waren es 2,5 bis 4,4 % (Anhang, Tabelle 6, S. 19).
- **Bis ans Ende altern,** also auf 70 bis 80 %: Laut Zhu braucht das Training den ganzen Alterungsverlauf (Anhang, S. 2).
- **Eine Testzelle je Temperatur** zeigt nur grobe Fehler. Für eine Aussage zur Streuung bräuchtet ihr mehr.

Altert die Zellen mit eurem eigenen Ladeprofil und messt die Kapazität etwa alle 50 Zyklen mit einer vollen Entladung (auch das ist mein Vorschlag).

**Für Donnerstag wichtig ist die Dauer.** Aus Zhus Abb. 1a (S. 4) lese ich gut vier Stunden je Zyklus ab. 250 bis 1500 Zyklen wären damit grob eineinhalb bis neun Monate, mit 0,3C eher mehr. Ich würde darum zuerst mit Zhus öffentlichen NMC-Daten rechnen und die eigenen Zellen parallel starten. Fürs Pack reicht das noch nicht: Dafür müsste zusätzlich mindestens eine 4p-Gruppe an eurem BMS mitaltern.

**Zum Nachlesen und zu den Dateien**
- **Anhänge:** [Zhu](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-022-29837-w/MediaObjects/41467_2022_29837_MOESM1_ESM.pdf) und [Wang](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-024-48779-z/MediaObjects/41467_2024_48779_MOESM1_ESM.pdf), frei beim Verlag. Sie gehören zu deinen Papern, weitere Literatur habe ich nicht gesucht. Lokal liegen sie unter `projects/Akku_SoH_Schaetzung/records/discussion/supplements/`.
- **Geprüft:** Auf der Webseite haben Zhu und Wang je einen neuen Eintrag zum Nachlernen, die Zitate stehen wörtlich im PDF. Die Zahlen aus den Anhängen prüft das Programm nicht, die habe nur ich nachgelesen.
- **Folie 3:** Bei Zhu steht neu, dass es drei Bedingungen sind. Ich habe die Folie nur in einer groben Nachzeichnung gesehen, schau sie bitte kurz in PowerPoint an.
- **Kopie:** Baue ich die Präsentation neu, erneuert sich die Kopie nicht von selbst. Ich muss sie dann nochmals erstellen.

Soll ich die Zellenzahl mit den Stellen auch als Folie in die Kopie einbauen?

![The comparison of the methods, added as a slide on her word](images/batteries_slide_3.png)

*The comparison of the methods, added as a slide on her word*

---

**Jana**

> Genau das habe ich gebraucht, und Tabelle 14 im Anhang von Zhu habe ich nachgeschaut, die 2, 13 und 4 stehen dort so. Ja, bitte als Folie gleich nach der Vergleichstabelle: die Zellenzahl mit den Stellen und die Dauer dazu. Schreib dort deutlich hin, was aus den Papern stammt und was dein Vorschlag ist, sonst gilt die Sechs am Donnerstag als Literaturwert.

---

**Claude**

Die Folie ist drin, als Nummer 4 gleich nach der Vergleichstabelle. Ihr Titel sagt es schon: **«Eigene Zellen altern: Vorschlag sechs, kein Literaturwert».**

Datei: `projects/Akku_SoH_Schaetzung/Akku_SoH_Schaetzung/outputs/Akku_SoH_Schaetzung_mit_Vergleich.pptx`

Die Folie hat zwei farblich getrennte Blöcke:

- **«Steht in den Papern»** (grau): Zellenzahl und Fehler bei Zhu und Wang, was mit nur einer Zelle oder ohne eine der Temperaturen passiert, und die Zyklen bis 71 %. Jede Zeile nennt Seite und Tabelle, ein Klick darauf öffnet das PDF oder den Anhang.
- **«Vorschlag und Schätzung des KI-Agenten, nicht aus den Papern»** (violett): die sechs Zellen, die Dauer von grob 1,5 bis 9 Monaten und die zusätzliche 4p-Gruppe fürs Pack. Bei der Dauer steht, wie sie gerechnet ist: 250 bis 1500 Zyklen aus Zhu mal gut vier Stunden, von mir aus Abb. 1a abgelesen.

**Eine Korrektur zu Zhu**
Ich schrieb, die 4 Werte bei 45 °C passten nicht recht zu rund 1000 Zyklen. Beim Nachprüfen habe ich eine wahrscheinliche Erklärung gefunden: **Nicht alle NMC-Zellen liefen bis 71 %.** Im kleinen Diagramm in Abb. 1d (S. 4) enden rund zwölf Zellen schon bei etwa 200 Zyklen und fünf bei etwa 400.

Mit einem Wert alle 100 Zyklen passen 2 Werte zu rund 200 Zyklen und 4 Werte zu rund 400. Nach den Kurven in Abb. 1d hatten solche Zellen noch etwa 80 % der Nennkapazität. Das ist meine Ablesung. Wie weit die drei Nachlernzellen gealtert waren, sagt das Paper nicht, und so steht es unten auf der Folie.

Für euch heisst das: Vielleicht reicht es, bis rund 80 % zu altern, dann wird es kürzer. Belegt ist das nicht, darum bleibe ich bei 70 bis 80 % und bei der Spanne auf der Folie. Der neue Eintrag zu Zhu auf der Webseite enthielt denselben Fehler, er ist korrigiert.

**Vor Donnerstag**
- **Folien 3 und 4** bitte kurz in PowerPoint anschauen. Ich sehe sie nur in einer groben Nachzeichnung, Zeilenumbrüche können etwas anders fallen.
- **Datei neu öffnen:** Ich habe die Kopie neu geschrieben. Falls du darin schon selbst etwas geändert hattest, fehlt das jetzt. Sag es mir dann, und ich baue es ein.
- **Weitergeben:** Kopiere wie bisher den ganzen Ordner `projects/Akku_SoH_Schaetzung/Akku_SoH_Schaetzung/`, sonst öffnen die Links zu den PDFs nichts. Die Links zu den Anhängen brauchen Internet.

![How many cells to age: above what the papers say, below what Claude suggests](images/batteries_slide_4.png)

*How many cells to age: above what the papers say, below what Claude suggests*

---

### A new chat, some days later

**Jana**

> Hoi, ich bin's wieder wegen dem Projekt zur Restkapazität von E-Bike-Akkus, die fünf Paper mit Ladeende, Ruhespannung und Impedanz. Wir haben am Donnerstag entschieden, mit der Ruhespannung anzufangen, und das Team möchte an den Folien und der Seite noch drei Kleinigkeiten. Erstens heissen die Paper bei uns «Ladeende», «Teilladekurve» und «Ruhespannung» wie in der Vergleichstabelle, auf den anderen Folien und der Seite steht aber «PINN», «Domain adaptation» und «Relaxation voltage». Zweitens hat die Folie «Kurz beantwortet» zwei Stellen, über die wir gestolpert sind: «Beim Laden: die Spannung in 30 Minuten Ruhe nach dem Vollladen» (die Ruhe ist ja nicht beim Laden), und «0,0100 statt 0,0967 (SoH als Zahl bis 1)», das bitte in Prozent und mit dem Fehlermass wie daneben. Drittens kann die Folie «Themen» raus, die sagt bei fünf Papern nichts. Und wenn es geht, hätte ich gern nur noch eine Präsentation statt zwei.

---

**Claude**

Hoi, alle drei Punkte sind erledigt, und es gibt nur noch eine Präsentation. Sie hat jetzt 12 Folien und heisst weiterhin:

`projects/Akku_SoH_Schaetzung/Akku_SoH_Schaetzung/outputs/Akku_SoH_Schaetzung_mit_Vergleich.pptx`

**1. Namen.** Auf Folien, Seite und in der Arbeitsmappe heissen die Paper jetzt «Ladeende», «Teilladekurve» und «Ruhespannung». Auf den Detailfolien steht der gekürzte englische Titel dahinter, damit man das Paper wiederfindet. Die beiden Impedanz-Paper hiessen dort noch «XGBoost» und «GPR». Ich habe sie ebenfalls an die Vergleichstabelle angeglichen, sie heissen jetzt beide «Impedanz». «PINN» kommt nur noch in wörtlichen Zitaten und in der Adresse des Codes vor.

**2. «Kurz beantwortet».** Die zwei Antworten lauten neu, auf der Folie und auf der Seite:

> **Was muss man messen?** Je nach Methode die Spannung in 30 Minuten Ruhe nach dem Vollladen, die beim Laden zwischen 3,5 und 4,0 V geladene Menge oder Spannung und Strom am Ladeende (dazu die Zyklenzahl). Impedanz braucht Messtechnik, bei Jones für 57 Frequenzen.

> **Gilt es auch für andere Zellen?** Ruhespannung und Ladeende erst mit Anpassung: Ruhespannung auf NCM-Zellen 1,7 statt rund 3,4 % RMSE, Ladeende zwischen zwei Datensätzen ähnlicher Zellchemie 1,0 statt 9,7 % RMSE. Jones kam ohne Anpassung bei 35 °C auf 14,6 % Fehler (Median).

- **Umrechnung:** Beide Paper beziehen den Fehler auf die Nennkapazität. 0,0100 und 0,0967 sind also 1,0 und 9,7 %, mit derselben Bezugsgrösse wie bei der Ruhespannung.
- **Ergänzt:** «ähnlicher Zellchemie» steht neu dabei, weil 1,0 % eines der besten Datensatzpaare ist. Über alle Paare liegt das Ladeende nach der Anpassung bei 0,9 bis 3,4 % RMSE (Wang, Zhai et al. 2024, S. 8, Tabelle 4). Bei Jones steht neu «(Median)», weil das kein RMSE ist.
- **Unverändert:** In den Einzelaussagen zu diesem Paper auf der Seite und in der Arbeitsmappe steht weiterhin 0,0100 und 0,0967, so wie es das Paper druckt.

**3. «Themen» ist weg.** Der Hinweis, was man in den Tabellen anklicken kann, stand nur dort. Er steht jetzt unter der Tabelle «Arbeiten».

Die zweite Präsentation, `Akku_SoH_Schaetzung.pptx`, liegt nicht mehr in `outputs/`. Falls ihr den Ordner schon kopiert habt, löscht sie dort und ersetzt die anderen Dateien durch die neuen.

Die Seite habe ich im Browser angeschaut. Von den Folien habe ich nur eine vereinfachte Darstellung gesehen, weil ich hier kein PowerPoint habe. Blättere sie bitte vor dem Zeigen einmal durch.

Eine Frage noch: In der Vergleichstabelle steht «NMC», in «Kurz beantwortet» und auf der Detailfolie zur Ruhespannung aber «NCM» wie im Paper. Gemeint ist dasselbe. Soll ich überall «NMC» schreiben?

---

**Jana**

> Super, ich habe die Folien und die Seite angeschaut: die Namen stimmen überall, die zwei Sätze lesen sich jetzt sauber, und «Themen» ist weg. Ja, bitte überall «NMC», so sagen wir im Team. In den wörtlichen Zitaten soll es natürlich so bleiben, wie es im Paper steht.

---

**Claude**

Erledigt: In allen eigenen Texten auf den Folien, der Seite und in der Arbeitsmappe steht jetzt «NMC». Die Zahlen und Seitenangaben sind gleich geblieben.

«NCM» findest du nur noch in den wörtlichen Zitaten und im Filter und in der Legende. Dort steht «Nickel-Mangan-Kobalt, in den Papern auch NCM». Das habe ich stehen gelassen, damit man die Zitate versteht.

Neu erzeugt sind diese drei Dateien in `projects/Akku_SoH_Schaetzung/Akku_SoH_Schaetzung/outputs/`. Falls du sie schon verteilt hast, ersetze sie bitte:

- `Akku_SoH_Schaetzung_mit_Vergleich.pptx`
- `Akku_SoH_Schaetzung.html`
- `Akku_SoH_Schaetzung.xlsx`

Eure Namen für die Paper, «NMC» und die Entscheidung für die Ruhespannung sind im Projekt notiert. Spätere Änderungen gehen also von diesem Stand aus. Viel Erfolg mit den ersten Versuchen.
