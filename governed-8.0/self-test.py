#!/usr/bin/env python3
"""Two-way self-proof: violating sample must red, empty must red, clean must pass."""
import subprocess,sys,pathlib,tempfile
HERE=pathlib.Path(__file__).parent
def run(args):
 try: return subprocess.run([sys.executable,str(HERE/"registry-validator.py")]+args,capture_output=True,text=True,timeout=10)
 except (OSError,subprocess.TimeoutExpired):
  class R: returncode,stdout,stderr=-1,"","timeout"
  return R()
fails=0
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)
 (p/"bad.md").write_text("<!-- DATA-BEGIN -->\nWRONG\n<!-- DATA-END -->\n")
 r=run([str(p/"bad.md")]); ok=r.returncode==2; print("PASS violating-red" if ok else "FAIL violating-red",r.returncode); fails+=not ok
 (p/"empty.md").write_text("")
 r=run([str(p/"empty.md")]); ok=r.returncode==2; print("PASS empty-red" if ok else "FAIL empty-red",r.returncode); fails+=not ok
 (p/"clean.md").write_text("<!-- DATA-BEGIN -->\n| 父編號 | 時戳HKT | 硬約束類別 | 封存hash | 首捉分類 | 結果 |\n2026-12-25-night | 2026-12-25 18:21 HKT | 總量/外部錨 | dc1c033c2fab498331be1b70360c56be01fc68c3ab0acbe4b9cafb9123aeba41 | 用戶先捉 | 試過失敗\n<!-- DATA-END -->\n"); r=run([str(p/"clean.md")]); ok=r.returncode==0; print("PASS clean-pass" if ok else "FAIL clean-pass",r.returncode); fails+=not ok  # lint-fixture
 r=run([str(p/"clean.md"),"--debt-baseline-from-git"]); ok=r.returncode==2 and "FATAL: debt參數須成套" in r.stdout; print("PASS missing-ref-red" if ok else "FAIL missing-ref-red",r.returncode); fails+=not ok
print(f"SELFTEST failed={fails}"); sys.exit(1 if fails else 0)
