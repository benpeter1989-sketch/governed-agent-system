#!/usr/bin/env python3
"""ROOT變更commit必須含Reviewed-by；包內hash可一致重算偽造，防篡改只靠包外ROOT hash。"""
import subprocess,sys,pathlib,re
REVIEW_RE=re.compile(r"^(Reviewed-by: .+scope-covered=.+scope-not-covered=.+hash=(?!0{64})[0-9a-f]{64}|Acceptance-by: owner scope-covered=.+scope-not-covered=.+hash=(?!0{64})[0-9a-f]{64})",re.M)
repo=pathlib.Path(__file__).resolve().parents[1]
out=subprocess.run(["git","-C",str(repo),"log","--format=%H%x00%ct%x00%B%x1e","--","ROOT.sha256"],capture_output=True,text=True)
if out.returncode: print(out.stderr,file=sys.stderr); sys.exit(2)
allow=set(); _b=repo/"reviewed-baseline.txt"
if _b.exists():
 for n,l in enumerate(_b.read_text(encoding="utf-8").splitlines(),1):
  s=l.strip()
  if not s or s.startswith("#"): continue
  tok=s.split()[0]
  if not re.fullmatch(r"[0-9a-f]{40}",tok): print(f"FATAL baseline:{n} 非法條目 {tok!r}",file=sys.stderr); sys.exit(2)
  allow.add(tok)
SHORT_RE=re.compile(r"^Reviewed-by: (專案維護者|reviewer-Muse)$",re.M)
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from gates import require,GateError
try: CUTOFF=require('policy/reviewed-by-cutoff').decode().split('=')[1].splitlines()[0].strip()
except GateError as e: print(f'FATAL: {e.msg}',file=sys.stderr); sys.exit(e.code)
def _hist(h):
 r=subprocess.run(['git','-C',str(repo),'cat-file','-e',CUTOFF],capture_output=True)
 if r.returncode: print('WARN W_CUTOFF_SHA_UNREACHABLE'); sys.exit(2)
 return subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',h.strip(),CUTOFF]).returncode==0
bad=[]
for rec in out.stdout.split("\x1e"):
 if not rec.strip(): continue
 h,_,rest=rec.partition("\x00"); ts,_,body=rest.partition("\x00")
 ok=REVIEW_RE.search(body) or (_hist(h) and SHORT_RE.search(body))
 if h.strip() not in allow and not _hist(h) and not ok: bad.append(h.strip()[:12])
print(f"REVIEWED FAIL cutoff={CUTOFF[:7]} fail={len(bad)}") if bad else print(f"REVIEWED OK cutoff={CUTOFF[:7]} scope={len(subprocess.run(["git","-C",str(repo),"rev-list",CUTOFF+"..HEAD"],capture_output=True,text=True).stdout.split())} total={len(subprocess.run(["git","-C",str(repo),"rev-list","HEAD"],capture_output=True,text=True).stdout.split())}")
sys.exit(1 if bad else 0)
