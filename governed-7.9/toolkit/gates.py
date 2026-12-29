from pathlib import Path
import hashlib
_PKG_ROOT=Path(__file__).resolve().parent.parent
_MANIFEST=_PKG_ROOT/"MANIFEST.sha256"
class GateError(Exception):
 def __init__(self,code,msg): self.code,self.msg=code,msg
def _manifest():
 if not _MANIFEST.exists(): raise GateError(4,f"MANIFEST不存在: {_MANIFEST}")
 out={}
 for line in _MANIFEST.read_text(encoding="utf-8").splitlines():
  if not line or line.startswith("#"): continue
  h,n,rel=line.split(None,2); out[rel.strip()]=h
 return out
def require(rel:str)->bytes:
 files=_manifest()
 if rel not in files: raise GateError(4,f"{rel} 未在MANIFEST宣告(orphan)")
 p=_PKG_ROOT/rel
 if not p.exists(): raise GateError(4,f"MANIFEST宣告{rel}但磁盤缺失")
 data=p.read_bytes(); actual=hashlib.sha256(data).hexdigest()
 if actual!=files[rel]: raise GateError(5,f"{rel} hash不匹配 期望{files[rel][:12]} 實際{actual[:12]}")
 return data
