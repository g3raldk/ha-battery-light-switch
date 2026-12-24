# HA Battery Light Switch

*Stand 24. Dezember 2026 · Platine v7 · ESPHome 2026.12 · läuft in der Wachs-LED-Kerze an 3 × AA, mit Updates über Thread*

Ein kleines Thread-Schaltmodul für batteriebetriebene Leuchten in Home Assistant (HA): zum Nachrüsten gekaufter Leuchten oder als Steuerung eigener LED-Projekte. Es schaltet die Leuchte, dimmt nackte LEDs, lässt sie wie eine Kerze flackern und meldet den Batteriestand. Im Ruhezustand braucht das Modul so wenig Strom, dass es allein jahrelang an zwei AA-Zellen liefe.

## 1 Funktionsprinzip

- Ein Seeed Studio XIAO nRF52840 mit ESPHome arbeitet als Thread-Endgerät (MTD, Minimal Thread Device) im Netz deines OpenThread Border Routers (OTBR). Er schläft fast immer und fragt zweimal je Sekunde nach, ob ein Befehl wartet.
- HA bindet ihn wie jedes ESPHome-Gerät über die ESPHome-Integration ein. Es ist kein Matter-Gerät und braucht kein Anlernen: Der Datensatz des Thread-Netzes steckt in der Firmware.
- Ein N-Kanal-MOSFET (Metal-Oxide-Semiconductor Field-Effect Transistor) schaltet die Minusleitung der Leuchte, auf Wunsch gedimmt und mit Kerzenflackern.
- Das Modul hängt an den Batterien der Leuchte. Ein LDO-Spannungsregler (Low Dropout) auf der Platine macht daraus 3,3 V für den XIAO, ein Spannungsteiler misst die Batteriespannung. Der Batteriestand zeigt damit ehrlich, wann die Leuchte dunkel wird.
- Eine Platine und eine Firmware für 2, 3 und 4 Zellen: kein Draht, keine Brücke. Die Zellenzahl steht als `cells` in der Gerätedatei und wirkt nur auf die Prozentanzeige.
- Das Modul sitzt über die Klemme J1 zwischen Batteriefach und Leuchte. Der Schalter S2 der Leuchte bleibt der Hauptschalter für Leuchte und Modul.
- JLCPCB fertigt die Platine und lötet alle SMD-Teile (Surface-Mounted Device). Selbst gelötet werden nur der XIAO auf Stiftleisten, J1 und R5.

| Zellen | Batterien | Spannung | 0 % / 100 % |
| --- | --- | --- | --- |
| 2 | 2 × AA oder 2 × LR14 (Baby) | 2,2–3,2 V | 2,2 V / 3,0 V |
| 3 | 3 × AA | 3,3–4,8 V | 3,3 V / 4,5 V |
| 4 | 4 × AA | 4,4–6,4 V | 4,4 V / 6,0 V |

**Beispiel:** eine Wachs-LED-Kerze aus PLA mit zwei nackten LEDs und dem Modul an 3 × AA. STL-Dateien, Gerätedatei und eine eigene Anleitung in Deutsch und Englisch liegen im Repository unter `examples/wax-candle/`.

> **Zum Flashen immer zuerst die Batterien aus dem Batteriefach nehmen. USB nie anstecken, solange Batterien in der Leuchte sind.** Sonst fließt bei 2 Zellen Strom vom USB über den Regler zurück in die Alkaline-Zellen, und die können dabei auslaufen. S2 auf AUS trennt das Modul zwar auch, beim Schalter kann man sich aber irren.

## 2 Voraussetzungen und Hinweise

### Voraussetzungen

- ESPHome mit OpenThread auf nRF52 als App ESPHome Device Builder in HA (übersetzt mit 2026.11.2, 2026.12.1 und 2026.12.2).
- Ein Thread-Netz mit OpenThread Border Router in HA und IPv6 zwischen HA und dem Thread-Netz. Das Modul meldet sich beim Border Router an, HA findet es darüber im Heimnetz.
- Die Zusatzkomponente `nrf52_low_power` (Version v0.4.1-nrf52) lädt ESPHome beim Bauen selbst von GitHub.
- Ein originaler Seeed Studio XIAO nRF52840 (nicht die Variante Sense) mit dem Adafruit-UF2-Bootloader, so wie er ausgeliefert wird. Die YAML-Einstellung `board: xiao_ble` setzt dessen Pinbelegung voraus.
- Lötkolben, Flussmittel, Multimeter. SMD-Löten ist nicht nötig.

### Hinweise

- S2 bleibt der Hauptschalter. Steht er auf AUS, ist das Modul in HA nicht verfügbar. Das ist gewollt, etwa zur Lagerung außerhalb der Saison. Mit „Nach dem Einschalten: Ein“ (Vorgabe) schaltet S2 die Leuchte auch ohne HA ein.
- Ohne Modul bleibt die Leuchte dunkel. Wer sie auch ohne Modul betreiben will, verbindet Ader 1 mit 2 und Ader 3 mit 4.
- Hat das Batteriefach eine Elektronik (Timer, Blinkmodi), J1 zwischen S2 und dieser Elektronik einsetzen. Die Zuleitung zu den LEDs kann dann getaktet oder umgepolt sein.
- Bei 2 Zellen liegt die Batteriespannung unter 3,3 V. Der Regler reicht sie dann fast ohne Verlust an den XIAO weiter, der nRF52840 arbeitet ab 1,7 V.
- Das erste Flashen geht per USB, spätere Updates über Thread (siehe Häufige Fragen). Die USB-Buchse des XIAO beim Einbau trotzdem zugänglich lassen: Ein neues Thread-Netz oder ein Update, nach dem das Modul nicht mehr erreichbar ist, braucht USB.
- Der Eingang des Reglers verträgt bis 12 V. 4 Lithium-Zellen (bis 7,2 V) gehen also auch; die Batterieanzeige ist auf Alkaline-Zellen eingestellt.
- Im Batteriebetrieb kein `logger` aktivieren. Zur Inbetriebnahme am USB die auskommentierten Zeilen für `nrf52_low_power` (`disable_usb_uart: false`) und `logger` am Ende der Gerätedatei aktivieren, danach wieder auskommentieren.
- `reboot_timeout: 0s` verhindert, dass das Modul neu startet, wenn HA länger weg ist (Update, Neustart). Sonst würde es nach 15 Minuten neu starten und dabei das Licht ausschalten.

### Ruhestrom und Laufzeit

- Das Modul fragt alle 500 ms beim Thread-Router nach, die Hauptschleife läuft bei ausgeschalteter Leuchte alle 100 ms: gerechnet 50 bis 60 µA. Zwei Alkaline-Zellen AA haben bei so kleinem Strom rund 2.500 mAh: 2.500 mAh / 0,055 mA ≈ 45.000 Stunden, also **rund 5 Jahre** für das Modul allein.
- Mit 3 oder 4 Zellen dauert es gleich lang: Die Zellen liegen in Reihe, und der Linearregler zieht aus allen denselben Strom.
- Eingeschaltet brauchen die LEDs ein Vielfaches: Eine Lichterkette mit 20 mA verbraucht in 10 Sekunden so viel wie das Modul in einer Stunde.
- **Sparvariante, rund 9 Jahre:** Mit `poll_period: 1s` und `idle_loop_ms: "1000"` in der Gerätedatei (dort vorbereitet) dauert Einschalten bis zu 2 s und Ausschalten bis zu 1 s. Ein vergleichbarer Aufbau mit nRF52840 und Thread hat mit diesen Werten 29 µA gemessen; Regler und Messteiler dieser Platine geben laut Datenblättern rund 3 bis 4 µA dazu, also gerechnet 30 bis 35 µA. Das sind rechnerisch 2.500 mAh / 0,032 mA ≈ 78.000 Stunden, rund 9 Jahre. Alkaline-Zellen altern in dieser Zeit selbst, die Grenze setzen dann eher die Batterien.
- Den Ruhestrom des eigenen Moduls misst ein Multimeter im µA-Bereich in Serie zur Batterie.

## 3 Die Platine

Platine „Battery Light Switch v7“, 29,5 × 21,2 mm, 2 Lagen. Der XIAO steckt auf Stiftleisten, darunter sitzen alle SMD-Teile: Regler U2 mit C2 und C3, Messteiler R3, R4 und C4 an D1, MOSFET Q1 mit dem Gate-Widerstand R6 an D0. Rechts die Klemme J1 und R5 in der Leitung LIGHT+. Die Unterseite ist eine Massefläche, unter dem Antennenende des XIAO ist kein Kupfer. Oben über J1 steht die Belegung und bleibt mit eingelöteter Klemme lesbar.

![Schaltplan der Platine v7. Alle Masse-Symbole sind GND.](schaltplan.png)

![Unterseite der Platine, von unten gesehen: Belegung von J1 und Hinweis zu R5](../../carrier/images/board-bottom.png)

## 4 Bauteile

### Von Hand gelötete Bauteile, je Modul

| Pos. | Bauteil | Typ | Stück | Hinweis |
| --- | --- | --- | --- | --- |
| – | Platine Battery Light Switch v7 | 29,5 × 21,2 mm, 2 Lagen, SMD-Teile von JLCPCB bestückt | 1 | Bestellung siehe Abschnitt 7. |
| U1 | Mikrocontroller | Seeed Studio XIAO nRF52840 (102010448) | 1 | Nur das Original von Seeed, nicht Sense. Gibt es auch mit bereits angelöteten Stiftleisten. |
| – | Stiftleisten für U1 | 7-polig, Raster 2,54 mm | 2 | Liegen dem XIAO meist bei. Die Kunststoffleiste muss rund 2,5 mm hoch sein, darunter sitzen die SMD-Teile. |
| J1 | Schraubklemme 4-polig oder JST-XH-Stiftleiste 4-polig, gerade | Schraubklemme Raster 2,54 mm (Flachstifte 0,8 × 0,5 mm) oder XH Raster 2,50 mm | 1 | Der Footprint nimmt beide auf. Schraubklemme: Adern direkt festklemmen, gut zum Nachrüsten. XH: Die Leuchte bekommt den passenden Stecker, das Modul lässt sich abziehen, gut für eigene Projekte. |
| R5 | Drahtbrücke oder Widerstand | bedrahtet, liegend, Raster 10,16 mm | 1 | Im Normalfall eine Drahtbrücke (ein abgeschnittenes Widerstandsbein genügt). Vorwiderstand nur für nackte LEDs, siehe Abschnitt 6. |

### Von JLCPCB bestückt

| Pos. | Bauteil | Typ | Gehäuse | LCSC | Hinweis |
| --- | --- | --- | --- | --- | --- |
| Q1 | MOSFET N-Kanal | IRLML6244TRPBF | SOT-23 | C143946 | Schaltet die Minusleitung der Leuchte, Gate an D0. Extended-Teil. |
| U2 | Spannungsregler 3,3 V | HT7333-A (UMW) | SOT-89-3 | C347191 | Eingang bis 12 V, Ruhestrom laut Datenblatt 2 bis 3 µA. Versorgt den XIAO an 3V3. Extended-Teil. |
| C2, C3 | Kondensator 10 µF | 25 V, X5R | 0805 | C15850 | Eingang und Ausgang von U2. |
| R3 | Widerstand 2 MΩ | 1 % | 0603 | C22976 | Oberer Teil des Messteilers an D1. |
| R4 | Widerstand 1 MΩ | 1 % | 0603 | C22935 | Unterer Teil des Messteilers. |
| C4 | Kondensator 100 nF | 50 V, X7R | 0603 | C14663 | Parallel zu R4, liefert der Messung die Ladung am hochohmigen Teiler. |
| R6 | Widerstand 1 MΩ | 1 % | 0603 | C22935 | Hält das Gate von Q1 auf LOW, solange der XIAO startet: Die Leuchte blitzt beim Einschalten nicht auf. |

## 5 Bestückung und Anschluss

![Platine v7 bestücken und anschließen, für 2, 3 oder 4 Zellen](anschluss.png)

1. **XIAO:** die beiden Stiftleisten in die Platine stecken und den XIAO aufsetzen, die USB-Buchse zum Aufdruck „USB“. Die Kunststoffleisten halten den XIAO rund 2,5 mm über den SMD-Teilen. Alle 14 Pins oben am XIAO und unten an der Platine löten (beim XIAO mit angelöteten Stiftleisten nur unten). Überstehende Pins unten kürzen.
2. **R5:** eine Drahtbrücke, wenn die Leuchte ihre Elektronik oder ihre Vorwiderstände behält (Normalfall). Ein Vorwiderstand statt der Brücke, wenn nackte LEDs ohne eigenen Widerstand an J1 hängen (Abschnitt 6). Ohne R5 bleibt die Leuchte dunkel.
3. **J1** zuletzt einlöten: die Schraubklemme mit den Kabeleinführungen nach rechts zu R5 (Aufdruck „Wires >“), zur XIAO-Seite bleibt kein Platz für Kabel. Oder eine gerade JST-XH-Stiftleiste. Pin 1 liegt oben zum USB-Ende (unten das eckige Lötauge). Belegung: 1 BAT+ (S2), 2 LIGHT+, 3 LIGHT−, 4 BAT−.
4. **Prüfen:** Zwischen J1 Pin 1 und Pin 4 darf kein Kurzschluss sein. Im Ohm-Bereich steigt der Wert wegen der Kondensatoren langsam an, das ist in Ordnung. Erster Test mit Netzteil oder Batterie an J1 Pin 1 (+) und Pin 4 (−), USB nicht angesteckt: Am Pin 3V3 des XIAO liegen rund 3,3 V, bei 2 Zellen knapp die Batteriespannung.
5. **In der Leuchte** die Zuleitung zu den LEDs nach S2 auftrennen, beide Adern. Dann vier Adern in J1 klemmen: 1 von S2 (Batterie + nach dem Schalter), 2 zur Leuchte +, 3 zur Leuchte −, 4 vom Minus der letzten Zelle. Im eigenen Projekt: Batteriefach an 1 und 4, LEDs an 2 und 3.
6. **S2** bleibt der Hauptschalter. Auf AUS sind Modul und Leuchte stromlos, auf EIN schaltet das Modul die Leuchte mit „Nach dem Einschalten: Ein“ sofort ein, auch ohne HA.

Die Platine nicht auf Metall montieren, sonst leidet die Funkverbindung.

## 6 Vorwiderstand R5

R5 sitzt in der Leitung LIGHT+ (J1 Pin 1 nach Pin 2). **Drahtbrücke im Normalfall:** Eine gekaufte Leuchte behält ihre Elektronik oder ihre Vorwiderstände, viele Lichterketten haben den Widerstand im Batteriefach. **Vorwiderstand** nur, wenn nackte LEDs ohne Widerstand an J1 hängen, etwa im eigenen Projekt oder nach Ausbau der Originalelektronik. Ohne Brücke und ohne Widerstand bleibt die Leuchte dunkel.

**Rechnung:** R5 = (Batteriespannung − LED-Spannung) / Strom. Mit der Spannung frischer Zellen rechnen (1,5 V je Zelle), mit der typischen LED-Spannung und dem gewünschten Strom; dann auf den nächsten Normwert aufrunden (E12: 10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82, ×10, ×100), das gibt etwas weniger Strom. Leistung P = Strom² × R5. Alle Beispiele bleiben unter 0,1 W, ein gewöhnlicher Widerstand mit 1/4 W (Raster 10,16 mm) passt. Der MOSFET kostet keine nennenswerte Spannung, Dimmen und Kerzeneffekt ändern den Wert nicht.

| LED-Farbe | LED-Spannung | Strom je LED |
| --- | --- | --- |
| rot | 1,8–2,1 V, gerechnet mit 2,0 V | 3- oder 5-mm-LEDs: 5–10 mA reichen für Deko (höchstens 20 mA) |
| gelb, orange, amber | 2,0–2,2 V, gerechnet mit 2,1 V | wie oben |
| grün, blau, weiß, warmweiß | 2,8–3,3 V, gerechnet mit 3,0 V | wie oben; Mikro-LEDs an Drahtlichterketten 1–5 mA je LED |

**Kombinationen:** LEDs **in Reihe** addieren ihre Spannungen und teilen sich einen Strom; die Batterie muss deutlich darüber bleiben, sonst werden sie lange vor leeren Batterien dunkel. LEDs **parallel** teilen sich die Spannung und addieren ihre Ströme; ein gemeinsamer R5 nur für LEDs gleichen Typs, sonst jede LED mit eigenem Widerstand und R5 als Brücke. **Parallele Reihenstränge** verbinden beides.

| Batterien | LEDs | Schaltung | LED-Spannung | Strom | R5 = (Batterie − LED) / Strom | Wahl | Leistung |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 × AA, 3,0 V | 1 rot | einzeln | 2,0 V | 10 mA | (3,0 − 2,0) / 0,010 = 100 Ω | 100 Ω | 0,01 W |
| 2 × AA, 3,0 V | 1 warmweiß | einzeln | 3,0 V | – | keine Spannung übrig | Brücke | – |
| 3 × AA, 4,5 V | 1 warmweiß | einzeln | 3,0 V | 10 mA | (4,5 − 3,0) / 0,010 = 150 Ω | 150 Ω | 0,02 W |
| 3 × AA, 4,5 V | 3 warmweiß | parallel | 3,0 V | 3 × 10 = 30 mA | (4,5 − 3,0) / 0,030 = 50 Ω | 56 Ω | 0,04 W |
| 3 × AA, 4,5 V | Drahtlichterkette, 20 Mikro-LEDs | parallel | 3,0 V | 20 × 3 = 60 mA | (4,5 − 3,0) / 0,060 = 25 Ω | 27 Ω | 0,08 W |
| 3 × AA, 4,5 V | 2 rot | in Reihe | 2 × 2,0 = 4,0 V | 10 mA | (4,5 − 4,0) / 0,010 = 50 Ω | 56 Ω | < 0,01 W |
| 4 × AA, 6,0 V | 1 warmweiß | einzeln | 3,0 V | 15 mA | (6,0 − 3,0) / 0,015 = 200 Ω | 220 Ω | 0,04 W |
| 4 × AA, 6,0 V | 1 rot | einzeln | 2,0 V | 10 mA | (6,0 − 2,0) / 0,010 = 400 Ω | 470 Ω | 0,03 W |
| 4 × AA, 6,0 V | 2 rot | in Reihe | 4,0 V | 10 mA | (6,0 − 4,0) / 0,010 = 200 Ω | 220 Ω | 0,02 W |
| 4 × AA, 6,0 V | 2 Stränge zu je 2 rot | in Reihe, 2 parallel | 4,0 V | 2 × 10 = 20 mA | (6,0 − 4,0) / 0,020 = 100 Ω | 100 Ω | 0,04 W |

Zu den Beispielen: Weiße LEDs an 2 Zellen laufen über die Brücke, mit frischen Zellen hell, aber bald dunkler; für Weiß oder Blau sind 3 Zellen die bessere Wahl. 2 rote LEDs in Reihe an 3 Zellen haben nur 0,5 V Luft und werden früh dunkler. Allgemein sinkt der Strom mit leerer werdenden Batterien; je mehr Spannung am Widerstand übrig bleibt, desto gleichmäßiger die Helligkeit.

## 7 Bestellung der Platine

Fertigungsdaten im Ordner `carrier/` des Repositorys: `battery-light-switch-v7-gerber.zip` (Gerber und Bohrdaten), `battery-light-switch-v7-BOM.csv` (Stückliste), `battery-light-switch-v7-CPL.csv` (Bestückungsliste) und das KiCad-Projekt in `carrier/kicad/` (ab KiCad 7).

1. Auf jlcpcb.com die Datei `battery-light-switch-v7-gerber.zip` hochladen. Einstellungen: FR-4, 2 Lagen, 1,6 mm, 5 Platinen (oder mehr), Oberfläche „LeadFree HASL“.
2. „Mark on PCB“: „Remove Mark“ lassen (vorgewählt). JLCPCB druckt keine Bestellnummer mehr auf, die Platine hat keinen Platzhalter „JLCJLCJLCJLC“. Die übrigen Einstellungen bleiben, wie vorgewählt.
3. „PCB Assembly“ einschalten: PCBA Type „Economic“, Assembly Side „Top Side“, PCBA Qty wie die Zahl der Platinen.
4. „Tooling holes“: „Added by JLCPCB“. In der Vorschau prüfen, dass keines ein Lötauge trifft. „Confirm Parts Placement“: „Yes“, JLCPCB schickt die Platzierung vor der Fertigung zur Freigabe.
5. Rechts „NEXT“, die Platinenansicht prüfen, wieder „NEXT“. Auf der folgenden Seite `battery-light-switch-v7-BOM.csv` und `battery-light-switch-v7-CPL.csv` hochladen, dann „Process BOM & CPL“. JLCPCB zeigt sechs Zeilen mit acht Teilen, alle mit LCSC-Nummer; U2 und Q1 sind Extended-Teile. Bei Q1 und U2 rechnet JLCPCB ein paar Stück Reserve dazu, das ist normal.
6. In der Platzierungsvorschau die Drehung prüfen. **Q1:** der einzelne Anschluss (Drain) oben zum USB-Ende, die beiden anderen unten. **U2:** die breite Lasche oben zum USB-Ende, die drei Beine unten, Pin 1 (GND) links. Sitzt ein Teil verdreht, dort um 180° drehen. Kondensatoren und Widerstände sind beliebig herum richtig.
7. Bei „Product Description“ eine passende Beschreibung wählen, „Save to Cart“, beim Bezahlen den Versand wählen.
8. Nach der Bestellung die Platzierung in der DFM-Analyse (Prüfung auf Fertigbarkeit) unter „Order History“ bestätigen, sonst wartet die Fertigung.

**Kosten** (Stand Dezember 2026, Beispiel 5 Platinen nach Österreich, Preise ohne Steuer):

| Posten | Preis |
| --- | --- |
| 5 Platinen | 4,71 € |
| Bestückung aller SMD-Teile auf 5 Platinen, Teile inklusive | 17,94 € |
| Versand „Global Standard Direct Line“, 10 bis 12 Werktage | 1,50 $ (Aktionspreis, sonst 6,29 $) |
| Einfuhrumsatzsteuer (20 % in Österreich), hebt JLCPCB beim Bezahlen ein | rund 5 € |
| EU-Pauschalzoll seit 1. Juli 2026, beim Import an den Zusteller | 3 € je Warenposition |
| EU-Bearbeitungsgebühr | rund 2 € |
| **Zusammen** | **rund 35 €, also rund 7 € je bestückter Platine** |

Mit Expressversand (DHL rund 23 $) und der Auslagengebühr des Zustellers eher 12 bis 14 € je Platine. Dazu je Leuchte der XIAO nRF52840 (rund 10 bis 15 €) und eine Klemme oder XH-Stiftleiste (unter 1 €).

## 8 Firmware: Zugangsdaten, Installation und Einbindung

### Zugangsdaten in secrets.yaml

- `openthread_tlv`: der aktive Datensatz deines Thread-Netzes als Hex-Zeichenkette. In HA unter Einstellungen → Geräte & Dienste → Thread beim bevorzugten Netzwerk die Netzwerkinformationen öffnen. Er enthält unter anderem Netzwerkname, PAN-ID, Kanal und Netzwerkschlüssel, gehört also nur in `secrets.yaml`. Die fertige `.uf2`-Datei enthält ihn ebenfalls und gehört deshalb nicht weitergegeben.
- `api_encryption_key`: 32 Byte als Base64, zum Beispiel mit `openssl rand -base64 32`. Das ist der einzige „Code“, den HA beim Einbinden abfragt. Alle Leuchten können ihn teilen.

### Erstellung, Installation und Einbindung

1. Im ESPHome Device Builder oben rechts „Secrets“ öffnen und `openthread_tlv` und `api_encryption_key` ergänzen (Vorlage: `firmware/secrets.example.yaml`).
2. Einmalig den Ordner `battery_light_switch/` mit `base.yaml`, `candle.h`, `names_de.yaml`, `names_en.yaml` und dem Unterordner `components/xiao_ota_fix/` in den ESPHome-Ordner kopieren, zum Beispiel mit dem File Editor, der Samba-Freigabe oder Studio Code Server nach `/config/esphome/battery_light_switch/`. Den Unterordner kann der Device Builder selbst nicht anlegen. Dateien in Unterordnern zeigt er nicht als Geräte an.
3. Die Gerätedatei `lantern-balcony.yaml` je Leuchte kopieren, nach der Leuchte benennen und in den ESPHome-Ordner legen, zum Beispiel `laterne-balkon.yaml`. Darin setzen: `language: "de"` (Entitätsnamen „Batterie“, „Batteriespannung“ usw.), `device_name` (Hostname, klein mit Bindestrichen, zum Beispiel `laterne-balkon`), `friendly_name` (Name in HA, zum Beispiel „Laterne Balkon“) und `cells` (Zahl der Batterien der Leuchte). Nach dem Namen richten sich die Entitäts-IDs: `light.laterne_balkon`, `sensor.laterne_balkon_batterie` usw. Wer die Sprache später umstellt, bekommt in HA neue Entitäten.
4. Den Device Builder im Browser neu laden: Die Leuchte erscheint als neues Gerät, offline, bis das Modul läuft. Im Menü (⋮) prüft „Validate“ die Konfiguration.
5. Im Menü des Geräts „Install“ → „Manual download“. Fragt der Device Builder nach dem Format, die `.uf2`-Datei wählen. Der erste Build lädt die Zephyr-Toolchain und dauert einige Minuten.
6. **Die Batterien aus dem Batteriefach nehmen.** Dann den XIAO mit einem USB-C-Datenkabel an den Rechner (reine Ladekabel gehen nicht) und die kleine Reset-Taste neben der USB-Buchse zweimal schnell drücken. Es erscheint ein USB-Laufwerk, je nach Bootloader „XIAO-SENSE“, „XIAO-BOOT“ oder „XIAO BLE“. Erscheint keines, noch einmal etwas schneller zweimal drücken.
7. Die `.uf2`-Datei auf dieses Laufwerk kopieren. **Das Kopieren ist bereits das Flashen:** Der Bootloader schreibt die Datei in den Speicher, danach verschwindet das Laufwerk von selbst und der XIAO startet mit der neuen Firmware. Die Meldung, das Laufwerk sei nicht korrekt ausgeworfen worden, ist normal. USB währenddessen nicht abziehen.
8. USB zügig abziehen: Die neue Firmware startet sofort und schaltet die Leuchte ein. Solange USB steckt, kann sie dabei schwach glimmen, der Strom kommt dann vom USB rückwärts über den Regler.
9. Die Batterien wieder einlegen und S2 einschalten. Einen Anlernmodus gibt es nicht: Der XIAO tritt sofort dem Thread-Netz bei und meldet sich beim Border Router an. HA meldet „Neues Gerät gefunden“ (ESPHome); hinzufügen und den `api_encryption_key` eingeben. Ab dann verbindet sich das Modul nach Batteriewechsel oder S2 aus und ein von selbst wieder.
10. Nach einer Änderung der YAML über Thread installieren: im Menü des Geräts „Install“ → „Wirelessly“ (deutsch „Installieren“ → „Drahtlos“). Die Batterien bleiben drin, das Hochladen dauert rund 4 Minuten. Währenddessen und bis zwei Minuten nach dem Neustart weder Reset drücken noch Batterien wechseln. Danach ist die Leuchte wieder wie vor dem Update. „Logger is not configured!“ am Ende ist kein Fehler: Diese Firmware hat kein Protokoll. HA behält das Gerät, solange `device_name` und Schlüssel gleich bleiben.

## 9 Entitäten in Home Assistant

Die Leuchte trägt den Namen des Geräts (`friendly_name`), die übrigen Entitäten hängen ihren Namen daran. Eine Leuchte „Laterne Balkon“ ergibt `light.laterne_balkon`, `sensor.laterne_balkon_batterie` usw.

| Art | Name (de) | Name (en) | Bereich, Vorgabe | Funktion |
| --- | --- | --- | --- | --- |
| Licht | Name des Geräts | name of the device | Ein/Aus, Helligkeit, Effekt | Schaltet die Leuchte. Effekte: „None“ (kein Effekt), fünf Kerzen und „meine Einstellungen:“, siehe „Kerzeneffekte“ unten. Helligkeit und Effekte wirken nur mit „Dimmen und Effekte“ Ein. |
| Sensor | Batterie | Battery | 0–100 % | Batteriestand aus Batteriespannung und `cells` aus der Gerätedatei: 0 % bei 1,1 V je Zelle, 100 % bei 1,5 V je Zelle. Stündlich. |
| Sensor | Batteriespannung | Battery voltage | V | Gemessene Batteriespannung (Teiler R3/R4 an D1). Stündlich. |
| Schalter | Dimmen und Effekte | Dimming and effects | Aus | Aus: Die Leuchte schaltet nur ein und aus, mit voller Spannung ohne PWM; für Leuchten mit eigener Elektronik. Ein: Dimmen und Kerzeneffekte möglich. Ein Effekt läuft nur, wenn er gewählt ist. |
| Auswahl | Effekt beim Einschalten | Effect on switch-on | Aus / fünf Kerzen / „meine Einstellungen:“ / Wie zuletzt, Aus | Effekt, mit dem die Leuchte bei jedem Einschalten ohne eigenen Effekt startet, auch über eine Automation oder mit S2. Wie zuletzt: der zuletzt bei der Leuchte gewählte Effekt, auch nach einem Batteriewechsel. Nur mit „Dimmen und Effekte“ Ein. |
| Zahl | Flackern-Stärke | Flicker strength | 0–100 %, 40 % | Nur für „meine Einstellungen:“. Wie weit die Helligkeit um den Grundpegel schwankt. |
| Zahl | Flackern-Unruhe | Flicker jitter | 5–100 %, 20 % | Nur für „meine Einstellungen:“. Wenig ruhig und träge, viel sprunghaft. |
| Zahl | Flackern-Tempo | Flicker speed | 25–400 %, 100 % | Nur für „meine Einstellungen:“. Wie oft die Flamme ein neues Ziel wählt; 100 % entspricht alle 90 bis 240 ms. |
| Zahl | Flackern-Einbruchhäufigkeit | Flicker dip frequency | 0–30 %, 6 % | Nur für „meine Einstellungen:“. Wahrscheinlichkeit eines kurzen Einbruchs je neuem Ziel; schon 4 bis 12 % wirken deutlich. |
| Zahl | Flackern-Einbruchtiefe | Flicker dip depth | 0–100 %, 50 % | Nur für „meine Einstellungen:“. Wie weit ein Einbruch die Helligkeit absenkt. |
| Auswahl | Nach dem Einschalten | After power-on | Ein / Wie zuletzt, Ein | Verhalten, wenn das Modul Strom bekommt (S2 ein, Batteriewechsel). Ein: Leuchte sofort ein, S2 wirkt als normaler Schalter. Wie zuletzt: letzter Zustand; war die Leuchte aus und meldet sich HA nicht innerhalb von „Rückfall nach“, schaltet sie ein und die Auswahl springt auf „Ein“. Nach einem Firmware-Update gilt beides nicht: Die Leuchte kommt wieder wie vorher, mit Helligkeit und Effekt. |
| Zahl | Rückfall nach | Fallback after | 10–120 s, 60 s | Wartezeit auf HA bei „Nach dem Einschalten: Wie zuletzt“. In der Wachs-LED-Kerze war HA rund 40 s nach einem Batteriewechsel wieder da; dauert es in deinem Netz länger, den Wert höher stellen. |

Alle Einstellungen ab „Dimmen und Effekte“ stehen in HA beim Gerät unter Konfiguration. Das Modul speichert sie selbst im Flash (geänderte Werte nach spätestens 10 s), sie gelten also auch ohne Verbindung zu HA und nach einem Batteriewechsel. Die Startwerte stehen als Substitutionen in `battery_light_switch/base.yaml`.

### Kerzeneffekte

Fünf Kerzen sind fest eingestellt, von ruhig bis windig. Der sechste Eintrag, „meine Einstellungen:“, folgt den fünf Reglern „Flackern-…“; ihre Startwerte entsprechen „Kerze normal“. Alle Werte der Presets lassen sich mit diesen Reglern genau nachstellen, ein Preset ist also ein guter Ausgangspunkt für eine eigene Kerze. Die Flamme schwankt um rund 40 bis 50 % des Lichts, das die LEDs bei gleicher Helligkeit ohne Effekt abgeben; wer es heller will, stellt die Helligkeit höher.

| Effekt | Flackern-Stärke | Flackern-Unruhe | Flackern-Tempo | Flackern-Einbruchhäufigkeit | Flackern-Einbruchtiefe |
| --- | --- | --- | --- | --- | --- |
| Kerze ruhig | 15 % | 10 % | 50 % | 1 % | 25 % |
| Kerze sanft | 25 % | 15 % | 75 % | 3 % | 35 % |
| Kerze normal | 40 % | 20 % | 100 % | 6 % | 50 % |
| Kerze lebhaft | 50 % | 30 % | 150 % | 9 % | 55 % |
| Kerze windig | 65 % | 50 % | 225 % | 15 % | 65 % |
| meine Einstellungen: | Regler | Regler | Regler | Regler | Regler |

![Die fünf Presets, simuliert mit denselben Rechenschritten wie die Firmware.](kerzen-presets.png)

## 10 Häufige Fragen

**Muss ich für 2, 3 oder 4 Zellen etwas anders bauen?**\
Nein. Platine, Bestückung und Firmware sind gleich. In der Gerätedatei `cells` setzen, das ist alles. Ein falscher Wert schadet nicht, er verfälscht nur die Prozentanzeige; korrigieren heißt neu flashen.

**Ist das ein Matter-Gerät? Gibt es einen Anlernmodus?**\
Nein und nein. Thread ist hier nur der Funk, darauf läuft die normale ESPHome-API, so wie bei anderen ESPHome-Geräten über WLAN. Der Datensatz des Thread-Netzes ist in die Firmware kompiliert, das Modul tritt beim ersten Start sofort bei und merkt sich das Netz. HA fragt beim Hinzufügen nur nach dem API-Schlüssel.

**Was passiert, wenn der Border Router neu aufgesetzt wird?**\
Das Modul bleibt im alten Netz. Den neuen Datensatz in `secrets.yaml` eintragen, unter `openthread:` `force_dataset: true` ergänzen und einmal neu flashen.

**Wie schnell reagiert die Leuchte?**\
Einschalten in höchstens rund 0,6 s, Ausschalten und Dimmen in höchstens rund 0,5 s, im Schnitt etwa die Hälfte. Ein Befehl wartet auf die nächste Abfrage beim Thread-Router (`poll_period: 500ms`) und bei ausgeschalteter Leuchte zusätzlich auf den nächsten Lauf der Hauptschleife (`idle_loop_ms: "100"`); ankommende Daten wecken die Schleife auf dem nRF52 nicht. Mit der Sparvariante (Abschnitt 2) bis zu 2 s und 1 s.

**Geht das Flashen auch drahtlos (OTA, Over the Air)?**\
Ja, über Thread, nach dem ersten Flashen per USB: im Device Builder „Installieren“ → „Drahtlos“. ESPHome schickt das Image per MCUmgr; die erste Installation schreibt zusätzlich MCUboot als zweite Stufe hinter den Adafruit-Bootloader, der zwei Firmware-Plätze verwaltet. Ein Image darf bis zu 389.120 Byte haben, die Firmware belegt rund 385.000 bis 387.000; braucht eine spätere ESPHome-Version mehr als das, bricht das Übersetzen mit einer Fehlermeldung ab und die Leuchte behält ihre alte Firmware. Für den XIAO braucht ESPHome zwei Korrekturen, beide in der Komponente `components/xiao_ota_fix/` im Paketordner: Ohne sie bricht das Übersetzen mit „undefined node label 'reserved_partition_0'“ ab, und das Modul würde in einer Schleife neu starten, weil der Empfänger für die Updates zu wenig Stack hat (Details in der README des Repositorys). Die neue Firmware bestätigt sich nach einer Minute Laufzeit; stürzt sie vorher ab, kehrt das Modul zur alten zurück. Nach einem neuen Thread-Netz (neuer Datensatz) oder wenn ein Update das Modul unerreichbar macht, wieder per USB flashen. An einem Modul mit ESPHome 2026.12.2 erprobt.

**Was ist zu tun, wenn das Modul nach mehreren Fehlstarts nicht verfügbar bleibt?**\
Nach zehn Fehlstarts geht ESPHome in den Notbetrieb (safe mode), in dem nur Thread und Updates laufen, HA kann sich dann nicht verbinden. Einmal die Reset-Taste drücken oder 5 Minuten warten, dann startet es normal. Auch im Notbetrieb lässt sich über Thread eine neue Firmware installieren.

**Geht das Kopieren der .uf2-Datei auch im Terminal?**\
Ja, am Mac mit `ls /Volumes` den Laufwerksnamen ermitteln, dann zum Beispiel `cp ~/Downloads/laterne-balkon.uf2 /Volumes/XIAO-SENSE/` (Datei- und Laufwerksnamen anpassen).

**Wie genau ist die Batteriespannung?**\
R3 und R4 haben 1 % Toleranz, die Messung also rund 2 %. Einmal mit dem Multimeter an J1 Pin 1 und Pin 4 vergleichen und in der Gerätedatei `battery_factor` anpassen: neuer Faktor = 3,0 × (Multimeter / Anzeige).

**Kann die Leuchte wie eine Kerze flackern?**\
Ja. „Dimmen und Effekte“ einschalten und bei der Leuchte eine der Kerzen wählen (Abschnitt 9, „Kerzeneffekte“), oder unter „Effekt beim Einschalten“ eine Kerze einstellen; mit „Wie zuletzt“ startet die Leuchte mit der zuletzt gewählten Kerze. D0 schaltet dafür den MOSFET per PWM (Pulsweitenmodulation, 2 kHz). Flackern und Dimmen nur bei LEDs ohne eigene Elektronik.

**Kann ich nur dimmen, ohne Effekt?**\
Ja. „Dimmen und Effekte“ einschalten, bei der Leuchte den Effekt „None“ lassen und „Effekt beim Einschalten“ auf „Aus“ (beides die Vorgabe). Einen Effekt startet das Modul nie von selbst. „None“ ist der fest eingebaute Eintrag von ESPHome für „kein Effekt“ und heißt auch in der deutschen Oberfläche so.

**Wo schaltet man den laufenden Effekt um?**\
Im Fenster der Leuchte: auf ihren Namen tippen (nicht auf den Schalter), dann auf das Effekt-Symbol unter dem Helligkeitsregler. „Effekt beim Einschalten“ gilt erst ab dem nächsten Einschalten.

**Wie wirkt der Helligkeitsregler?**\
Er folgt dem Auge, mit und ohne Effekt: 50 % wirken etwa halb so hell wie 100 %, obwohl die LEDs dann nur ein Viertel des Lichts abgeben und ein Viertel des Stroms brauchen. Bei 1 % glimmen sie noch. Die Kurve ist `dim_curve()` in `candle.h`.

**Geht die Leuchte auch ohne HA an?**\
Ja, mit „Nach dem Einschalten: Ein“ (Vorgabe) schaltet sie ein, sobald S2 auf EIN steht. Bei „Wie zuletzt“ wartet das Modul nur, wenn die Leuchte zuletzt aus war, und schaltet nach „Rückfall nach“ ohne HA trotzdem ein.

## Anhang – Firmware-Dateien

Die Dateien liegen im Ordner [`firmware/`](../../firmware/) des Repositorys: die Gerätedatei `lantern-balcony.yaml` und das Paket `battery_light_switch/` mit `base.yaml`, dem Kerzeneffekt `candle.h`, `names_de.yaml` und `names_en.yaml`.

<!-- firmware-listing -->
