#!/usr/bin/env python3
"""本地變異小試：副本改一字，確認 hash 變；最多3模組人手1-3處。"""
import hashlib,pathlib
for f in ["registry-validator.py","delivery-gate.py","run-regression.py"]:
 d=(pathlib.Path(__file__).resolve().parents[1]/f).read_bytes(); m=bytes([d[0]^1])+d[1:]
 print(f,hashlib.sha256(d).hexdigest()[:8],hashlib.sha256(m).hexdigest()[:8],d!=m)
