# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright hudecitydave 2026 - https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter
import pcbnew, sys
from design import W, H, K, XMIN, YMIN

b = pcbnew.LoadBoard('routed.kicad_pcb')
def V(x, y):
    X, Y = K(x, y); return pcbnew.VECTOR2I(pcbnew.FromMM(X), pcbnew.FromMM(Y))

gnd = b.FindNet('GND')
for layer, prio in ((pcbnew.B_Cu, 0), (pcbnew.F_Cu, 1)):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(gnd); z.SetAssignedPriority(prio)
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((XMIN + 0.3, YMIN + 0.3), (W - 0.3, YMIN + 0.3), (W - 0.3, H - 0.3), (XMIN + 0.3, H - 0.3)):
        ol.Append(V(x, y))
    z.SetLocalClearance(pcbnew.FromMM(0.3))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.3))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)

def text(s, x, y, layer, h=1.0, rot=0, just='c'):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(h), pcbnew.FromMM(h)))
    t.SetTextThickness(pcbnew.FromMM(0.15 if h >= 1 else 0.12))
    t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    if just == 'l': t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    b.Add(t)

F, B = pcbnew.F_SilkS, pcbnew.B_SilkS
# top side
text('GND', 71.402, 2.85, F, 0.8)
# bottom side (mirrored, readable from below)
text('VZ300 / LASER 310 Z80-ADAPTER v1.2', 22.5, 38.4, B, 1.1)
text('NUR VZ300 - NICHT VZ200!', 22.5, 36.2, B, 1.0)
text('J2: 1=SYSCLK <- GA008 Pad 14', 22.5, 34.0, B, 0.9)
text('2=PALCLK -> GA008 Pad 15   3=GND', 22.5, 32.4, B, 0.9)
text('GA008 MUSS AUSGELOETET SEIN!', 22.5, 30.2, B, 0.9)
text('PIN 1 = eckiges Pad vorne links', 22.5, 12.0, B, 0.9)

for ref, num in (('U2', '14'), ('U2', '1'), ('U3', '13'), ('J2', '3'), ('R1', '2')):          # pads where thermal spokes would be starved
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNumber() == num:
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
REFPOS = {'C1': (35.4, 23.15, 0), 'U2': (22.0, 33.7, 0), 'U1': (30.0, 12.5, 0), 'J2': (71.402, 12.9, 0),
          'U3': (46.0, 34.0, 90), 'U4': (56.67, 35.0, 90), 'U5': (67.34, 34.0, 90),
          'C2': (6.5, 44.5, 0), 'C7': (11.0, 44.3, 0), 'C3': (46.0, 44.5, 0), 'C4': (56.67, 44.5, 0), 'C5': (67.34, 44.5, 0)}
for ref, (x, y, r) in REFPOS.items():
    f = b.FindFootprintByReference(ref).Reference()
    f.SetPosition(V(x, y)); f.SetTextAngleDegrees(r)
    f.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8))); f.SetTextThickness(pcbnew.FromMM(0.12))
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
pcbnew.SaveBoard('final.kicad_pcb', b)
print('zones filled, saved')
