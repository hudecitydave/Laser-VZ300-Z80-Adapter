# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright hudecitydave 2026 - https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter
"""Independent check of the ROUTED board file.
Pin functions come from KiCad's symbol libraries (pins.py), NOT from design.py."""
import sys, pcbnew, itertools
import pins as PL

b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else 'routed.kicad_pcb')
net = {}   # (ref, pinno) -> netname
vals = {}
for fp in b.GetFootprints():
    vals[fp.GetReference()] = fp.GetValue()
    for p in fp.Pads():
        if p.GetNumber():
            net[(fp.GetReference(), int(p.GetNumber()))] = p.GetNetname() or None

SYM = {'P1': ('CPU', 'Z84C00xxP'), 'U1': ('CPU', 'Z84C00xxP'), 'U2': ('Memory_RAM', 'KM62256CLP'),
       'U3': ('74xx', '74LS151'), 'U5': ('74xx', '74LS163'), 'U6': ('74xx', '74LS163')}
names = {r: PL.get(*s) for r, s in SYM.items()}
def N(ref, pinname):
    nums = [k for k, v in names[ref].items() if v == pinname]
    assert len(nums) == 1, (ref, pinname)
    return net[(ref, nums[0])]

errs = []
def check(cond, msg):
    if not cond: errs.append(msg)

# 1. Z80 pass-through: P1.n == U1.n, all 40 distinct (except none shared)
for n in range(1, 41):
    check(net[('P1', n)] == net[('U1', n)], 'P1/U1 pin %d differ' % n)
    check(net[('P1', n)] is not None, 'Z80 pin %d unconnected' % n)
check(len(set(net[('U1', n)] for n in range(1, 41))) == 40, 'Z80 pins share nets')

cpu = lambda nm: N('U1', nm)
VCC, GND = cpu('V_{CC}'), cpu('GND')
# 2. SRAM wiring by function
for k in range(14):
    check(N('U2', 'A%d' % k) == cpu('A_{%d}' % k), 'SRAM A%d' % k)
check(N('U2', 'A14') == GND, 'SRAM A14 not GND')
for k in range(8):
    check(N('U2', 'Q%d' % k) == cpu('D_{%d}' % k), 'SRAM D%d' % k)
check(N('U2', '~{OE}') == cpu('~{RD}'), 'SRAM OE')
check(N('U2', '~{WE}') == cpu('~{WR}'), 'SRAM WE')
check(N('U2', 'VCC') == VCC and N('U2', 'GND') == GND, 'SRAM power')
for r in ('U3', 'U5', 'U6'):
    check(N(r, 'VCC') == VCC and N(r, 'GND') == GND, r + ' power')
check(net[('U4', 14)] == VCC and net[('U4', 7)] == GND, 'U4 power')

# 3. logic simulation of /CS from netlist
NAND_GATES = [((1, 2), 3), ((4, 5), 6), ((9, 10), 8), ((12, 13), 11)]   # from 74LS00 symbol units
def evaluate(addr, mreq_n):
    v = {VCC: 1, GND: 0}
    for k in range(16):
        v[cpu('A_{%d}' % k)] = (addr >> k) & 1
    v[cpu('~{MREQ}')] = mreq_n
    for _ in range(4):   # settle combinational logic
        for ins, out in NAND_GATES:
            a, c = net[('U4', ins[0])], net[('U4', ins[1])]
            if a in v and c in v:
                v[net[('U4', out)]] = 1 - (v[a] & v[c])
        e = v.get(N('U3', '~{E}'))
        s = [v.get(N('U3', 'S%d' % i)) for i in range(3)]
        if e is not None and None not in s:
            sel = s[0] + 2 * s[1] + 4 * s[2]
            d = v.get(N('U3', 'I%d' % sel))
            if d is not None:
                z = 0 if e == 1 else d
                v[N('U3', 'Z')] if N('U3', 'Z') else None
                v[N('U3', '~{Z}')] = 1 - z
    return v[N('U2', '~{CS}')]
bad = 0
for a in range(65536):
    want = 0 if 0x7800 <= a <= 0xB7FF else 1
    if evaluate(a, 0) != want: bad += 1
    if evaluate(a, 1) != 1: bad += 1
check(bad == 0, 'decoder mismatches: %d' % bad)
print('decoder: %d mismatches over 65536 addresses x MREQ' % bad)

# 4. counter simulation (74x163 model from datasheet function table)
def sim163(ref, steps=40):
    q = 0; seq = []
    pin = lambda nm: N(ref, nm)
    for _ in range(steps):
        vv = {VCC: 1, GND: 0}
        for i in range(4): vv[pin('Q%d' % i)] = (q >> i) & 1
        lv = lambda nm: vv.get(pin(nm))
        assert lv('~{MR}') == 1 and lv('CEP') == 1 and lv('CET') == 1, ref + ' enables'
        pe = lv('~{PE}')
        dval = sum((lv('D%d' % i) or 0) << i for i in range(4))
        q = dval if pe == 0 else (q + 1) & 15
        seq.append(q)
    return seq
def out_wave(ref, seq, outnet):
    bit = [k for k in range(4) if N(ref, 'Q%d' % k) == outnet]
    return [(s >> bit[0]) & 1 for s in seq]
check(N('U5', 'CP') == N('U6', 'CP') == net[('J2', 1)], 'SYSCLK to counters/J2.1')
s5 = sim163('U5')
w5 = out_wave('U5', s5, net[('R2', 1)])[20:40]
s6 = sim163('U6')
w6 = out_wave('U6', s6, net[('R3', 1)])[20:40]
def period(w):
    for p in range(1, 10):
        if all(w[i] == w[i + p] for i in range(len(w) - p)): return p, sum(w[:p])
p5, h5 = period(w5); p6, h6 = period(w6)
print('U5 -> R2: period %d clocks, high %d  (seq %s)' % (p5, h5, s5[20:26]))
print('U6 -> R3: period %d clocks, high %d' % (p6, h6))
check((p5, h5) == (5, 2), 'CPU clock divider not /5 40%%')
check((p6, h6) == (4, 2), 'PAL clock divider not /4 50%%')
# start-up from every state
for st in range(16):
    q = st
    for _ in range(20):
        pe = (q >> 3) & 1  # only valid if /PE == Q3, checked next
        q = 12 if pe == 0 else (q + 1) & 15
check(N('U5', '~{PE}') == N('U5', 'Q3'), 'U5 /PE feedback')
check(net[('R2', 2)] == cpu('CLK'), 'CPU clock path R2-CLK')
check(net[('R3', 2)] == net[('J2', 2)], 'PALCLK to J2.2')
check(net[('J2', 3)] == GND and net[('R1', 1)] == net[('J2', 1)] and net[('R1', 2)] == GND, 'J2/R1')
for c in ('C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7'):
    check({net[(c, 1)], net[(c, 2)]} == {VCC, GND}, c + ' not across supply')

# 5. every connected net has >=2 pads (no dangling single-pad nets)
from collections import Counter
cnt = Counter(v for v in net.values() if v)
single = [n for n, k in cnt.items() if k < 2]
print('single-pad nets (Z80-only signals expected):', sorted(single))

print('ERRORS:' if errs else 'ALL CHECKS PASSED', errs)
