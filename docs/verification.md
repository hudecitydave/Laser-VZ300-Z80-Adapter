# Verification report – v1.2

All checks ran on the files in this repository. The raw output is in [verification-output.txt](verification-output.txt).
To rerun everything, see [`tools/README.md`](../tools/README.md).

| # | Check | Method | Result |
|---|---|---|---|
| 1 | Design rules | KiCad 9.0.7 DRC, all severities (clearance, annular ring, hole/edge clearance, courtyards, silkscreen) | **0 violations, 0 unconnected items** |
| 2 | Netlist by function | `tools/verify.py`: pin **functions** are read from KiCad's symbol libraries (Z84C00, KM62256, 74LS151/00/163) and compared with the pad nets of the board file | **pass** |
| 3 | Z80 pass-through | P1.n ≡ U1.n for all 40 pins, 40 distinct nets | **pass** |
| 4 | SRAM wiring | A0–A13 ↔ Z80 A0–A13, D0–D7 ↔ D0–D7, /OE ↔ /RD, /WE ↔ /WR, A14 = GND, power | **pass** |
| 5 | RAM decoder | logic simulation from the board netlist, all 65 536 addresses × /MREQ = 0/1 | **0 mismatches**, active for 7800–B7FF only |
| 6 | Clock dividers | simulation of both 74x163 from the netlist | ÷5, high for 2 of 5 cycles (sequence 12-13-14-15-0); ÷4, 50 %; both self-starting |
| 7 | **Manufacturing files** | `tools/gerbercheck.py` rasterises F.Cu/B.Cu from the **Gerber files** at 20 µm, joins the layers at every plated hole from the **Excellon** file, labels the copper islands and checks all 193 pads / 48 nets. It runs independently of KiCad's connectivity engine. | **no short, no open**, every pad has a solder-mask opening |
| 8 | Mutation test | an injected copper short (A12–A7) and a wrong expected net (U3.6) | **both detected**, so check 7 works |
| 9 | Drill count | 205 holes = 173 THT pads + 32 vias | **pass** |
| 10 | Archive | Gerber zip is bit-identical to `hardware/fabrication/gerber/` | **pass** |
| 11 | Print scale | outline in the 1:1 PDF measures 71.0 × 46.8 mm; paper fit test in the author's VZ300 | **pass** |
| 12 | Reproducibility | `tools/run.py` + `finalize.py` regenerate the board; all 536 tracks/vias and all pads are identical to the released file | **pass** |

## Design-level reviews (manual)

- **Schematic cross-check against Rhys Weatherley's VZ300 redraw:**
    - SYSCLK goes only to GA008.
    - CPUCLK goes to the Z80 and GA003 pin 28.
    - PALCLK goes to the PAL encoder through 220 Ω and an LC network.
    - GA004 uses no GA008 signal.
- **Timing:**
    - ÷5 feedback path (see theory of operation): HCT is within the worst case at 25 °C, ACT has margin at any temperature.
    - SRAM access margin is about 250 ns on M1.
- **Mechanics:**
    - The outline clears the ROM (left) and GA003 (front). This was checked by paper fit.
    - The plug and socket rows are offset by 2.54 mm so the solder joints don't collide.

## Not covered

No desk check covers the following:
- soldering faults,
- defective or out-of-spec parts,
- the pin diameter of the purchased plug strip,
- part heights in your specific case.

The German build guide therefore contains a continuity table to run **before** the first power-on, and a scope-based bring-up sequence.
