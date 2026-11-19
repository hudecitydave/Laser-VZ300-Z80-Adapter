# VZ300 / Laser 310 – Z80-Adapter (Ersatz für GA008 und DRAM)

Kurzfassung auf Deutsch. Die ausführliche **Aufbau- und Inbetriebnahme-Anleitung** steht unter [docs/de/Aufbauanleitung.md](docs/de/Aufbauanleitung.md), auch als [PDF](docs/de/Aufbauanleitung.pdf).

- **Wofür:** Ein VZ300 / Laser 310 mit defektem **GA008**. Für GA008 gibt es keinen Ersatz.
- **Was:** Eine Steckplatine für den Z80-Sockel mit Z80, **62256** (7800–B7FF) und 74HCT-Logik.
    - Sie übernimmt die DRAM-Steuerung und die Taktteiler: CPU-Takt ÷5 = 3,547 MHz, PAL-Takt ÷4 = 4,434 MHz.
    - GA008 und die 8 DRAMs werden ausgelötet.
    - Zwei Drähte führen zu GA008-Pad 14 (SYSCLK) und Pad 15 (PALCLK).
- **Nicht für den VZ200!**
- **Stand:** v1.2. Die Platinen sind bestellt, ein Hardwaretest steht noch aus.
- **Bauteile:** komplett bei Reichelt erhältlich, siehe [hardware/bom/Reichelt_v1.2.csv](hardware/bom/Reichelt_v1.2.csv). Den Z80 aus dem Gerät weiterverwenden.
- **Vor dem Bestellen:** Papierprobe mit [hardware/print/](hardware/print/) machen, mit 100 % drucken.

Details zur Funktion (englisch): [docs/theory-of-operation.md](docs/theory-of-operation.md) · Prüfbericht: [docs/verification.md](docs/verification.md)

**Lizenz:** Open Hardware unter **CERN-OHL-S v2**. Änderungen an Design oder Produkten müssen wieder offen unter derselben Lizenz veröffentlicht werden. Copyright hudecitydave 2026, siehe [LICENSE](LICENSE) und [NOTICE](NOTICE).
