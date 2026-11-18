# VZ300 Z80-Adapter v1.2 (DIP) – FINALE VERSION

Ersetzt GA008 und die DRAMs komplett.

> **Nur VZ300 / Laser 310, nicht für den VZ200.** Der VZ200 hat ein 6116 bei 7800–8FFF und kein GA008.
>
> **GA008 und alle 8 DRAMs werden ausgelötet.**

**Dein Gerät:**

- GA003: Original
- GA004: GitHub-Ersatz
- GA008: defekt, wird ausgelötet
- DRAMs: ausgebaut
- ROM: eigenes EPROM

Der Adapter braucht von GA003 nur CPUCLK an Pin 28, den liefert er selbst. GA004 hängt laut Schaltplan an keinem GA008-Signal.

## Was die Platine macht

Der Adapter wird in den **Z80-Sockel** des VZ300 gesteckt und übernimmt alle Aufgaben von GA008:

- **Z80:** alle 40 Pins werden 1:1 durchgereicht.
- **RAM:** ein **62256** als Programm-RAM für **7800H–B7FFH** (16 KB, wie das Original).
- **Adressdecoder:** 74HCT151 und 74HCT00, ohne programmierbare Bausteine.
- **Taktteil:** aus SYSCLK (17,734 MHz vom Oszillator U9) entstehen
    - **CPUCLK 3,547 MHz** durch ÷5 mit U5,
    - **PALCLK 4,434 MHz** durch ÷4 mit U6.

Alle ICs sind **DIP**. SMD sind nur die 7 kleinen Kondensatoren und Widerstände in 0805/1206, die gibt es überall (Reichelt usw.).

Zwei Drähte verbinden den Adapter mit dem leeren GA008-Platz:

| Adapter J2 | an GA008-Pad | Signal |
|---|---|---|
| Pin 1 (eckiges Pad) | **Pad 14** | SYSCLK 17,734 MHz, kommt von U9 Pin 6 (74LS04) |
| Pin 2 | **Pad 15** | PALCLK 4,43 MHz, geht zum Video-/PAL-Teil |
| Pin 3 (GND) | – | Masse, bleibt frei (oder als Masse für ein verdrilltes Kabel) |

**GA008-Pads sicher finden:** nicht nach dem Foto zählen, sondern durchmessen:

- Das Pad mit Durchgang zu **Z80-Sockel Pin 6** ist **Pad 16** (CPUCLK).
- Die beiden Nachbarn in Richtung GA008-Pin 1 sind **Pad 15** und **Pad 14**.
- Gegenprobe: **Pad 14** hat Durchgang zu **U9 (74LS04) Pin 6**.

**CPUCLK braucht keinen Draht.** Er geht im VZ300 auch an **GA003 Pin 28** (dort wird der Videotakt daraus gemacht). Der Adapter treibt dazu Pin 6 des Steckers direkt. Deshalb **darf GA008 nicht mehr eingebaut sein**.

## Lage im Gerät

Draufsicht, Z80-Kerbe links, hinten ist oben:

- **Links:** Die Platine endet 2,9 mm links von Z80 Pin 1, also etwa 1 mm links vom Z80-Gehäuse. Damit bleibt sie neben dem ROM (AT28C256) frei.
- **Vorne:** Die Platine endet 1,3 mm vor der Pinreihe 1–20, also kurz vor GA003.
- **Rechts:** Die Platine reicht 19,9 mm über Z80 Pin 20 hinaus, über den **leeren GA008-Platz**. Dort sitzen U6 und J2.
- **Hinten:** Die Platine reicht 30,3 mm hinter die Pinreihe 21–40, Richtung Erweiterungsport. Dort sitzen 62256, U3, U4 und U5.
- **Größe:** 71 × 46,8 mm.

## Technische Daten

| | |
|---|---|
| Platine | 71 × 46,8 mm, 2 Lagen, 1,6 mm, Massefläche auf beiden Seiten |
| Fertigung | Leiterbahn 0,25 mm (Versorgung 0,4 mm), Abstand ≥ 0,2 mm, Via 0,6/0,3 mm, 205 Bohrungen |
| RAM-Bereich | 7800H–B7FFH. /CE ist nur bei /MREQ = 0 aktiv (I/O-Zyklen sind ausgeschlossen) |
| Refresh | wird nicht ausgewertet. Beim Refresh sind /RD und /WR high, der 62256 treibt dann nicht und schreibt nicht |
| CPU-Takt | ÷5, 2 von 5 Takten high: 112,8 ns high / 169,2 ns low |
| Takt-ICs | **74HCT163** (Reichelt) oder **74ACT163** (DigiKey). Beide nehmen TTL-Pegel vom 74LS04 an. Kritisch ist nur U5 (÷5), wegen der Rückführung Q3 → /SPE. Die Summe tpd + Setup muss unter 56,4 ns bleiben (siehe unten) |
| Takt-Ausgänge | jeweils 33 Ω in Serie (R2, R3). SYSCLK hat einen 10-kΩ-Pulldown (R1), damit der Eingang nicht offen schwingt |

### 74HCT163 oder 74ACT163?

Worst-Case-Werte bei 4,5 V und 50 pF:

| | tpd CP→Q | Setup SPE | Summe | Grenze |
|---|---|---|---|---|
| CD74HCT163 (TI) bei 25 °C | 39 ns | 12 ns | **51 ns** | 56,4 ns ✓ |
| CD74HCT163 (TI) bei 85 °C | 49 ns | 15 ns | 64 ns | 56,4 ns ✗ |
| 74ACT163 (onsemi) bei 25 °C | ≤ 10 ns | ≤ 10 ns | ≤ 20 ns | 56,4 ns ✓✓ |

Die HCT-Werte stammen aus dem TI-Datenblatt. Im Adapter liegen die Werte deutlich darunter, weil Q3 nur einen Eingang treibt (~10 pF statt 50 pF) und die Versorgung bei 5 V statt 4,5 V liegt. Typisch sind etwa 16 ns statt 39 ns.

- **Der 74HCT163 von Reichelt reicht bei normaler Zimmertemperatur.**
- **Wenn du es laut Datenblatt bei jeder Temperatur garantiert haben willst:** U5 als **CD74ACT163E** (DigiKey) bestücken, U6 darf HCT bleiben.
- Der 74ACT163 hat überall große Reserve.
- Die Pinbelegung ist identisch, es ist keine Platinenänderung nötig.
- Prüfen nach dem Einbau: Z80 Pin 6 zeigt **3,55 MHz**. Bei falscher Teilung kämen 4,43 MHz (÷4) oder ein unregelmäßiges Signal.

### Z80-Typ

Der VZ300 lief mit 3,55 MHz auch auf einem D780C ohne „-1“, mit dem ÷5-Takt aus GA008. Laut Datenblatt sind die Mindestzeiten für High und Low beim NMOS-Z80 knapper, als ein ÷5-Takt hergibt {unverified, aus dem Gedächtnis}. In der Praxis ging das offenbar. Wer auf Nummer sicher gehen will, nimmt einen **Z84C0006PEG** (CMOS, 6 MHz, DIP-40). Er ist pinkompatibel und bei DigiKey, Mouser und Reichelt erhältlich {unverified, Bestand vor Bestellung prüfen}.

## Prüfbericht der finalen Dateien

Alle Prüfungen liefen auf genau den Dateien, die bestellt werden:

| Prüfung | Methode | Ergebnis |
|---|---|---|
| Design-Regeln | KiCad-DRC (Abstände, Bohrungen, Ringe, Kanten, Bestückungsdruck) | **0 Verstöße, 0 offene Verbindungen** |
| Netzliste nach Funktion | Pinfunktionen aus der KiCad-Symbolbibliothek (Z84C00, KM62256, 74x151/00/163) gegen die Platinendatei | **bestanden** |
| RAM-Decoder | Simulation aller 65.536 Adressen × /MREQ aus der Platinen-Netzliste | **0 Abweichungen** (aktiv genau bei 7800–B7FF) |
| Taktteiler | Simulation der 163-Zähler aus der Netzliste | ÷5 (2 von 5 Takten high) und ÷4 (50 %), beide starten von selbst |
| **Fertigungsdaten** | Kupfer aus den **Gerber-Dateien** gerastert (20 µm), Durchkontaktierungen aus der **Bohrdatei**, Verbindungen unabhängig von KiCad rekonstruiert, gegen alle 193 Pads und 48 Netze geprüft | **kein Kurzschluss, keine Unterbrechung**, alle Pads haben eine Lötstopp-Öffnung |
| Gegenprobe | absichtlich eingebauter Kurzschluss bzw. falsches Netz | wurden beide **erkannt**, der Test funktioniert also |
| Bohrungen | 205 = 173 THT-Pads + 32 Vias | stimmt |
| ZIP | Inhalt bitgleich mit dem geprüften Gerber-Ordner | stimmt |
| 1:1-Druck | Kontur 71,0 × 46,8 mm, dein Papiertest passt | stimmt |

**Was keine Prüfung am Rechner abdecken kann:**

- Lötfehler beim Aufbau
- defekte Einzelteile
- Maße deines Exemplars

Deshalb gibt es die Messtabelle „Prüfen vor dem ersten Einstecken“ und die Inbetriebnahme mit dem Oszi, Schritt für Schritt.

## Geprüft (am fertigen Layout, nicht an echter Hardware)

- **KiCad-DRC:** 0 Fehler, 0 Warnungen, 0 offene Verbindungen.
- **Netzliste gegen Pinfunktionen:** Die Funktionen stammen aus der KiCad-Symbolbibliothek (Z84C00, KM62256, 74LS151/00/163), nicht aus meiner eigenen Tabelle.
    - Alle 40 Z80-Pins sind 1:1 durchgereicht.
    - Am 62256 hängen A0–A13 an A0–A13, D0–D7 an D0–D7, /OE an /RD, /WE an /WR, A14 an GND.
    - R2 hängt an Z80 CLK, R3 an J2.2, J2.1 an beiden Zähler-Takteingängen.
- **Decoder-Simulation aus der Platinendatei:** alle 65.536 Adressen × /MREQ, **0 Abweichungen**.
- **Zähler-Simulation:** U5 läuft 12-13-14-15-0 und gibt ÷5 mit 2 von 5 Takten high. U6 gibt ÷4 mit 50 %. Beide starten von selbst.
- **Bohrdatei:** 205 Löcher = 173 THT-Pads + 32 Vias.
- **1:1-Druck:** Die Kontur misst im PDF 71,0 × 46,8 mm.

**Nicht geprüft:** Maße und Höhen im Gehäuse (nur aus Fotos geschätzt), Stiftdurchmesser der Stiftleiste, echter Betrieb.

## Bauhöhe – drei Varianten mit derselben Platine

| Variante | Aufbau | Höhe über Hauptplatine (ca.) |
|---|---|---|
| A | Z80 im Sockel U1 auf dem Adapter | 16–17 mm |
| B | Z80 direkt auf den Adapter gelötet (kein U1-Sockel) | 13 mm |
| C | wie B, dazu den Z80-Sockel im VZ300 auslöten und P1 direkt in die Hauptplatine löten | 9–10 mm |

So setzt sich die Höhe zusammen: Sockel im VZ300 ~3,5 mm, Kunststoffträger P1 ~2,5 mm, Platine 1,6 mm, U1-Sockel ~3 mm, Z80 ~4,5 mm. Das sind Richtwerte {unverified}. Miss deine Teile mit dem Messschieber nach.

Die **Unterseite** des Adapters liegt bei A und B etwa 6,5 mm über der Hauptplatine. Ragt die Vorderkante über den **GA003-Sockel** (GA003 im Sockel ist ca. 8 mm hoch), stößt der Adapter an. Dann den zweiten **GS 40P** als Zwischenstück unter P1 stecken. Das hebt den Adapter um etwa 4 mm an, die Gesamthöhe steigt entsprechend.

## Vor dem Bestellen: Papierprobe (wichtig!)

1. `hardware/print/VZ300_Z80_Adapter_v1.2_print_1to1.pdf` mit **100 %** drucken („Tatsächliche Größe“). Mit dem Lineal nachmessen: Die Platine muss **71 mm** breit sein.
2. Seite 1 ausschneiden und auf den Z80 legen: U1-Kerbe links, die vorderste Lochreihe auf den Z80-Pins 1–20.
3. Prüfen:
    - **Vorne (GA003 im Sockel):** Wie hoch ragt der GA003-Sockel bzw. die Ersatzplatine, und steht sie über ihren Sockel nach hinten zum Z80 über?
        - Die Unterseite des Adapters liegt etwa **6,5–7 mm** über der Hauptplatine (Z80-Sockel plus Kunststoffträger der Stiftleiste).
        - Alles, was im Bereich der Papierkontur höher ist, stößt an.
        - Notlösung: eine zusätzliche Präzisionsfassung DIP-40 als Zwischenstück unter den Adapter. Das hebt ihn um etwa 4 mm an.
    - **Links:** Das ROM darf nicht unter der Kontur liegen.
    - **Rechts:** Die großen Elkos des Netzteils müssen außerhalb der Kontur liegen.
    - **Hinten:** bis zum Gehäusedom bzw. zur Steckerleiste frei.
4. **Höhe nach oben:** etwa 17 mm über der Hauptplatine. Prüfen, ob der Gehäusedeckel bzw. die Tastatur darüber passt.

## Bestellen

- **PCB:** `hardware/fabrication/VZ300_Z80_Adapter_v1.2_Gerber.zip` hochladen (JLCPCB, PCBWay, Aisler …). Einstellungen: 2 Lagen, 1,6 mm, HASL bleifrei oder ENIG.
- **Bauteile:** Alles außer dem Z80 gibt es bei **Reichelt**. Die fertige Bestellliste mit Artikelnummern steht in `hardware/bom/Reichelt_v1.2.csv`. Die allgemeine Stückliste steht in `hardware/bom/BOM_v1.2.csv`.
- **Stiftleiste P1:**
    - **Runde, gedrehte Präzisionsstifte** (ca. 0,5 mm). Keine eckigen 0,64-mm-Stifte, die weiten den Sockel aus.
    - Alternative: einen **Präzisions-IC-Sockel DIP-40 opfern**.

## Umbau am VZ300

1. **GA008 auslöten.** Die Pads frei machen, vor allem **14, 15 und 16**.
2. Die DRAM-Plätze bleiben leer.
3. Die Pads per Durchgang bestimmen (siehe oben). Pad 14 gegen Pad 15 darf keinen Durchgang zeigen.
4. Optional zuerst ohne Adapter einschalten und **SYSCLK an Pad 14** mit dem Oszi messen: Soll 17,73 MHz.

## Bestücken – Reihenfolge

1. **SMD zuerst:** C1–C7 und R1–R3, alle auf der Oberseite.
2. **Stecker P1 (von unten):**
    - Die beiden 20er-Stiftleisten in einen **freien DIP-40-Sockel** stecken, das hält die Ausrichtung.
    - Die Platine von oben auf die Stifte setzen, die Kunststoffträger liegen dabei **unten**.
    - Der Stecker belegt die beiden Lochreihen, die jeweils **2,54 mm vor** den U1-Reihen liegen:
        - Pins 1–20: die Reihe direkt an der Vorderkante, eckiges Pad = Pin 1 vorne links.
        - Pins 21–40: die Reihe innerhalb des U1-Sockelrahmens.
    - Oben verlöten. Die Stiftenden oben auf ≤ 1,5 mm kürzen.
3. **Z80-Sockel U1 (oben):** einsetzen, Kerbe links. Unten verlöten und die Beinchen **unten bündig kürzen (≤ 1,5 mm)**.
4. **U2-Sockel** (62256), Kerbe links.
5. **U3–U6** (oder deren Sockel). Kerbe/Pin 1 liegt **oben**, also hinten, siehe Bestückungsdruck:
    - U3 = 74HCT151, U4 = 74HCT00, U5 = 74HCT163/74ACT163 (alle drei hinten rechts),
    - U6 = 74HCT163/74ACT163 (vorne rechts, über dem GA008-Platz).
    - Auf der Unterseite alle Beinchen auf ≤ 1,5 mm kürzen.
6. **J2** einlöten oder die Drähte direkt einlöten.

## Prüfen vor dem ersten Einstecken (ohne Z80 und 62256)

| Messung | Soll |
|---|---|
| Stecker Pin 11 gegen Pin 29 | kein Kurzschluss (VCC/GND). Einige hundert Ω bis kΩ durch die ICs sind normal |
| Stecker Pin n gegen U1-Sockel Pin n (Stichprobe 1, 6, 11, 19, 29, 40) | Durchgang |
| U2 Pin 28 gegen Stecker Pin 11 | Durchgang (+5 V) |
| U2 Pin 14 und Pin 1 gegen Stecker Pin 29 | Durchgang (GND) |
| U2 Pin 22 gegen Stecker Pin 21 (/RD), U2 Pin 27 gegen Stecker Pin 22 (/WR) | Durchgang |
| U2 Pin 20 (/CE) gegen U3 Pin 6 | Durchgang |
| Stecker Pin 6 (CLK) gegen U5 Pin 13 | ca. 33 Ω (R2) |
| J2.1 gegen J2.3 | ca. 10 kΩ (R1) |

## Inbetriebnahme

1. **Einbau:**
    - Drähte an GA008-Pad 14 und 15 anlöten.
    - Z80 in U1 und 62256 in U2 stecken.
    - Den Adapter in den Z80-Sockel des VZ300 stecken, **Pin 1 vorne links**.
2. **Zuerst mit dem Oszi messen:**
    - Z80 Pin 6 zeigt 3,55 MHz mit sauberen Pegeln 0 bis ~5 V.
    - J2.2 zeigt 4,43 MHz.
3. Da du das ROM frei brennen kannst: zuerst den **Deadtest als System-ROM** (`vzdt8k.rom` / `vzdt32k_neu.rom`) einsetzen. Er braucht kein RAM und zeigt RAM D0–D7 einzeln an.
4. Danach das Original-ROM: Es sollte **READY** erscheinen. Dann ein BASIC-Programm eingeben und laufen lassen.

## Fehlerbilder

| Symptom | Ursache |
|---|---|
| Kein Takt an Pin 6 | SYSCLK-Draht fehlt oder falsches Pad, U5, R2 |
| Takt an Pin 6, aber Absturz (Piep, Flackern, Klötzchen) | /CE kommt nicht (U3/U4), 62256 verkehrt herum |
| Deadtest: einzelnes Bit schlecht | Datenleitung oder Lötstelle an U2 |
| Kein Bild, kein Ton | Adapter verkehrt oder versetzt eingesteckt, Kurzschluss |
| Farben fehlen oder laufen | PALCLK-Draht (Pad 15), U6, R3 |
| Rechner geht nur mit offenem Gehäuse | Höhe. Niedrigere Sockel verwenden oder ICs direkt einlöten |

## Dateien im Repository

- `hardware/fabrication/VZ300_Z80_Adapter_v1.2_Gerber.zip`: Fertigungsdaten (auch einzeln in `hardware/fabrication/gerber/`)
- `hardware/kicad/VZ300_Z80_Adapter_v1.2.kicad_pcb`: Platine (KiCad 9)
- `hardware/bom/BOM_v1.2.csv`: Stückliste
- `hardware/bom/Reichelt_v1.2.csv`: Reichelt-Bestellliste
- `hardware/print/VZ300_Z80_Adapter_v1.2_print_1to1.pdf`: 1:1-Druck für die Papierprobe
- `docs/verification.md`: Prüfbericht
- `tools/`: Skripte für Netzliste, Router und Prüfung

## Ansichten

**Bestückung (Oberseite)**

![Bestückung](../../hardware/images/assembly.png)

**Oberseite (Kupfer + Druck)**

![Oberseite](../../hardware/images/top.png)

**Unterseite (gespiegelt, wie von unten gesehen)**

![Unterseite](../../hardware/images/bottom.png)
