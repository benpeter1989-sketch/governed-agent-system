#!/usr/bin/env python3
import pathlib,sys
line=sys.argv[1]; rows=[l.split('|') for l in pathlib.Path('delivery-registry.md').read_text().splitlines() if l and l[0].isdigit()]
r=line.split('|'); rank={'REJECTED':0,'CONFORMANCE':1,'DELIVERY':2}
by={x[1]:x for x in rows}
if 'corrects=' in line:
 t=line.split('corrects=')[1].split()[0]
 if t not in by or rank.get(r[5],-1)>rank.get(by[t][5],-1): print('REJECT upgrade/dangling'); sys.exit(1)
if r[5]=='DELIVERY' and not all(k in line for k in ('v0_hash=','v1_hash=','reviewer=','sign=')): print('REJECT untraced DELIVERY'); sys.exit(1)
if r[1] in by: print('REJECT duplicate id'); sys.exit(1)
if 'sign=' in line and line.split('sign=')[1].split()[0] not in ('專案維護者','downstream','objective'): print('REJECT sign'); sys.exit(1)
if 'reviewer=' in line and line.split('reviewer=')[1].split()[0] not in ('ok','none-needed','reject'): print('REJECT reviewer'); sys.exit(1)
pathlib.Path('delivery-registry.md').open('a').write(line+'\n'); print('APPENDED')
