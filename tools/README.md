# Design and verification scripts

The board is generated entirely by these scripts, which use the KiCad 9 Python API (`pcbnew`).
The netlist lives in one place, `design.py`. Everything else is derived from it or checks against it.

| Script | Purpose |
|---|---|
| `design.py` | Parts, footprints, placement, pin→net maps, board outline (the single source of truth) |
| `build.py` | Creates the board: footprints, nets, outline, design rules |
| `route.py` | Simple two-layer grid maze router (0.254 mm grid, explicit clearance model) |
| `run.py` | build + route → `routed.kicad_pcb` |
| `finalize.py` | GND zones on both layers, silkscreen, zone fill → `final.kicad_pcb` |
| `drc.sh` | Runs the KiCad CLI DRC and summarises the result |
| `pins.py` | Reads pin names and numbers from KiCad's symbol libraries |
| `verify.py` | Functional netlist check plus decoder and divider simulation, using library pin functions |
| `dumppads.py` | Exports pad positions and nets to JSON (KiCad Python) |
| `gerbercheck.py` | Independent connectivity check of Gerber + Excellon files (system Python with numpy/scipy/Pillow) |

## Requirements

- KiCad 9.0 (scripts tested with 9.0.7, Windows). The paths to `kicad-cli.exe` and KiCad's `python.exe` are set in `drc.sh` and in the commands below; adjust them for your system.
- For `gerbercheck.py`: Python 3 with `numpy`, `scipy` and `Pillow`.

## Regenerate and verify

```bash
KPY="/c/Program Files/KiCad/9.0/bin/python.exe"
KCLI="/c/Program Files/KiCad/9.0/bin/kicad-cli.exe"
cd tools
"$KPY" run.py                       # -> routed.kicad_pcb
"$KPY" finalize.py                  # -> final.kicad_pcb
bash drc.sh final.kicad_pcb         # DRC summary
"$KPY" verify.py final.kicad_pcb    # netlist + logic simulation
"$KCLI" pcb export gerbers --layers F.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,F.Paste,Edge.Cuts --subtract-soldermask -o gerber/ final.kicad_pcb
"$KCLI" pcb export drill --format excellon --excellon-units mm --excellon-separate-th -o gerber/ final.kicad_pcb
"$KPY" dumppads.py final.kicad_pcb pads.json
python gerbercheck.py gerber pads.json
```

The router is deterministic, so the same `design.py` produces the same board.
Visual changes to the released layout should be made with care: the released files in `hardware/` are the ones that were verified.
