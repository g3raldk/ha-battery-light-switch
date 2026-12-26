# Beispiel: Wachs-LED-Kerze

Eine Stumpenkerze aus weißem PLA, die aussieht wie eine schon etwas heruntergebrannte Wachskerze: ein ungleichmäßiger Rand mit Wachsnasen, eine gedruckte Flamme auf einer klaren LED und ein Körper, der von innen leuchtet und nach unten hin ausläuft. Darin steckt das Modul aus diesem Repository mit 3 × AA, die Kerze lässt sich also über Home Assistant schalten, dimmen und flackern.

<p align="center">
  <img src="images/candle-glow.png" height="420" alt="Lichtsimulation der Kerze im dunklen Raum">
  <a href="https://g3rk.eu/media/wax-candle-video-de.mp4"><img src="images/de/video-poster.jpg" height="420" alt="Video abspielen (0:47, ohne Ton)"></a>
</p>
<p align="center"><sub>Lichtsimulation im dunklen Raum, kein Foto. Video (47 s, ohne Ton): <a href="https://g3rk.eu/media/wax-candle-video-de.mp4">auf Deutsch ansehen</a> · <a href="https://g3rk.eu/media/wax-candle-video-en.mp4">watch in English</a></sub></p>

**Stand:** gebaut und in Betrieb, aus Home Assistant geschaltet, gedimmt und flackernd, mit Updates über Thread. Die Bilder sind Renderings und eine Lichtsimulation. English version: [README.md](README.md). Beide Anleitungen als PDF: [deutsch](wachskerze-anleitung.pdf), [englisch](wax-candle-guide.pdf).

| | |
| --- | --- |
| Maße | Ø 82 bis 86 mm, 152 mm hoch, Flamme bis 162 mm |
| Elektronik | Platine v7 mit XIAO nRF52840, Thread |
| Licht | LED 1 (5 mm, klar) in der Flamme, LED 2 (3 mm, diffus) für den Körper, beide warmweiß |
| Strom | 3 × AA, kein Schalter: die Kerze wird nur über Home Assistant geschaltet |
| Laufzeit | bei 3 Stunden am Tag mit Flackern 4 bis 5 Monate mit voller Helligkeit, 8 bis 11 Monate mit 50 % |

<p align="center">
  <img src="images/de/cutaway.png" width="720" alt="Die Kerze vorne aufgeschnitten, alle Teile beschriftet">
</p>

## 1 Teile

Zusätzlich zum Modul aus diesem Repository (bestückte Platine v7, XIAO nRF52840, 4-polige Schraubklemme für J1 und Drahtbrücke in R5, siehe [Required parts](../../README.md#required-parts) bzw. Kapitel 4 der [Anleitung](../../docs/de/battery-light-switch-anleitung.md)) braucht die Kerze nur diese Teile:

| Teil | Menge | Hinweis |
| --- | --- | --- |
| LED 5 mm, klar, warmweiß, 20° | 1 | die Flamme; Flussspannung rund 3,0 bis 3,4 V |
| LED 3 mm, diffus, warmweiß | 1 | beleuchtet den Körper |
| Widerstand 150 Ω, ¼ W | 1 | für LED 1 (5 mm) |
| Widerstand 390 Ω, ¼ W | 1 | für LED 2 (3 mm) |
| Batteriehalter 3 × AA mit Kabel | 1 | offen, 57 × 47 mm, mit Zellen 16,5 mm hoch, zwei gesenkte Löcher im Abstand von 32 mm |

Für den Zusammenbau außerdem:

- 2 Schrauben M3 × 16 (Einsatz an Hülle) und 1 Schraube M3 × 10 (sperrt die Platine). Selbstschneidende Schrauben für Kunststoff oder gewöhnliche Maschinenschrauben, beide schneiden ihr Gewinde in PLA selbst.
- 2 Senkkopfschrauben M3 × 8 mit Muttern für den Batteriehalter. Der Einsatz hat die passenden Löcher: 32 mm Abstand, quer zu den Zellen. Für einen Halter ohne Löcher dünnes doppelseitiges Klebeband mit höchstens 0,3 mm. Schaumklebeband ist zu dick, die Zellen würden dann am Bodendeckel anstehen.
- Dünne Litze (mit Isolierung höchstens 1,5 mm dick), Schrumpfschlauch, 2-Komponenten-Epoxid oder Heißkleber.
- Rund 330 g weißes PLA und rund 35 g schwarzes oder dunkles PLA.

## 2 3D-Druck

Jedes Teil gibt es in zwei Formen, beide schon in Druckposition:

- **[`3mf/`](3mf/): Projekte für Bambu Studio** mit allen Druckeinstellungen, erstellt für einen Bambu Lab A1 mit 0,4-mm-Düse und Bambu PLA Basic. Datei öffnen, eigenes Filament zuordnen, slicen, drucken. Die Projekte führen mehr Filamente auf, als ein Teil braucht, weil im Drucker mehrere geladen waren; verwendet wird nur das zugeordnete.
- **[`stl/`](stl/): die reinen Teile** für andere Drucker und Slicer. Die Einstellungen stehen in Abschnitt 2.1.

**Stützen überall auslassen:** Der Leuchtraum in der Hülle ist rundum geschlossen, Stützen darin bekämst du nicht mehr heraus.

| Datei (`.3mf` und `.stl`) | Menge | Inhalt | Farbe |
| --- | --- | --- | --- |
| `candle_insert` | 1 | Einsatz mit Turm, Deck und Schienen für die Platine | **schwarz** oder dunkel und deckend |
| `candle_light_sleeve_3x` | 1 | drei Leuchthülsen: weit, normal, eng | weiß |
| `candle_flame_tongues_thick_and_thin` | 1 | zwei Flammen: Wand 0,84 mm und 0,45 mm | weiß |
| `candle_lid_bayonet` | 1 | Bodendeckel mit Bajonettverschluss und Münzschlitz, rund 20 g | weiß |
| `candle_shell` | 1 | Hülle, rund 290 g, rund 18 Stunden | weiß |

- Die Hülle braucht 100 % Füllung, sonst zeichnet sich das Füllmuster beim Leuchten in der Wand ab. Mit 10 Wandlinien besteht die leuchtende Wand nur aus umlaufenden Linien.
- Die Wand wird nach unten dicker (1,35 bis 8,5 mm), damit das Licht gleichmäßig ausläuft. Unter dem Leuchtraum bleibt sie bis zum Einsatz rund 7 mm dick, damit das dunkle Innenleben bei Tageslicht nicht durchscheint. Ein weißer Einsatz würde Licht nach unten leiten, deshalb dunkel drucken.
- **Flammen:** Jede steht auf einer dünnen Scheibe, die sie auf dem Druckbett hält; ohne sie ist der schmale Fuß beim Drucken abgerissen. Also kein Brim. Nach dem Druck die Scheibe abbrechen, sie hängt an acht Stegen, die nur eine Schicht dick sind. Reste der Stege abschneiden und den Schlitz im Fuß von Fäden befreien.
- Beide Flammen passen auf dieselbe Leuchthülse: 0,84 mm Wand leuchtet gleichmäßiger, 0,45 mm hat die hellere Spitze. Zwei Wandlinien passen für beide, in die dünne Wand geht ohnehin nur eine Linie.
- Die drei Leuchthülsen sind am unteren Rand markiert: 1 Kerbe weit, 2 Kerben normal, 3 Kerben eng. Probiere sie ohne LED am Einsatz und nimm die, die sich mit kräftigem Druck aufschieben lässt und von selbst hält.
- Der Deckel klemmt wie ein flaches Gewinde: Zwei lange Haken laufen auf zwei lange Nasen in der Hülle auf. Kleine Abweichungen im Druck ändern nur, wie weit er sich dreht, zwischen rund 25° und 43°. Dreht er sich bis zum Anschlag, ohne zu klemmen, oder klemmt er viel früher, ist nur der Deckel neu zu drucken: `LID_GAP` in `source/model.py` ändern, 0,1 mm weniger schließt rund 2° früher.
- Zuerst Einsatz, Leuchthülse und Flammen drucken und Platine und Batteriehalter probeweise einsetzen. Passt etwas nicht, ist nur ein kleines Teil neu zu drucken und nicht die Hülle.

### 2.1 Druckeinstellungen

Das sind die Einstellungen der Projekte in `3mf/` (Bambu Studio 2.9). Alles, was hier nicht steht, bleibt wie im Ausgangsprofil. Andere Slicer haben dieselben Einstellungen unter ähnlichen Namen.

| Einstellung | Hülle | Flammen | Leuchthülse | Einsatz | Deckel |
| --- | --- | --- | --- | --- | --- |
| **Qualität:** Ausgangsprofil | 0.12mm High Quality @BBL A1 | 0.08mm High Quality @BBL A1 | 0.20mm Standard @BBL A1 | 0.20mm Standard @BBL A1 | 0.12mm High Quality @BBL A1 |
| Schichthöhe | 0,12 | 0,08 | 0,20 | 0,20 | 0,12 |
| Nahtposition | Hinten | Hinten | Ausgerichtet | Ausgerichtet | Ausgerichtet |
| Wandgenerator | Arachne | Arachne | Klassisch | Klassisch | Klassisch |
| Nur eine Wand auf den oberen Flächen | aus | aus | ein | ein | ein |
| Vermeiden von Wandüberquerungen | ein | ein | aus | aus | aus |
| **Stärke:** Wandlinien | 10 | 2 | 2 | 3 | 4 |
| Fülldichte | 100 % | 0 % | 0 % | 20 % | 40 % |
| Füllmuster | Geradlinig | – | – | Gitter | Gyroid |
| Überlappung Füllung/Wand | 100 % | 15 % | 15 % | 15 % | 15 % |
| **Geschwindigkeit (mm/s):** erste Schicht | 25 | 20 | 50 | 50 | 50 |
| Füllung der ersten Schicht | 50 | 20 | 50 | 105 | 105 |
| Außenwand | 50 | 30 | 50 | 200 | 60 |
| Innere Wand | 100 | 30 | 50 | 300 | 150 |
| Füllung | 100 | 30 | 50 | 270 | 180 |
| Innere massive Füllung | 100 | 30 | 50 | 250 | 180 |
| Oberfläche | 50 | 150 | 50 | 200 | 150 |
| Lückenfüllung | 50 | 30 | 50 | 250 | 230 |
| Beschleunigung, normales Drucken (mm/s²) | 4000 | 2000 | 6000 | 6000 | 4000 |
| Beschleunigung, Außenwand (mm/s²) | 2000 | 1000 | 5000 | 5000 | 2000 |
| **Sonstige:** Rand (Brim) | nur innen, 8 mm | keiner (Scheibe im Modell) | nur außen, 3 mm | automatisch | automatisch |
| Stützen | aus | aus | aus | aus | aus |

Die Schichthöhe von Leuchthülse und Flammen beibehalten, damit ist ihre Passung erprobt. X-Y-Kompensation und Elefantenfußkompensation nicht verändern, sonst stimmen die Passungen nicht mehr.

## 3 Verdrahtung

<p align="center">
  <img src="images/de/wiring.svg" width="720" alt="Verdrahtung: J1 der Platine, 150 Ohm für LED 1, 390 Ohm für LED 2, Batteriehalter 3 × AA">
</p>

| J1 | Ader |
| --- | --- |
| 1 BAT+ | rot vom Batteriehalter |
| 2 LIGHT+ | über 150 Ω an das lange Beinchen (+) von LED 1 und über 390 Ω an das lange Beinchen von LED 2 |
| 3 LIGHT− | kurze Beinchen (−) beider LEDs |
| 4 BAT− | schwarz vom Batteriehalter |

R5 auf der Platine ist eine Drahtbrücke, weil jede LED ihren eigenen Widerstand hat. Mit frischen Zellen (4,8 V) fließen 12 mA durch LED 1 und rund 5 mA durch LED 2, ohne Flackern bei 100 %. Die 390 Ω sind an der fertigen Kerze im Dunkeln bei 50 % Helligkeit gewählt: Mit 150 Ω ist der Körper neben der Flamme zu hell, mit 680 Ω leuchtet er kaum noch. Das lange Beinchen einer LED ist plus. Ist es schon gekürzt, erkennst du minus an der abgeflachten Seite des Kragens.

## 4 Firmware

Die Kerze läuft mit der normalen Firmware aus diesem Repository und einer eigenen Gerätedatei, [`wax-led-candle.yaml`](wax-led-candle.yaml). Gegenüber `lantern-balcony.yaml` schaltet sie Dimmen und Effekte ab dem ersten Start ein und startet mit dem Effekt „Kerze normal“, weil nackte LEDs am Modul hängen. Erledige diesen Abschnitt vor dem Zusammenbauen, solange die USB-Buchse des XIAO frei liegt.

1. Wie in Kapitel 8 der [Anleitung](../../docs/de/battery-light-switch-anleitung.md) vorgehen, Schritte 1 bis 5, aber statt `lantern-balcony.yaml` die Datei `wax-led-candle.yaml` nach `/config/esphome/` kopieren. Darin `device_name`, `friendly_name` und `language` (`"de"` für deutsche Entitätsnamen) setzen, `cells` bleibt 3.
2. **Die Kerze hat keinen Schalter: vor dem Anstecken von USB alle Zellen aus dem Halter nehmen.** Dann wie in den Schritten 6 und 7 der Anleitung flashen.
3. Den XIAO am USB lassen. Er tritt dem Thread-Netz bei, und Home Assistant zeigt die Kerze als neues ESPHome-Gerät. Hinzufügen, dann USB abziehen.

Nach diesem ersten Flashen per USB gehen alle weiteren Updates über Thread, bei geschlossener Kerze: im Device Builder „Installieren“ → „Drahtlos“ (siehe [Updates over Thread](../../README.md#updates-over-thread-ota)). An dieser Kerze hat das Hochladen rund 4 Minuten gedauert, der Neustart rund 40 Sekunden. Danach ist die Kerze wieder wie vorher: aus bleibt aus, an kommt mit derselben Helligkeit und demselben Effekt zurück.

| Entität | Aufgabe |
| --- | --- |
| Licht (Name des Geräts) | Ein, Aus, Helligkeit und Effekte; die Helligkeit folgt dem Auge, 50 % wirken etwa halb so hell |
| Batterie | Batteriestand in Prozent, stündlich; ohne Zellen ohne Aussage |
| Dimmen und Effekte | ab Werk ein, für diese Kerze so lassen |
| Effekt beim Einschalten | ab Werk „Wie zuletzt“: Die Kerze startet mit dem zuletzt gewählten Effekt, beim ersten Mal mit „Kerze normal“ |
| Nach dem Einschalten | „Ein“: die Kerze geht nach dem Batteriewechsel von selbst an (nach einem Update nicht) |
| fünf Regler „Flackern-…“ | wirken nur beim Effekt „meine Einstellungen:“ |

| Problem | Abhilfe |
| --- | --- |
| „Validate“ findet eine Datei nicht | Der Ordner muss genau `battery_light_switch` heißen und direkt in `/config/esphome/` liegen |
| Home Assistant findet die Kerze nicht | einige Minuten warten; `openthread_tlv` vollständig und vom bevorzugten Netzwerk? |
| Die Kerze bleibt nach mehreren Fehlstarts nicht verfügbar | ESPHome läuft im Notbetrieb (safe mode), nur mit Thread und Updates: einmal die Reset-Taste des XIAO drücken oder 5 Minuten warten |
| „Nach dem Einschalten“ steht nach dem Batteriewechsel auf „Ein“ statt „Wie zuletzt“ | Home Assistant hat länger als „Rückfall nach“ für die Verbindung gebraucht: dort eine längere Zeit einstellen und wieder „Wie zuletzt“ wählen |
| In Home Assistant ein, aber eine LED bleibt dunkel | LED verpolt: Das lange Beinchen gehört über den Widerstand an J1 Pin 2 |

## 5 Zusammenbau

<p align="center">
  <img src="images/de/exploded.png" width="480" alt="Alle Teile der Kerze, auseinandergezogen">
</p>

<p align="center">
  <img src="images/de/insert.png" width="720" alt="Einsatz von vorne und hinten, mit Platine, LEDs und Widerständen">
</p>

1. **Gewinde vorschneiden:** jede Schraube einmal leer eindrehen und wieder herausnehmen (M3 × 10 in die Schiene, 2 × M3 × 16 in die Hülle).
2. **LED 2 (3 mm)** von oben in die zwei Löcher in der Mitte des Turms stecken. Das lange Beinchen kommt auf die Seite der USB-Buchse.
3. **LED 1 (5 mm):** Beinchen auf rund 8 mm kürzen, vorher das lange markieren. An jedes eine dünne Litze löten und mit Schrumpfschlauch isolieren. Beide Litzen von oben durch die **Leuchthülse** ziehen, bis die LED mit dem Kragen gerade auf der Spitze sitzt. Die LED kurz testen, dann einkleben: 2-Komponenten-Epoxid oder wenig Heißkleber in das Loch rund um die Beinchen. Außen an der Spitze darf kein Kleber sein, dort klemmt die Flamme. Sekundenkleber kann die klare Linse weiß anlaufen lassen.
4. **Leuchthülse aufstecken:** die zwei Litzen in die Rillen am Turm legen und die Hülse mit leichtem Drehen bis zum Absatz aufschieben, dabei am breiten unteren Teil anfassen. Dann vorne am Turm löten: in die Ader des langen Beinchens von LED 1 150 Ω, in die von LED 2 390 Ω, in die kurzen keinen Widerstand. Alles isolieren.

<p align="center">
  <img src="images/de/sleeve.png" width="720" alt="Leuchthülse mit LED 1 über LED 2">
</p>

5. **Batteriehalter** mit der Öffnung nach unten an das Deck halten, Kabel durch das Loch gegenüber der USB-Seite führen. Mit 2 × M3 × 8 Senkkopf von unten und Muttern über dem Deck verschrauben; die Köpfe müssen im Halter bündig sitzen. Das vor der Platine erledigen, danach ist eine Mutter schwer erreichbar.
6. **Platine:** Lötspitzen auf der Rückseite kürzer als 3 mm abschneiden (Platz sind 3,4 mm). Platine von oben in die Schienen schieben, Klemme oben, USB-Buchse seitlich. Die Schienen nehmen Platinen bis 21,5 mm Breite und 1,9 mm Dicke. M3 × 10 eindrehen, sie sperrt die Platine.
7. **Adern** in J1 klemmen (Abschnitt 3).
8. **Probelauf ohne Hülle:** Zellen einlegen. Beide LEDs müssen flackern und sich in Home Assistant schalten lassen. Zellen wieder herausnehmen.
9. **Hülle** von oben über den Einsatz schieben, der Trichter führt LED 1 durch die Öffnung im Wachsboden. Der Einsatz geht mit 0,8 mm Spiel hinein und lässt sich drehen; eine kleine Kerbe an der Unterseite der beiden langen Nasen in der Hülle zeigt, wo die zwei Schraubenlöcher im Deck hingehören. Dann 2 × M3 × 16 von unten eindrehen, nur bis der Einsatz fest sitzt.
10. **Flamme** zuletzt von oben über LED 1 stecken und hinunterdrücken, bis sie am Wachsboden aufliegt. Zwei Rippen in ihrem Fuß klemmen auf der Spitze der Leuchthülse, durch den Schlitz gibt der Fuß etwas nach. Zum Abnehmen gerade nach oben ziehen.

<p align="center">
  <img src="images/de/fits.png" width="520" alt="Schnitt durch Leuchthülse und Flamme">
</p>

11. **Zellen** einlegen und den Bodendeckel in die Hülle setzen, seine zwei Haken neben den Längsseiten des Batteriehalters. Er passt in zwei Stellungen, um eine halbe Drehung versetzt. Mit einer Münze rund 35° in Pfeilrichtung drehen (von unten gesehen im Uhrzeigersinn), bis er klemmt. Zum Öffnen in die andere Richtung drehen. Der geschlossene Deckel sitzt in der Hülle, die Kerze steht auf dem Rand der Hülle.

<p align="center">
  <img src="images/de/bottom.png" width="720" alt="Unterseite mit und ohne Bodendeckel">
</p>

## 6 Laufzeit

Gerechnet aus den LED-Strömen, für Alkaline-Zellen mit 2.500 mAh, den Effekt „Kerze normal“ und 1 bis 2 mA für den XIAO bei eingeschaltetem Licht.

| Helligkeit | 3 Stunden am Tag | 5 Stunden am Tag |
| --- | --- | --- |
| 100 % | 4 bis 5 Monate | rund 3 Monate |
| 50 % | 8 bis 11 Monate | 5 bis 7 Monate |

## Dateien

```
examples/wax-candle/
├── README.md, README.de.md    diese Anleitung englisch und deutsch
├── *.pdf                      dieselbe als PDF
├── wax-led-candle.yaml        Gerätedatei, kommt neben battery_light_switch/
├── 3mf/                       Druckteile als Projekte für Bambu Studio
├── stl/                       dieselben Teile als reine STL
├── images/                    Bilder der Anleitung, die deutschen in images/de/
└── source/                    Skripte für die Druckteile und die PDFs
```

Die Teile entstehen aus `source/model.py` (mit `wax.py` für die Wachsoberfläche und `flame.py` für die Flamme): `python3 model.py` in `source/` schreibt alle fünf STL-Dateien nach `source/stl/`. Dafür braucht es numpy, scipy, scikit-image, trimesh und manifold3d. Die Bilder sind Renderings dieser Teile, die Lichtsimulation rechnet mit üblichen Werten für weißes PLA.

Für die Kerze gelten dieselben Lizenzen wie für das übrige Repository: die Gerätedatei unter MIT, Druckteile, ihre Skripte, Anleitung und Bilder unter CC BY-NC-SA 4.0.
