# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright hudecitydave 2026 - https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter
"""Independent connectivity check of the MANUFACTURING FILES (Gerber + Excellon).
Copper is rasterised from the Gerber files themselves; holes from the drill file.
Only the intended pad->net list and pad positions are taken from the .kicad_pcb."""
import re, sys, math, glob, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

GDIR, PCB = sys.argv[1], sys.argv[2]
RES = 0.02                       # mm per pixel
X0, Y0, X1, Y1 = 95.0, -155.0, 180.0, -95.0   # gerber coordinate window (y = -kicad y)
Wpx, Hpx = int((X1 - X0) / RES), int((Y1 - Y0) / RES)
def px(x, y): return ((x - X0) / RES, (Y1 - y) / RES)

def parse_gerber(path):
    img = Image.new('1', (Wpx, Hpx), 0)
    d = ImageDraw.Draw(img)
    ap = {}; cur = None; x = y = 0.0; region = False; poly = []; pol = 1
    txt = open(path).read()
    for m in re.finditer(r'%ADD(\d+)([A-Za-z]+),?([^*]*)\*%', txt):
        ap[int(m.group(1))] = (m.group(2), [float(v) for v in m.group(3).split('X') if v])
    body = re.sub(r'%[^%]*%', '', txt)
    for cmd in body.split('*'):
        cmd = cmd.strip()
        if not cmd: continue
        if cmd == 'G36': region = True; poly = []; continue
        if cmd == 'G37':
            if len(poly) > 2: d.polygon([px(*p) for p in poly], fill=pol)
            region = False; poly = []; continue
        m = re.match(r'^(?:G01)?D(\d+)$', cmd)
        if m and int(m.group(1)) >= 10: cur = int(m.group(1)); continue
        m = re.match(r'^(?:G01)?(?:X(-?\d+))?(?:Y(-?\d+))?D0([123])$', cmd)
        if not m: continue
        nx = int(m.group(1)) / 1e6 if m.group(1) else x
        ny = int(m.group(2)) / 1e6 if m.group(2) else y
        op = m.group(3)
        if region:
            if op == '2':
                if len(poly) > 2: d.polygon([px(*p) for p in poly], fill=pol)
                poly = [(nx, ny)]
            else:
                if not poly: poly = [(x, y)]
                poly.append((nx, ny))
        elif op == '1':
            kind, pr = ap[cur]; assert kind == 'C', 'stroke with non-circular aperture'
            w = pr[0] / RES
            d.line([px(x, y), px(nx, ny)], fill=pol, width=max(1, int(round(w))))
            for (cx, cy) in ((x, y), (nx, ny)):
                X, Y = px(cx, cy); r = w / 2
                d.ellipse([X - r, Y - r, X + r, Y + r], fill=pol)
        elif op == '3':
            flash(d, ap[cur], nx, ny, pol)
        x, y = nx, ny
    return np.array(img, dtype=bool), ap

def flash(d, a, x, y, pol=1):
    kind, pr = a
    if kind == 'C':
        X, Y = px(x, y); r = pr[0] / 2 / RES
        d.ellipse([X - r, Y - r, X + r, Y + r], fill=pol)
    elif kind == 'R':
        w, h = pr[0], pr[1]
        d.rectangle([px(x - w / 2, y + h / 2), px(x + w / 2, y - h / 2)], fill=pol)
    elif kind == 'O':
        w, h = pr[0], pr[1]
        d.rounded_rectangle([px(x - w / 2, y + h / 2), px(x + w / 2, y - h / 2)], radius=min(w, h) / 2 / RES, fill=pol)
    elif kind == 'RoundRect':
        r = pr[0]; c = [(x + pr[1 + 2 * i], y + pr[2 + 2 * i]) for i in range(4)]
        d.polygon([px(*p) for p in c], fill=pol)
        for i in range(4):
            X, Y = px(*c[i]); R = r / RES
            d.ellipse([X - R, Y - R, X + R, Y + R], fill=pol)
            d.line([px(*c[i]), px(*c[(i + 1) % 4])], fill=pol, width=int(round(2 * r / RES)))
    else:
        raise ValueError('unknown aperture ' + kind)

def parse_drill(path):
    tools = {}; holes = []; t = None
    for line in open(path):
        line = line.strip()
        m = re.match(r'^T(\d+)C([\d.]+)', line)
        if m: tools[int(m.group(1))] = float(m.group(2)); continue
        m = re.match(r'^T(\d+)$', line)
        if m: t = int(m.group(1)); continue
        m = re.match(r'^X(-?[\d.]+)Y(-?[\d.]+)', line)
        if m: holes.append((float(m.group(1)), float(m.group(2)), tools[t]))
    return holes

f = glob.glob(os.path.join(GDIR, '*F_Cu.gtl'))[0]; b = glob.glob(os.path.join(GDIR, '*B_Cu.gbl'))[0]
fm = glob.glob(os.path.join(GDIR, '*F_Mask.gts'))[0]; bm = glob.glob(os.path.join(GDIR, '*B_Mask.gbs'))[0]
dr = glob.glob(os.path.join(GDIR, '*-PTH.drl'))[0]
F, _ = parse_gerber(f); B, _ = parse_gerber(b)
FM, _ = parse_gerber(fm); BM, _ = parse_gerber(bm)
holes = parse_drill(dr)
st = np.ones((3, 3), bool)
LF, nf = ndimage.label(F, structure=st); LB, nb = ndimage.label(B, structure=st)
# union-find over (layer,label)
par = {}
def find(a):
    par.setdefault(a, a)
    while par[a] != a:
        par[a] = par[par[a]]; a = par[a]
    return a
def union(a, c): par[find(a)] = find(c)
def lab(L, x, y):
    X, Y = px(x, y); return int(L[int(round(Y)), int(round(X))])
nohole = 0
for (x, y, dia) in holes:
    a, c = lab(LF, x, y), lab(LB, x, y)
    # plated barrel: sample a ring just outside the hole
    ra = rb = 0
    for k in range(8):
        ang = k * math.pi / 4; rr = dia / 2 + 0.08
        ra = ra or lab(LF, x + rr * math.cos(ang), y + rr * math.sin(ang))
        rb = rb or lab(LB, x + rr * math.cos(ang), y + rr * math.sin(ang))
    if ra and rb: union(('F', ra), ('B', rb))
    else: nohole += 1

import json
pads = [tuple(r) for r in json.load(open(PCB))]
errs = []
net_of_comp = {}
comps_of_net = {}
for name, net, x, y, tht, onF, onB in pads:
    ids = []
    if onF:
        l = lab(LF, x, y); ids.append(find(('F', l)) if l else None)
        if not FM[int(round(px(x, y)[1])), int(round(px(x, y)[0]))]: errs.append('no F mask opening at ' + name)
    if onB:
        l = lab(LB, x, y); ids.append(find(('B', l)) if l else None)
        if not BM[int(round(px(x, y)[1])), int(round(px(x, y)[0]))]: errs.append('no B mask opening at ' + name)
    if None in ids:
        if not tht: errs.append('no copper under pad ' + name); continue
        # THT pad sampled in the hole: use ring
        ids = [i for i in ids if i]
    for i in ids:
        if not net:
            net_of_comp.setdefault(i, set()).add('<NC:' + name + '>')
            continue
        net_of_comp.setdefault(i, set()).add(net)
        comps_of_net.setdefault(net, set()).add(i)
for c, ns in net_of_comp.items():
    real = [n for n in ns if not n.startswith('<NC')]
    if len(set(real)) > 1: errs.append('SHORT between ' + ', '.join(sorted(set(real))))
    if real and any(n.startswith('<NC') for n in ns): errs.append('unconnected pad touches net %s: %s' % (real, ns))
for n, cs in comps_of_net.items():
    if len(cs) > 1: errs.append('OPEN: net %s split into %d copper islands' % (n, len(cs)))
print('copper islands F=%d B=%d, plated holes=%d (%d without copper ring)' % (nf, nb, len(holes), nohole))
print('pads checked: %d, nets: %d' % (len(pads), len(comps_of_net)))
print('GERBER CHECK PASSED' if not errs else 'GERBER CHECK ERRORS:\n  ' + '\n  '.join(errs[:40]))
