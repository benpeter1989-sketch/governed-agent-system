#!/usr/bin/env python3
"""Docs drift check: files/paths named in docs must still exist.
Usage: docs-drift.py --root DIR --docs DOC [DOC...] [--allow-file allow.json]
Extracts backticked *.py/*.md/*.json/*.sh/*.yaml tokens and
./workspace/... paths from each doc and verifies existence under
root (also root/practice, root/practice/governed,
root/practice/governed/toolkit, and the doc's own directory).
Allowlist JSON: {"allow": [{"token": "...", "reason": "...",
"expires": "YYYY-MM-DD"}]} -- reason and expiry are both required;
an expired or unjustified allow entry is itself drift, never a
silent pass. Allow matching is exact-token only. Allowed tokens
are still listed in the output.
Exit: 0 no drift / 5 drift / 2 input-arg error. Stdlib only.
Hash equality proves identity only, never correctness."""
import sys, pathlib, json, re, hashlib
from datetime import date, timedelta

FILE_RE = re.compile(r"`([\w./\-]+\.(?:py|md|json|sh|ya?ml))`")
PATH_RE = re.compile(r"(./workspace/[\w./\-]+)")
SHA_RE = re.compile(r"hash錨([0-9a-f]{8,64})|sha256\s+([0-9a-f]{64})")

def main():
    args = sys.argv[1:]
    root = pathlib.Path("."); docs = []; allow_file = None
    i = 0
    while i < len(args):
        if args[i] == "--root" and i + 1 < len(args):
            root = pathlib.Path(args[i + 1]); i += 2
        elif args[i] == "--allow-file" and i + 1 < len(args):
            allow_file = pathlib.Path(args[i + 1]); i += 2
        elif args[i] == "--docs":
            i += 1
            while i < len(args) and not args[i].startswith("--"):
                docs.append(pathlib.Path(args[i])); i += 1
        else:
            print(f"REFUSE bad arg {args[i]}"); return 2
    if not docs or not root.is_dir():
        print("REFUSE usage: docs-drift.py --root DIR --docs DOC [DOC...] [--allow-file allow.json]")
        return 2
    allow = {}
    drift = []
    if allow_file is not None:
        try:
            data = json.loads(allow_file.read_text(encoding="utf-8"))
            entries = data["allow"]
        except (OSError, ValueError, KeyError, TypeError) as e:
            print(f"REFUSE allow-file unreadable: {e}"); return 2
        today = date.today()
        for ent in entries:
            token = ent.get("token") if isinstance(ent, dict) else None
            reason = ent.get("reason") if isinstance(ent, dict) else None
            expires = ent.get("expires") if isinstance(ent, dict) else None
            if not token or not reason or not expires:
                drift.append({"token": token, "kind": "allow_invalid",
                              "why": "allow entry needs token+reason+expires"})
                continue
            try:
                exp = date.fromisoformat(expires)
            except ValueError:
                drift.append({"token": token, "kind": "allow_invalid",
                              "why": f"expires not YYYY-MM-DD: {expires}"})
                continue
            if exp > today + timedelta(days=90):
                drift.append({"token": token, "kind": "allow_too_long",
                              "why": "expires must be within 90 days", "expires": expires})
                continue
            if exp < today:
                drift.append({"token": token, "kind": "allow_expired",
                              "reason": reason, "expires": expires})
                continue
            allow[token] = {"reason": reason, "expires": expires}
    bases = [root, root / "practice", root / "practice" / "governed",
             root / "practice" / "governed" / "toolkit"]
    checked = 0; allowed = []
    for doc in docs:
        try:
            text = doc.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"REFUSE doc unreadable {doc}: {e}"); return 2
        tokens = [("file", m.group(1)) for m in FILE_RE.finditer(text)]
        tokens += [("path", m.group(1)) for m in PATH_RE.finditer(text)]
        for kind, token in tokens:
            checked += 1
            if kind == "path":
                ok = pathlib.Path(token.replace("~", str(pathlib.Path.home()), 1)).exists()
            else:
                ok = any((b / token).exists() for b in bases) or (doc.parent / token).exists()
            if ok:
                continue
            hit = allow.get(token)  # exact token only, no endswith widening
            if hit:
                allowed.append({"doc": str(doc), "token": token, **hit})
            else:
                drift.append({"doc": str(doc), "token": token,
                              "kind": "file_missing" if kind == "file" else "path_missing"})
    for doc in docs:
        lines = doc.read_text(encoding="utf-8").splitlines()
        for idx, line in enumerate(lines):
            for m in SHA_RE.finditer(line):
                prefix = m.group(1) or m.group(2)
                token = f"hash錨{prefix}"
                checked += 1
                near = "\n".join(lines[max(0, idx-3):idx+4])
                names = FILE_RE.findall(near)
                resolved = None
                for name in names:
                    for b in bases + [doc.parent]:
                        cand = b / name
                        if cand.is_file():
                            resolved = cand; break
                    if resolved: break
                if resolved is None:
                    hit = allow.get(token)
                    if hit: allowed.append({"doc": str(doc), "token": token, **hit})
                    else: drift.append({"doc": str(doc), "token": token, "kind": "anchor_unresolved",
                                        "why": "no backticked file within +-3 lines"})
                    continue
                actual = hashlib.sha256(resolved.read_bytes()).hexdigest()
                if not actual.startswith(prefix):
                    drift.append({"doc": str(doc), "token": token, "kind": "anchor_mismatch",
                                  "file": str(resolved), "actual_prefix": actual[:len(prefix)]})
    report = {"checked": checked, "drift": drift, "allowed": allowed,
              "hash_semantics": "identity_only_not_correctness",
              "pass": not drift}
    print(json.dumps(report, ensure_ascii=False))
    if drift:
        print(f"REFUSE docs drift {len(drift)} item(s)")
        return 5
    return 0

if __name__ == "__main__":
    sys.exit(main())
