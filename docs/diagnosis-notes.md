# Diagnosis notes (lessons learned)

These are notes from rescuing a dead VZ300 / Laser 310. Take them as experience from one machine, not as general rules.

## Symptoms of missing program RAM

Beep, about 5 s of flicker, then a screen full of block graphics.

The CPU crashes early and runs random code. Random writes to the **6800H latch** produce all three effects:
- speaker bits → beep,
- background colour bit → flicker,
- graphics-mode bit → block graphics.

## The cartridge dead test needs RAM

A dead test burned into a cartridge or the BennVenn SD-loader EEPROM at 4000H **cannot diagnose missing RAM**. The VZ system ROM (V2.0) does this at reset:

| Address | Action |
|---|---|
| 0000 | `DI`, `XOR A`, `LD (6800H),A`, `JP 0674H` |
| 0674 | `LDIR`: copies the RAM vectors to **7800H** |
| 00AD | `LD SP,79F8H`: stack in program RAM, then several `CALL`s |
| 068D | only now checks 4000H for the cartridge signature `AA 55 E7 18` |

Without working RAM at 7800H, the ROM crashes on its first `RET`, long before the cartridge runs.
Use a dead test burned as the **system ROM** instead, for example Rhys Weatherley's VZ200/VZ300 dead test. It runs without RAM and reports RAM bits D0–D7 individually.

## Why the "62256 on the GA008 /CAS line" hack failed here

An earlier attempt used GA008's own /CAS as the chip select for a 62256 wired into the empty DRAM sockets.

- **Why it should have worked:** /CAS is active only in 7800–B7FF and never during refresh, so on paper it is a perfect /CE.
- **What happened:** the machine crashed exactly as described above. That fits a GA008 whose DRAM decoder is also defective.
- **The fix:** stop relying on GA008 at all, which is what this adapter does.

## VZ200 vs VZ300

| | VZ200 | VZ300 / Laser 310 |
|---|---|---|
| Program RAM | 6116 SRAM, 7800–8FFF | 8× 4116 DRAM via GA008, 7800–B7FF |
| GA008 | none | DRAM controller + clock dividers |
| This adapter | **does not apply** | applies |
