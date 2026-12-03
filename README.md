# VZ300 / Laser 310 – Z80 + SRAM adapter (GA008 & DRAM replacement)

A plug-in adapter board that brings a **VTech VZ300 / Laser 310** back to life when its **GA008 gate array** is dead.
It plugs into the Z80 socket and carries the Z80, a **62256 SRAM** and a small amount of standard 74HCT logic.
Together they replace everything GA008 did: the **DRAM interface** and the **clock dividers**.
The eight 4116 DRAMs and GA008 are removed from the main board.

> **VZ300 / Laser 310 only. This board does not fit the VZ200.**
> The VZ200 has no GA008 and uses a 6116 SRAM at 7800–8FFF.

<p align="center">
  <img src="hardware/images/assembly.png" width="640" alt="Assembly drawing of the adapter (top side)">
</p>

| | |
|---|---|
| **Status** | v1.2 built and installed in the author's VZ300: **CPU, clock dividers and 62256 program RAM work** (VZ ROM boots to the cursor, PAL colour present). A video-RAM / GA004-path fault on that machine is still being investigated and is not yet attributed. |
| **Board** | 71 × 46.8 mm, 2 layers, 1.6 mm, all ICs through-hole (DIP), 7 SMD passives (0805/1206) |
| **RAM** | 62256 (32 K × 8), lower 16 KB mapped to **7800H–B7FFH**, exactly like the original |
| **Clocks** | SYSCLK 17.734 MHz → **CPUCLK 3.547 MHz (÷5)** and **PALCLK 4.434 MHz (÷4)** |
| **Logic** | 74HCT151 + 74HCT00 (decoder), 2 × 74HCT163 / 74ACT163 (dividers), no programmable parts |
| **Wires** | two short wires to the empty GA008 footprint (pad 14 SYSCLK, pad 15 PALCLK) |
| **Tools** | KiCad 9.0, fully script-generated and script-verified (see [`tools/`](tools/)) |

## Why this exists

GA008 is a custom VTech gate array, and no replacement is available. Inside it are two functions:

1. **The DRAM controller.** It decodes 7800–B7FF, multiplexes MA0–MA7 and generates /CAS for the eight 4116 DRAMs. /RAS is simply /MREQ.
2. **Two clock dividers** fed by the 17.734 MHz system oscillator:
    - ÷5 gives the Z80 clock, which also feeds **GA003 pin 28**, where the video timing is derived.
    - ÷4 gives the 4.43 MHz PAL colour subcarrier for the TBA520 encoder.

When GA008 fails, the machine is dead even if every other chip is fine.
This adapter does both jobs with parts that are still in production.
Details: [docs/theory-of-operation.md](docs/theory-of-operation.md).

## How it works (short)

```
             VZ300 main board                         adapter
  ┌────────────────────────────────┐       ┌────────────────────────────────┐
  │ Z80 socket ◄── 40-pin plug ────┼───────┤ Z80 (in socket, pins 1:1)      │
  │   pin 6 CLK ◄───────────────────────────┤ ÷5 74x163 ◄── SYSCLK          │
  │   (also GA003 pin 28)          │       │ ÷4 74x163 ──► PALCLK           │
  │ GA008 pad 14 SYSCLK ─── wire ──┼──────►│ J2.1                           │
  │ GA008 pad 15 PALCLK ◄── wire ──┼───────┤ J2.2                           │
  │ (GA008 + 8× 4116 removed)      │       │ 62256 SRAM, /CE = 7800–B7FF    │
  └────────────────────────────────┘       │   decoded by 74HCT151+74HCT00  │
                                           └────────────────────────────────┘
```

- **RAM decoder:** /CE goes low for 7800–B7FFH while /MREQ is low.
    - It is a 74HCT151 8:1 mux on A15/A14/A13 plus one 74HCT00 for the A12·A11 terms.
    - Refresh cycles need no gating: /RD and /WR stay high, so the SRAM neither drives the bus nor writes.
- **Clock:**
    - ÷5 uses a synchronous 74x163 with /PE = Q3 and a load value of 12. The sequence is 12-13-14-15-0, the output is Q1, high for 2 of 5 cycles. It starts up from any state.
    - ÷4 is a free-running 74x163, output Q1, 50 % duty cycle.
- **CPU clock routing:** The adapter drives Z80 pin 6 through 33 Ω. That net also reaches GA003 pin 28 on the main board, so no extra wire is needed. This is why **GA008 must be removed**.

## Repository layout

| Path | Content |
|---|---|
| [`hardware/fabrication/`](hardware/fabrication/) | Gerber + Excellon files (zip and individual files), ready for JLCPCB / PCBWay / Aisler |
| [`hardware/kicad/`](hardware/kicad/) | KiCad 9 board file |
| [`hardware/bom/`](hardware/bom/) | Bill of materials and a ready-made Reichelt (DE) order list |
| [`hardware/print/`](hardware/print/) | 1:1 print of both sides for the paper fit test |
| [`hardware/images/`](hardware/images/) | Rendered views |
| [`docs/`](docs/) | Theory of operation, verification report, diagnosis notes |
| [`docs/de/`](docs/de/) | Full German build and bring-up guide (Aufbauanleitung, also as PDF) |
| [`tools/`](tools/) | Python scripts that generate, route and verify the board |
| [`firmware/deadtest/`](firmware/deadtest/) | Dead-test ROM variant for the BennVenn SD loader (based on Rhys Weatherley's deadtest) |

## Building one

1. **Paper fit test first.** Print [`hardware/print/…print_1to1.pdf`](hardware/print/) at 100 % and lay it over the Z80 socket. The notch goes left, and the outer row of holes sits on Z80 pins 1–20.
    - The board extends about 30 mm towards the expansion connector.
    - It reaches about 20 mm to the right, over the empty GA008 position.
    - At the front it stops 1.3 mm in front of the Z80 pin row, just before GA003.
2. **Order the PCB.** Upload the Gerber zip: 2 layers, 1.6 mm, any colour. All rules are standard (0.25 mm tracks, 0.2 mm clearance, 0.3 mm vias).
3. **Order the parts** from [`hardware/bom/`](hardware/bom/). Everything except the Z80 is available from Reichelt; reuse the original Z80.
4. **Build, measure, bring up:** follow the German guide [docs/de/Aufbauanleitung.md](docs/de/Aufbauanleitung.md). It covers assembly order, a continuity checklist before first power-on and a scope-based bring-up.

### Critical parts

| Part | Note |
|---|---|
| **U5 (÷5 divider)** | **74HCT163** works at room temperature per the TI datasheet worst case (39 + 12 ns < 56.4 ns). **74ACT163** (TI CD74ACT163E) has large margin at any temperature. Do **not** use HC, AC or LS. |
| **P1 plug** | Use **round, turned precision pins** (~0.5 mm) that fit a machined socket. Square 0.64 mm header pins will ruin the Z80 socket on the main board. |
| **62256** | 600 mil (15.24 mm) DIP-28 |

### Height

The stack is about 16–17 mm above the main board: board Z80 socket, plug carrier, PCB, Z80 socket, Z80.
You can save about 3 mm by soldering the Z80 directly to the adapter.
You can save another 4 mm by removing the main board's Z80 socket and soldering the plug into it.
All of these variants use the same PCB.

## Verification

The files were checked by script: the KiCad design, the netlist, the logic and **the manufacturing files themselves**. Full report: [docs/verification.md](docs/verification.md).

- KiCad DRC: 0 violations, 0 unconnected items
- Netlist checked by pin **function** against KiCad's symbol libraries (Z84C00, 62256, 74x151/00/163)
- Decoder simulated over all 65 536 addresses × /MREQ: 0 mismatches
- Dividers simulated: ÷5 (2/5 high) and ÷4 (50 %), self-starting
- **Gerber + drill files rasterised and re-connected independently of KiCad:** no shorts, no opens over 193 pads and 48 nets
- Mutation test: an injected short and a wrong net are both detected

What a desk check cannot catch is listed in the report. That is why the guide contains a measurement checklist and a step-by-step bring-up.

## Diagnosis notes for other rescuers

- A **cartridge-based dead test cannot run without working RAM at 7800H.** The VZ ROM copies its vectors to 7800H and sets SP = 79F8H *before* it checks for a cartridge at 4000H.
    - Use a dead test burned as the **system ROM** instead.
    - Details: [docs/diagnosis-notes.md](docs/diagnosis-notes.md).
- Symptom of missing RAM or a dead GA008 DRAM controller: a short beep, a few seconds of flicker, then a screen full of block graphics. The CPU crashes and writes random values to the 6800H latch.

## Credits and references

- **Rhys Weatherley:** redrawn VZ300 schematic (KiCad) and the original VZ200/VZ300 dead-test ROM (MIT). The pin assignments and net names used here follow his schematic.
- **Peng Xinmin:** *Laser 310 Analysis and Functional Improvement*, especially the GA008 clock divider description.
- The VZ200/VZ300 community and the BennVenn SD loader project.

## License

Copyright hudecitydave 2026. This project is **Open Hardware**, licensed under the **[CERN-OHL-S v2](LICENSE)**, the strongly reciprocal CERN Open Hardware Licence.

- You may use, study, modify, build and sell boards based on this design.
- If you distribute modified designs or products made from them, you must release the modified design sources under the same licence.
- Keep the source location visible where practicable: <https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter>.

See [NOTICE](NOTICE) for the scope. The dead-test firmware in `firmware/deadtest/` stays under its original MIT licence (© Rhys Weatherley).

## Disclaimer

This is a hobby project for vintage hardware, provided as is, without warranty. You work on your own machine at your own risk.
Check the paper fit, heights and part dimensions on **your** board before you order.
