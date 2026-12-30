import re,sys
src=open('stress-source.txt').read()
nums=[int(x) for x in re.findall(r' (\d+)$',src,re.M)]
s=sum(nums)
m=re.search(r'應為(\d+)',open('RECORDS.md').read())
if not m: print('FAIL 無法確定聲明值'); sys.exit(1)
decl=int(m.group(1))
print(f'sum(coords)={s} declared={decl} count={len(nums)}', 'OK' if s==decl and len(nums)==8 else 'FAIL')
for f in ['MANIFEST.sha256','ALL-FILES.sha256','AUDIT-MANIFEST.sha256']:
 c=len(open(f).readlines()); print(f'len({f})={c} (display)')
sys.exit(0 if s==decl and len(nums)==8 else 1)
