# SPDX-License-Identifier: CERN-OHL-S-2.0
KC="/c/Program Files/KiCad/9.0/bin/kicad-cli.exe"
"$KC" pcb drc --format json --severity-all -o drc.json ${1:-routed.kicad_pcb} >/dev/null
"/c/Program Files/KiCad/9.0/bin/python.exe" -c "
import json,collections
d=json.load(open('drc.json'))
c=collections.Counter((v['severity'],v['type']) for v in d['violations'])
print('violations',dict(c)); print('unconnected',len(d['unconnected_items']))
for v in d['violations']:
  if v['severity']=='error': print(' ',v['type'],v['description'][:90],[i['description'][:50] for i in v['items']])
"
