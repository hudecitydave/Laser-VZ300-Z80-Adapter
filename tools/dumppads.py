# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright hudecitydave 2026 - https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter
import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1]); out = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        q = p.GetPosition()
        out.append([fp.GetReference() + '.' + p.GetNumber(), p.GetNetname(), pcbnew.ToMM(q.x), -pcbnew.ToMM(q.y),
                    p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH, p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu)])
json.dump(out, open(sys.argv[2], 'w'))
print(len(out), 'pads')
