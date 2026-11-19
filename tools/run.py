# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright hudecitydave 2026 - https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter
import pcbnew, sys, time
from design import *
from build import build
import route as R

order = sys.argv[1:]  # optional priority nets
b, nets = build()
cls = {'VCC': 'pwr', 'GND': 'pwr'}
r = R.Router(b, cls)
# P1.n <-> U1.n links (straight, front layer)
def ctr(s):
    return ((s.ax+s.bx)/2, (s.ay+s.by)/2) if s.kind=='seg' else (s.cx, s.cy)
for n, net in Z80_PINS.items():
    a = [e for e in r.pads[net] if e[2] == 'P1.%d' % n][0][1]
    c = [e for e in r.pads[net] if e[2] == 'U1.%d' % n][0][1]
    ca, cc = ctr(a), ctr(c)
    r.add_track(net, 0, ca[0], ca[1], cc[0], cc[1], cls.get(net, 'sig'))
def groups(net):
    ents = r.pads[net]; g = []
    for n, nn in Z80_PINS.items():
        if nn != net: continue
        i = [k for k, e in enumerate(ents) if e[2] in ('P1.%d' % n, 'U1.%d' % n)]
        g.append(i)
    return g or None
def span(net):
    xs = [e[1].bbox(0)[0] for e in r.pads[net]] + [e[1].bbox(0)[2] for e in r.pads[net]]
    ys = [e[1].bbox(0)[1] for e in r.pads[net]] + [e[1].bbox(0)[3] for e in r.pads[net]]
    return (max(xs) - min(xs)) + (max(ys) - min(ys))
allnets = [n for n in r.pads if len(r.pads[n]) > 1 or groups(n)]
sig = sorted([n for n in allnets if n not in cls], key=span)
sig = [n for n in order if n in sig] + [n for n in sig if n not in order]
seq = sig + ['VCC', 'GND']
fails = []
t0 = time.time()
for n in seq:
    if len(r.pads[n]) < 2: continue
    e = r.route_net(n, groups(n))
    if e: fails.append(n); print(e)
print('routed in %.1fs, fails:' % (time.time() - t0), fails)
r.emit()
pcbnew.SaveBoard('routed.kicad_pcb', b)
