#!/usr/bin/env python3
"""First-run bootstrap: rebuild hash seals (manifests + ROOT) for this package.

Run once after cloning, and again after intentionally changing sealed files:
    python3 bootstrap.py
Then copy the printed ROOT hash outside the package as your trust anchor.
A matching seal only proves byte integrity, not content correctness.
"""
import hashlib, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent
for cmd in ("allfiles", "audit", "manifest", "root"):
    r = subprocess.run([sys.executable, str(H / "make.py"), cmd], cwd=H)
    if r.returncode:
        print(f"BOOTSTRAP FAIL at {cmd}", file=sys.stderr); sys.exit(r.returncode)
root = hashlib.sha256((H / "ROOT.sha256").read_bytes()).hexdigest()
print("BOOTSTRAP OK")
print(f"ROOT sha256: {root}")
print("CRITICAL: copy this ROOT hash outside the package; the in-package chain is forgeable.")
