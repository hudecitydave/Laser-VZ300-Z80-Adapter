# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright hudecitydave 2026 - https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter
"""Simple 2-layer grid maze router for the VZ300 adapter.
Works in board-local mm (x right, y to rear). Conservative clearances; KiCad DRC is the final judge."""
import heapq, math
import pcbnew
from design import W, H, K, XMIN, YMIN

STEP = 0.254
X0, Y0 = 0.028, 0.214          # grid origin so that DIP pins lie on grid points
CLR = 0.2 + 0.06               # clearance incl. safety margin for grid effects
EDGE = 0.45
HW = {'sig': 0.125, 'pwr': 0.2}
VIA_R, VIA_DRILL = 0.3, 0.3
NX = int((W - X0) / STEP) + 1
NY = int((H - Y0) / STEP) + 1
LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]

def gx(ix): return X0 + ix * STEP
def gy(iy): return Y0 + iy * STEP

def mm(v): return pcbnew.ToMM(v)

# ---------- geometry ----------
def d_seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

class Shape:
    """circle/segment(stadium) with radius, or rotated rect"""
    def __init__(self, kind, **k): self.kind = kind; self.__dict__.update(k)
    def dist(self, x, y):
        if self.kind == 'seg':
            return d_seg(x, y, self.ax, self.ay, self.bx, self.by) - self.r
        # rotated rect centred cx,cy half sizes hx,hy, angle a
        c, s = math.cos(self.a), math.sin(self.a)
        dx, dy = x - self.cx, y - self.cy
        u, v = dx * c + dy * s, -dx * s + dy * c
        eu, ev = abs(u) - self.hx, abs(v) - self.hy
        if eu <= 0 and ev <= 0:
            return max(eu, ev)          # inside: negative
        return math.hypot(max(eu, 0), max(ev, 0))
    def bbox(self, m):
        if self.kind == 'seg':
            return (min(self.ax, self.bx) - self.r - m, min(self.ay, self.by) - self.r - m,
                    max(self.ax, self.bx) + self.r + m, max(self.ay, self.by) + self.r + m)
        R = math.hypot(self.hx, self.hy) + m
        return (self.cx - R, self.cy - R, self.cx + R, self.cy + R)

def pad_shape(p):
    q = p.GetPosition(); x = mm(q.x) - 100; y = 100 + H - mm(q.y)
    sz = p.GetSize(pcbnew.F_Cu) if hasattr(p, 'GetSize') else p.GetSize()
    sx, sy = mm(sz.x), mm(sz.y)
    ang = -math.radians(p.GetOrientationDegrees())   # local y flipped
    sh = p.GetShape(pcbnew.F_Cu) if p.GetShape.__code__.co_argcount > 1 else p.GetShape()
    if sh in (pcbnew.PAD_SHAPE_CIRCLE, pcbnew.PAD_SHAPE_OVAL):
        if abs(sx - sy) < 1e-6:
            return Shape('seg', ax=x, ay=y, bx=x, by=y, r=sx / 2)
        if sx > sy:
            h = (sx - sy) / 2; r = sy / 2; ux, uy = math.cos(ang), math.sin(ang)
        else:
            h = (sy - sx) / 2; r = sx / 2; ux, uy = -math.sin(ang), math.cos(ang)
        return Shape('seg', ax=x - ux * h, ay=y - uy * h, bx=x + ux * h, by=y + uy * h, r=r)
    # rect / roundrect / custom: use the true copper bounding box (all rotations are 0/90/180/270)
    bb = p.GetBoundingBox()
    x0, x1 = mm(bb.GetLeft()) - 100, mm(bb.GetRight()) - 100
    y0, y1 = 100 + H - mm(bb.GetBottom()), 100 + H - mm(bb.GetTop())
    return Shape('rect', cx=(x0 + x1) / 2, cy=(y0 + y1) / 2, hx=(x1 - x0) / 2, hy=(y1 - y0) / 2, a=0.0)

# ---------- router ----------
class Router:
    def __init__(self, board, netclass):
        self.b = board
        self.netclass = netclass          # netname -> 'sig'|'pwr'
        self.netid = {}
        # blocking maps: key (layer, cls) -> list; value 0 free, id owner, -1 multiple
        self.blk = {(l, c): [0] * (NX * NY) for l in (0, 1) for c in ('sig', 'pwr', 'via')}
        self.tracks = []   # (net, layer, ax, ay, bx, by, hw)
        self.vias = []     # (net, x, y)
        self.pads = {}     # net -> list of (layers set, Shape)
        for fp in board.GetFootprints():
            for p in fp.Pads():
                n = p.GetNetname()
                ls = set(i for i, L in enumerate(LAYERS) if p.IsOnLayer(L))
                sh = pad_shape(p)
                nid = self.id(n) if n else -2   # unconnected pads still block
                for l in ls:
                    self.paint(l, sh, nid)
                if n:
                    self.pads.setdefault(n, []).append((ls, sh, fp.GetReference() + '.' + p.GetNumber()))
        # board edge
        for iy in range(NY):
            for ix in range(NX):
                x, y = gx(ix), gy(iy)
                e = min(x - XMIN, y - YMIN, W - x, H - y)
                for l in (0, 1):
                    for c, r in (('sig', EDGE + HW['sig']), ('pwr', EDGE + HW['pwr']), ('via', EDGE + VIA_R)):
                        if e < r:
                            self.blk[(l, c)][iy * NX + ix] = -1

    def id(self, n):
        if n not in self.netid:
            self.netid[n] = len(self.netid) + 1
        return self.netid[n]

    def paint(self, l, sh, nid):
        for c, r in (('sig', CLR + HW['sig']), ('pwr', CLR + HW['pwr']), ('via', CLR + VIA_R)):
            m = self.blk[(l, c)]
            x0, y0, x1, y1 = sh.bbox(r)
            for iy in range(max(0, int((y0 - Y0) / STEP)), min(NY, int((y1 - Y0) / STEP) + 2)):
                for ix in range(max(0, int((x0 - X0) / STEP)), min(NX, int((x1 - X0) / STEP) + 2)):
                    if sh.dist(gx(ix), gy(iy)) < r:
                        k = iy * NX + ix
                        v = m[k]
                        if v == 0: m[k] = nid
                        elif v != nid: m[k] = -1

    def ok(self, l, c, k, nid):
        v = self.blk[(l, c)][k]
        return v == 0 or v == nid

    def terminals(self, net, entry):
        ls, sh, _ = entry
        out = set()
        x0, y0, x1, y1 = sh.bbox(0)
        nid = self.netid[net]
        for iy in range(max(0, int((y0 - Y0) / STEP)), min(NY, int((y1 - Y0) / STEP) + 2)):
            for ix in range(max(0, int((x0 - X0) / STEP)), min(NX, int((x1 - X0) / STEP) + 2)):
                if sh.dist(gx(ix), gy(iy)) <= -0.05:
                    for l in ls:
                        out.add((l, iy * NX + ix))
        return out

    def search(self, net, src, dst, cls):
        nid = self.netid[net]
        dist = {}
        prev = {}
        pq = []
        for s in src:
            dist[s] = 0; heapq.heappush(pq, (0, s))
        tx = [(k % NX, k // NX) for (_, k) in dst]
        while pq:
            d, s = heapq.heappop(pq)
            if d > dist.get(s, 1e18): continue
            if s in dst:
                path = [s]
                while s in prev:
                    s = prev[s]; path.append(s)
                return path[::-1]
            l, k = s
            ix, iy = k % NX, k // NX
            for dx, dy, cost in ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.42),(1,-1,1.42),(-1,1,1.42),(-1,-1,1.42)):
                jx, jy = ix + dx, iy + dy
                if not (0 <= jx < NX and 0 <= jy < NY): continue
                kk = jy * NX + jx
                if not self.ok(l, cls, kk, nid): continue
                if dx and dy and not (self.ok(l, cls, iy * NX + jx, nid) and self.ok(l, cls, jy * NX + ix, nid)):
                    continue   # no diagonal corner cutting
                t = (l, kk); nd = d + cost + (0.3 if l == 1 else 0)
                if nd < dist.get(t, 1e18):
                    dist[t] = nd; prev[t] = s; heapq.heappush(pq, (nd, t))
            # via
            if self.ok(0, 'via', k, nid) and self.ok(1, 'via', k, nid):
                t = (1 - l, k); nd = d + 12
                if nd < dist.get(t, 1e18):
                    dist[t] = nd; prev[t] = s; heapq.heappush(pq, (nd, t))
        return None

    def commit(self, net, path, cls):
        nid = self.netid[net]; hw = HW[cls]
        segs = []
        i = 0
        while i < len(path) - 1:
            l, k = path[i]
            if path[i + 1][0] != l:
                x, y = gx(k % NX), gy(k // NX)
                self.vias.append((net, x, y))
                for L in (0, 1):
                    self.paint(L, Shape('seg', ax=x, ay=y, bx=x, by=y, r=VIA_R), nid)
                i += 1; continue
            j = i
            dx = path[j + 1][1] % NX - k % NX; dy = path[j + 1][1] // NX - k // NX
            while j + 1 < len(path) and path[j + 1][0] == l and \
                    path[j + 1][1] % NX - path[j][1] % NX == dx and path[j + 1][1] // NX - path[j][1] // NX == dy:
                j += 1
            a, bk = path[i][1], path[j][1]
            seg = (net, l, gx(a % NX), gy(a // NX), gx(bk % NX), gy(bk // NX), hw)
            self.tracks.append(seg)
            self.paint(l, Shape('seg', ax=seg[2], ay=seg[3], bx=seg[4], by=seg[5], r=hw), nid)
            i = j
        return set(path)

    def add_track(self, net, l, ax, ay, bx, by, cls):
        nid = self.id(net); hw = HW[cls]
        self.tracks.append((net, l, ax, ay, bx, by, hw))
        self.paint(l, Shape('seg', ax=ax, ay=ay, bx=bx, by=by, r=hw), nid)

    def route_net(self, net, groups=None):
        cls = self.netclass.get(net, 'sig')
        ents = self.pads[net]
        terms = [self.terminals(net, e) for e in ents]
        if groups:   # list of index-groups already connected
            merged = []
            used = set()
            for g in groups:
                s = set()
                for i in g: s |= terms[i]; used.add(i)
                merged.append(s)
            for i, t in enumerate(terms):
                if i not in used: merged.append(t)
            terms = merged
        for i, t in enumerate(terms):
            if not t:
                return 'no terminal cells for %s pad %s' % (net, ents[i][2] if not groups else i)
        tree = set(terms[0]); rest = terms[1:]
        while rest:
            dst = set().union(*rest)
            path = self.search(net, tree, dst, cls)
            if path is None:
                return 'FAILED %s (%d groups left)' % (net, len(rest))
            tree |= self.commit(net, path, cls)
            end = path[-1]
            for t in rest:
                if end in t:
                    tree |= t; rest.remove(t); break
        return None

    def emit(self):
        b = self.b
        nets = {n.GetNetname(): n for n in [b.FindNet(nm) for nm in self.netid] if n}
        for net, l, ax, ay, bx, by, hw in self.tracks:
            if (ax, ay) == (bx, by): continue
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(K(ax, ay)[0]), pcbnew.FromMM(K(ax, ay)[1])))
            t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(K(bx, by)[0]), pcbnew.FromMM(K(bx, by)[1])))
            t.SetWidth(pcbnew.FromMM(2 * hw)); t.SetLayer(LAYERS[l]); t.SetNet(nets[net]); b.Add(t)
        for net, x, y in self.vias:
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(K(x, y)[0]), pcbnew.FromMM(K(x, y)[1])))
            v.SetWidth(pcbnew.FromMM(2 * VIA_R)); v.SetDrill(pcbnew.FromMM(VIA_DRILL))
            v.SetNet(nets[net]); b.Add(v)
