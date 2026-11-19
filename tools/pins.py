# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright hudecitydave 2026 - https://github.com/hudecitydave/Laser-VZ300-Z80-Adapter
import re, sys
S = r"C:/Program Files/KiCad/9.0/share/kicad/symbols/"
TOK = re.compile(r'\(|\)|"[^"]*"|[^\s()]+')

def parse(t, i=0):
    out = []
    while i < len(t):
        x = t[i]
        if x == '(':
            sub, i = parse(t, i + 1); out.append(sub)
        elif x == ')':
            return out, i + 1
        else:
            out.append(x[1:-1] if x.startswith('"') else x); i += 1
    return out, i

cache = {}
def lib(n):
    if n not in cache:
        cache[n] = parse(TOK.findall(open(S + n + '.kicad_sym', encoding='utf8').read()))[0][0]
    return cache[n]

def find(l, name):
    for e in l:
        if isinstance(e, list) and e[0] == 'symbol' and e[1] == name:
            return e

def pins(e, acc):
    for x in e:
        if isinstance(x, list):
            if x[0] == 'pin':
                nm = [y for y in x if isinstance(y, list) and y[0] == 'name'][0][1]
                nu = [y for y in x if isinstance(y, list) and y[0] == 'number'][0][1]
                acc[int(nu)] = nm
            else:
                pins(x, acc)

def get(l, n):
    L = lib(l); e = find(L, n)
    ext = [x for x in e if isinstance(x, list) and x[0] == 'extends']
    if ext:
        e = find(L, ext[0][1])
    acc = {}; pins(e, acc)
    return acc

if __name__ == '__main__':
    for a in sys.argv[1:]:
        l, n = a.split(':')
        acc = get(l, n)
        print(n, ' '.join(f'{k}:{acc[k]}' for k in sorted(acc)))
