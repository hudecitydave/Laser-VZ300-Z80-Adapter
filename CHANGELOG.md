# Changelog

## Planned for the next PCB revision (v1.3)
- Bottom silkscreen: source location URL `github.com/hudecitydave/Laser-VZ300-Z80-Adapter` (CERN-OHL-S v2 section 4).

## Unreleased
- First board built: CPU, ÷5/÷4 clocks and 62256 RAM confirmed working in a VZ300; video-RAM fault on the test machine under investigation.
- Licence: CERN-OHL-S v2 (hardware, docs, tools); firmware/deadtest stays MIT. Copyright hudecitydave.
- Repository renamed to Laser-VZ300-Z80-Adapter.

## v1.2 – 2026-11-16 (current, boards ordered)
- All logic ICs in DIP (74HCT151, 74HCT00, 2× 74HCT163/74ACT163); board 71 × 46.8 mm.
- Board extends over the empty GA008 position; left edge clears the ROM, front edge 1.3 mm before the Z80 pin row (GA003 clearance).
- GA008 is always removed: CPU clock is driven onto the Z80 CLK net (also GA003 pin 28), no jumper.
- Independent Gerber/drill connectivity check with mutation test added to the verification.

## v1.1 – 2026-11-16 (not built)
- SOIC logic, 60 × 48 mm; GA008-removal only. Superseded: left edge overlapped the ROM area, SOIC ACT parts hard to source.

## v1.0 – 2026-11-16 (not built)
- First SOIC version with optional "keep GA008 clocks" jumper.
