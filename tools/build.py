# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright hudecitydave 2026 - https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter
import pcbnew, sys
from design import *

def mm(v): return pcbnew.FromMM(v)
def V(x, y): return pcbnew.VECTOR2I(mm(x), mm(y))

def build():
    b = pcbnew.BOARD()
    nets = {}
    def net(n):
        if n not in nets:
            ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
        return nets[n]
    for ref, lib, fpn, x, y, rot, pinmap, val in PARTS:
        fp = pcbnew.FootprintLoad(FPL + lib + '.pretty', fpn)
        fp.SetReference(ref); fp.SetValue(val)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(V(*K(x, y)))
        if ref == 'P1':
            # plug: pads only (no courtyard/silk, it sits under U1)
            for g in list(fp.GraphicalItems()):
                g.SetLayer(pcbnew.Dwgs_User) if g.GetLayer()!=pcbnew.F_CrtYd else g.SetLayer(pcbnew.User_9)
            [f.SetVisible(False) for f in fp.GetFields()]
        [f.SetVisible(False) for f in fp.GetFields() if f.GetName()=='Value']
        b.Add(fp)
        for p in fp.Pads():
            num = p.GetNumber()
            if not num:
                continue
            n = pinmap.get(int(num))
            if n is None:
                if not (p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD):
                    pass
                continue
            p.SetNet(net(n))
    # outline with 1 mm corner chamfer-free rectangle
    pts = [K(XMIN, YMIN), K(W, YMIN), K(W, H), K(XMIN, H)]
    for i in range(4):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*pts[i])); s.SetEnd(V(*pts[(i + 1) % 4]))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
    ds = b.GetDesignSettings()
    ds.m_TrackMinWidth = mm(0.2); ds.m_MinClearance = mm(0.2)
    ds.m_ViasMinSize = mm(0.6); ds.m_MinThroughDrill = mm(0.3)
    ds.m_CopperEdgeClearance = mm(0.4); ds.m_HoleToHoleMin = mm(0.25)
    return b, nets

if __name__ == '__main__':
    b, nets = build()
    for fp in b.GetFootprints():
        for p in fp.Pads():
            q = p.GetPosition()
            print(fp.GetReference(), p.GetNumber(), round(pcbnew.ToMM(q.x) - 100, 2),
                  round(100 + H - pcbnew.ToMM(q.y), 2), p.GetNetname())
    pcbnew.SaveBoard(sys.argv[1] if len(sys.argv) > 1 else 'unrouted.kicad_pcb', b)
