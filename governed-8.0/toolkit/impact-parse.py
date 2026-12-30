#!/usr/bin/env python3
"""影響五格：code/docs/tests/manifest/ledger 搜舊詞，未清寫數。"""
import pathlib,sys
term=sys.argv[1] if len(sys.argv)>1 else ""
if not term: print("usage impact-parse.py TERM");sys.exit(2)
root=pathlib.Path(__file__).resolve().parents[1]
grids={"code":".py","docs":".md","tests":"test","manifest":"sha256","ledger":"ledger"}
for name,pat in grids.items():
 hits=[str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and pat in p.name and term in p.read_text(errors="ignore")]
 print(name,len(hits),hits[:5])
