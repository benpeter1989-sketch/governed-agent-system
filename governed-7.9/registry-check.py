#!/usr/bin/env python3
import pathlib,sys
rows=[l.split('|') for l in pathlib.Path('delivery-registry.md').read_text().splitlines() if l and l[0].isdigit()]
bad=[r[1] for r in rows if len(r)>9 and r[5] in ('PASS','DELIVERY') and 'preregistered' in r[9]]
ids={r[1] for r in rows}
corrected={x.split('corrects=')[1].split()[0] for r in rows for x in r if 'corrects=' in x}
dangling=sorted(corrected-ids)
nohash=[r[1] for r in rows if len(r)>5 and r[5]=='CONFORMANCE' and not ('v0_hash=' in '|'.join(r) and 'v1_hash=' in '|'.join(r))]
orig=list(rows); rows=[r for r in rows if r[1] not in corrected]
denom=sum(1 for r in rows if len(r)>5 and r[5]=='DELIVERY')
closed=sum(1 for r in rows if len(r)>5 and r[5] in ('DELIVERY','CONFORMANCE'))
rank={'REJECTED':0,'CONFORMANCE':1,'DELIVERY':2}
byid={r[1]:r for r in orig}
upgrade=[r[1] for r in rows for x in r if 'corrects=' in x and x.split('corrects=')[1].split()[0] in byid and rank.get(r[5],-1)>rank.get(byid[x.split('corrects=')[1].split()[0]][5],-1)]
untraced=[r[1] for r in rows if r[5]=='DELIVERY' and not all(k in '|'.join(r) for k in ('v0_hash=','v1_hash=','reviewer=','sign='))]
degraded=bool(dangling or nohash or upgrade or untraced)
print(f'denominator_derived={denom} closed_loop_derived={closed} degraded={degraded} bad={bad} dangling={dangling} nohash={nohash} upgrade={upgrade} untraced_delivery={untraced}')
sys.exit(1 if degraded or bad else 0)
