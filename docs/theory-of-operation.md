# Theory of operation

## 1. What GA008 does in the VZ300

GA008 is U10 / "GA3" in Rhys Weatherley's redrawn schematic. It is a 40-pin VTech gate array with two jobs.

| Function | Pins | Notes |
|---|---|---|
| Address inputs | A0–A15 (34, 32, 30, 28, 26, 24, 22, 35, 36, 37, 38, 39, 1, 2, 3, 4) | |
| Control inputs | /RESET 5, /RFSH 6, /WR 8, /RD 9, /MREQ 10, /IORQ 13, D0 12, D1 11 | D0/D1 with /IORQ feed an internal register used only in 64 K mode |
| Mode | 16/64 pin 7 (tied to +5 V = 16 K), CLKSEL pin 17 (GND) | |
| DRAM outputs | MA0–MA7 (33, 31, 29, 27, 25, 23, 21, 19), /CAS 18 | go only to the eight 4116 DRAMs; /RAS = /MREQ directly |
| Clock input | SYSCLK pin 14 | 17.734 MHz from U9C (74LS04 oscillator) |
| Clock outputs | PALCLK pin 15 (÷4, 4.434 MHz), CPUCLK pin 16 (÷5, 3.547 MHz) | |
| Supply | VCC 40, GND 20 | |

**Where the clocks go** (schematic sheets 1, 6, 7):

- **CPUCLK:** Z80 pin 6 (with a 3K3 pull-up R15) and **GA003 pin 28**. GA003 derives VIDCLK for the video chip from it.
- **PALCLK:** R33 220 Ω → L2 3.3 µH → LC network → TBA520 reference inputs, the PAL colour subcarrier.
- **SYSCLK:** goes only to GA008.

So with GA008 removed, the board needs exactly three things from the adapter:
- RAM at 7800–B7FF,
- CPUCLK on the Z80 net,
- PALCLK into the old pad 15.

The MA lines and /CAS go only to the DRAMs and are no longer needed.

## 2. Memory map (16 K configuration)

| Range | Device |
|---|---|
| 0000–3FFF | System ROM (U12) |
| 4000–67FF | Cartridge / expansion |
| 6800–6FFF | Latch / keyboard / I/O (GA004) |
| 7000–77FF | Video RAM |
| **7800–B7FF** | **Program RAM: 16 KB, GA008 + 8× 4116 originally, now the adapter's 62256** |
| B800–FFFF | Free (e.g. BennVenn SD loader RAM, port 3AH = 1) |

The 62256 uses A0–A13 directly. A14 is tied to GND, so only the lower 16 KB is used. /OE = /RD and /WE = /WR.

## 3. RAM decoder

`/CE = 0` ⇔ `/MREQ = 0` and the address is in 7800–B7FF.

Block 7800–B7FF in terms of A15…A11 (2 KB blocks): `01111` and `10000 … 10110`.

Implementation with a 74HCT151 (8:1 mux), select S2..S0 = A15, A14, A13, strobe /E = /MREQ, output /Z → 62256 /CE:

| S (A15 A14 A13) | Range | Data input | Driven by |
|---|---|---|---|
| 011 (3) | 6000–7FFF | I3 = A12·A11 (7800–7FFF only) | 74HCT00: NAND then NAND-as-inverter |
| 100 (4) | 8000–9FFF | I4 = 1 | VCC |
| 101 (5) | A000–BFFF | I5 = NAND(A12, A11) (A000–B7FF only) | 74HCT00 |
| others | – | 0 | GND |

**Why /RFSH is not needed.** During a refresh cycle /MREQ is low, but /RD and /WR are both high. The SRAM may be selected, yet it neither drives the bus (/OE high) nor writes (/WE high).

**I/O cycles.** IN/OUT put B or A on the upper address byte. Gating with /MREQ keeps the SRAM off the bus in I/O cycles.

**Timing.** The tightest case is the M1 opcode fetch at 3.547 MHz.
- /CE is valid about 40 ns after /MREQ (HCT151 /E→/Z plus margin).
- That leaves about 250 ns until the data must be valid at the rising edge of T3. A 55–80 ns 62256 has ample margin.
- Writes end on the rising edge of /WR while /CE is still active, and the data is held by the Z80 past /WR.

## 4. Clock dividers

### ÷4 (PALCLK, U6)

A free-running 74x163 (P inputs unused, /PE = 1). Output Q1 toggles every 2 clocks: 4.434 MHz with a 50 % duty cycle.
It drives J2.2 through 33 Ω, and from there the old GA008 pad 15 → R33 220 Ω → PAL filter.

### ÷5 (CPUCLK, U5)

A synchronous 74x163 with **/PE = Q3** and parallel data **P3..P0 = 1100 (12)**:

| Count | 12 | 13 | 14 | 15 | 0 | → load 12 |
|---|---|---|---|---|---|---|
| Q1 (output) | 0 | 0 | 1 | 1 | 0 | |

- **Period and duty cycle:** 5 SYSCLK cycles (282 ns). High for 2 cycles (112.8 ns), low for 3 cycles (169.2 ns).
- **Start-up:**
    - States 1–7 have Q3 = 0, so they load 12 on the next clock.
    - States 8–11 count up into the loop.
    - The divider is therefore self-starting.
- **Critical path:** CP → Q3 → /PE must be ready before the next SYSCLK edge, 56.4 ns later. Worst case at 4.5 V and 50 pF:

| Device | tpd CP→Q | tsu /PE | Sum | |
|---|---|---|---|---|
| CD74HCT163 (TI), 25 °C | 39 ns | 12 ns | 51 ns | OK |
| CD74HCT163 (TI), 85 °C | 49 ns | 15 ns | 64 ns | not guaranteed |
| 74ACT163, 25 °C | ≤ 10 ns | ≤ 10 ns | ≤ 20 ns | large margin |

In the adapter, Q3 drives a single input (about 10 pF) at 5 V. The TI datasheet gives 16 ns typical at 15 pF, so HCT works comfortably at room temperature. Choose ACT if you want datasheet-guaranteed margin over temperature.
Both families accept the TTL-level SYSCLK from the 74LS04.

Output Q1 → R2 33 Ω → Z80 pin 6 (top socket and plug pin 6). That drives the main board's CPUCLK net, including GA003 pin 28.
**GA008 must be removed**, otherwise two outputs drive the same net.

**Z80 clock spec.** At 3.55 MHz, both clock phases are close to the NMOS Z80/Z80A minimum pulse widths.
The original GA008 also divided by 5, and the machine ran fine on the original D780C.
If you are in doubt, a CMOS Z84C0006 removes the concern.

## 5. Mechanics

- **Plug (P1):** two 1×20 turned-pin strips. They sit in the same footprint as the original Z80 and plug into the main board's (machined) Z80 socket.
- **Top socket (U1):** offset by **2.54 mm towards the rear**.
    - This keeps its bottom solder joints clear of the plug's plastic carriers.
    - Each Z80 pin n is a short track from P1.n to U1.n.
- **Outline:**
    - It ends 2.9 mm left of Z80 pin 1, which clears the ROM next to the Z80.
    - It ends 1.3 mm in front of the pin 1–20 row, which clears GA003.
    - It extends 30 mm to the rear and about 20 mm to the right, over the empty GA008 position.
- **Underside:** sits about 6.5 mm above the main board. Trim all leads on the bottom to ≤ 1.5 mm.

## 6. Identifying the GA008 pads after removal

Don't count pins from a photo. Measure instead:

- the pad with continuity to **Z80 socket pin 6** is **pad 16** (CPUCLK),
- its neighbours towards pin 1 are **pad 15** (PALCLK) and **pad 14** (SYSCLK),
- check: pad 14 has continuity to **U9 (74LS04) pin 6**.

Wire J2.1 → pad 14 and J2.2 → pad 15. J2.3 is GND, for example for a twisted-pair return.
