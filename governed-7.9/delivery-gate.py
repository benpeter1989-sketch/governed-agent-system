#!/usr/bin/env python3
"""Delivery gate: true comparison, not print-only.
Usage: delivery-gate.py seal.txt original.md \
  --seal-bytes N --seal-sha256 HEX --orig-bytes N --orig-sha256 HEX
All four claimed values are required. Any mismatch = REFUSE exit 1.
Missing file/args = REFUSE exit 2. Match = pass exit 0.
This checks form/record only; it does not judge content quality,
and it cannot force anyone to run it. Hash equality proves identity
only (same bytes), never correctness: hash_semantics=
identity_only_not_correctness in every JSON report.

Search-old (2026-12-27): before fixing, search old words/hash/path.
  --search-root DIR --old-term TERM [--old-term TERM...]
  (--denominator-cmd CMD | --denominator N) [--unresolved N]
Denominator should come from --denominator-cmd (external enumeration,
whitelist only, no shell): "git ls-files [PATH...]" or
"find DIR -type f"; stdout lines are counted by this gate.
Self-reported --denominator is kept for compatibility but flagged
self_reported:true; if both are given and disagree = REFUSE exit 2.
Three-state scan: hit / clean / unscannable (binary, non-UTF-8,
unreadable, broken symlink -- never silently counted clean).
unresolved = unscannable + missing + excess + claimed --unresolved
(extra unverified). unresolved>0 = REFUSE exit 3. Hits also refuse:
hits refuse exit 3 unless each hit path is named exactly via
repeatable --allow-hit-path PATH; numeric --allow-hits >0 refused
(kept only so old calls fail closed, never as a bypass).
Denominator command runs in the caller's cwd (not search-root), so
"find DIR -type f" / "git ls-files PATH" paths are caller-relative,
same as --search-root.

Diff check: --diff-base REF --expect-impact FILE [--diff-root DIR]
three segments unioned: git diff REF..HEAD (committed) +
git diff HEAD (worktree/staged) + untracked, so commit-then-check
cannot bypass; vs expected files (JSON {"files":[...]}
or one path per line). Changed files outside expected = scope drift,
REFUSE exit 4.

Exit codes: 0 pass / 1 hash-content mismatch / 2 input-arg error /
3 search-old unresolved / 4 scope drift / 5 docs-manifest drift
(5 is emitted by toolkit/docs-drift.py). All refusals are non-zero,
so old callers checking !=0 keep working."""
import sys, hashlib, pathlib, json, re, shlex, subprocess, os

EXIT_MAP = {"0": "pass", "1": "hash/content mismatch", "2": "input/arg error",
            "3": "search-old unresolved", "4": "scope drift",
            "5": "docs/manifest drift"}
SAFE_ARG = re.compile(r"^[A-Za-z0-9_./@~^%+=:,-]+$")
POLICY_SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules"}
def policy_skipped_path(path):
    parts = pathlib.PurePosixPath(path).parts
    return any(x in POLICY_SKIP_DIRS for x in parts) or path.endswith(".pyc")
REF_RE = re.compile(r"^[A-Za-z0-9_./~^@{}-]+$")

def enumerate_denominator(cmd):
    """Whitelist enumeration, no shell. Returns (count, source) or (None, err)."""
    if any(c in cmd for c in ";|&$`><\n\r"):
        return None, "denominator-cmd contains shell metacharacters"
    try:
        argv = shlex.split(cmd)
    except ValueError as e:
        return None, f"denominator-cmd unparseable: {e}"
    if len(argv) >= 2 and argv[0] == "git" and argv[1] == "ls-files":
        rest = argv[2:]
        if any(not SAFE_ARG.match(a) or a.startswith("-") or a.startswith(":") for a in rest):
            return None, "git ls-files args not whitelisted (paths only)"
    elif len(argv) == 4 and argv[0] == "find" and argv[2:] == ["-type", "f"]:
        if not SAFE_ARG.match(argv[1]):
            return None, "find dir not whitelisted"
    else:
        return None, "denominator-cmd not whitelisted: use 'git ls-files [PATH...]' or 'find DIR -type f'"
    try:
        r = subprocess.run(argv, shell=False, capture_output=True, text=True,
                           timeout=60)  # caller cwd, not search-root
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, f"denominator-cmd failed to run: {e}"
    if r.returncode != 0:
        return None, f"denominator-cmd rc={r.returncode}: {r.stderr.strip()[:200]}"
    lines = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
    kept = [ln for ln in lines if not policy_skipped_path(ln)]
    return len(kept), {"cmd": cmd, "argv": argv, "count": len(kept),
                       "policy_skipped": len(lines) - len(kept), "cwd": "caller",
                       "isomorphic": "same policy exclusion as scan"}

def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print("REFUSE usage: delivery-gate.py seal original --seal-bytes N --seal-sha256 HEX --orig-bytes N --orig-sha256 HEX")
        return 2
    seal, orig = pathlib.Path(args[0]), pathlib.Path(args[1])
    claimed = {}; old_terms = []; allow_hit_paths = []
    i = 2
    while i < len(args):
        if args[i] == "--old-term" and i + 1 < len(args):
            old_terms.append(args[i + 1]); i += 2
        elif args[i] == "--allow-hit-path" and i + 1 < len(args):
            allow_hit_paths.append(args[i + 1]); i += 2
        elif args[i].startswith("--") and i + 1 < len(args) and not args[i + 1].startswith("--"):
            claimed[args[i][2:]] = args[i + 1]; i += 2
        else:
            print(f"REFUSE bad arg {args[i]}"); return 2
    for k in ("seal-bytes", "seal-sha256", "orig-bytes", "orig-sha256"):
        if k not in claimed:
            print(f"REFUSE missing claimed {k}（無聲稱值不比較，拒收）"); return 2
    for p in (seal, orig):
        if not p.exists():
            print(f"REFUSE missing file {p}"); return 2
    sb, ob = seal.read_bytes(), orig.read_bytes()
    if len(sb) < 10 or len(ob) < 10:
        print("REFUSE too short"); return 2
    actual = {
        "seal-bytes": str(len(sb)), "seal-sha256": hashlib.sha256(sb).hexdigest(),
        "orig-bytes": str(len(ob)), "orig-sha256": hashlib.sha256(ob).hexdigest(),
    }
    report = {"claimed": claimed, "actual": actual,
              "hash_semantics": "identity_only_not_correctness",
              "exit_code_map": EXIT_MAP}

    # --- search-old: denominator + three-state ---
    search_keys = ("search-root", "denominator", "denominator-cmd", "unresolved", "unverified", "allow-hits")
    if allow_hit_paths and not old_terms and not any(k in claimed for k in search_keys):
        print("REFUSE --allow-hit-path without search-old"); return 2
    if old_terms or any(k in claimed for k in search_keys):
        if not old_terms or "search-root" not in claimed or \
                ("denominator" not in claimed and "denominator-cmd" not in claimed):
            print("REFUSE search-old incomplete: need --search-root --old-term (--denominator-cmd | --denominator) [--unresolved]")
            return 2
        root = pathlib.Path(claimed["search-root"])
        if not root.is_dir():
            print(f"REFUSE search-root not a directory {root}"); return 2
        try:
            extra = int(claimed.get("unresolved", claimed.get("unverified", "0")))
            allow_hits = int(claimed.get("allow-hits", "0"))
            self_denom = int(claimed["denominator"]) if "denominator" in claimed else None
        except ValueError:
            print("REFUSE denominator/unresolved must be integers"); return 2
        if allow_hits>0:
            print("REFUSE --allow-hits numeric not accepted, use --allow-hit-path"); return 2
        if extra < 0 or allow_hits < 0 or (self_denom is not None and self_denom < 0):
            print("REFUSE denominator/unresolved out of range"); return 2
        if "denominator-cmd" in claimed:
            denom, source = enumerate_denominator(claimed["denominator-cmd"])
            if denom is None:
                print(f"REFUSE {source}"); return 2
            if self_denom is not None and self_denom != denom:
                print(f"REFUSE denominator self-reported {self_denom} != enumerated {denom}")
                return 2
        else:
            denom = self_denom
            source = {"self_reported": True,
                      "warning": "self-reported denominator not trusted; use --denominator-cmd"}
        hits, clean, unscannable = [], [], []
        policy_skipped = 0
        scan_files = []
        for dirpath, dirnames, filenames in os.walk(root):
            kept_dirs = []
            for d in sorted(dirnames):
                if d in POLICY_SKIP_DIRS:
                    for dp, dn, fn in os.walk(pathlib.Path(dirpath) / d):
                        policy_skipped += len(fn)
                else:
                    kept_dirs.append(d)
            dirnames[:] = kept_dirs
            for fn in sorted(filenames):
                if fn.endswith(".pyc"):
                    policy_skipped += 1
                else:
                    scan_files.append(pathlib.Path(dirpath) / fn)
        for f in sorted(scan_files):
            if f.is_symlink() and not f.exists():
                unscannable.append({"path": str(f), "reason": "broken-symlink"}); continue
            if not f.is_file():
                continue
            try:
                raw = f.read_bytes()
            except OSError as e:
                unscannable.append({"path": str(f), "reason": f"oserror:{e.errno}"}); continue
            if b"\x00" in raw[:4096]:
                unscannable.append({"path": str(f), "reason": "binary"}); continue
            try:
                text = raw.decode("utf-8", errors="strict")
            except UnicodeDecodeError:
                unscannable.append({"path": str(f), "reason": "encoding"}); continue
            matched = [t for t in old_terms if t in text]
            if matched:
                first = min(text[:text.index(t)].count("\n") + 1 for t in matched)
                hits.append({"path": str(f), "terms": matched, "first_line": first})
            else:
                clean.append(str(f))
        scanned = len(hits) + len(clean) + len(unscannable)
        missing = max(0, denom - scanned)
        excess = max(0, scanned - denom)
        unresolved = len(unscannable) + missing + excess + extra
        report["denominator_source"] = source
        report["search_old"] = {
            "denominator": denom, "scanned": scanned,
            "hits": hits, "hit_count": len(hits),
            "clean_count": len(clean), "unscannable": unscannable,
            "missing": missing, "excess": excess,
            "claimed_unverified": extra, "unresolved": unresolved,
            "policy_skipped": policy_skipped,
            "allow_hit_paths": allow_hit_paths,
            "allow_hits_numeric_ignored": allow_hits,
            "unallowed_hits": [h["path"] for h in hits if h["path"] not in allow_hit_paths
                               and str(pathlib.Path(h["path"]).relative_to(root)) not in allow_hit_paths
                               if pathlib.Path(h["path"]).is_relative_to(root)],
            "hits_refused": any(h["path"] not in allow_hit_paths and
                                not (pathlib.Path(h["path"]).is_relative_to(root) and
                                     str(pathlib.Path(h["path"]).relative_to(root)) in allow_hit_paths)
                                for h in hits)}
        if unresolved > 0 or report["search_old"]["hits_refused"]:
            report["pass"] = False
            print(json.dumps(report, ensure_ascii=False))
            print(f"REFUSE unresolved={unresolved} denominator={denom} "
                  f"(unscannable={len(unscannable)} missing={missing} excess={excess} claimed={extra}) "
                  f"hits={len(hits)} unallowed={report['search_old']['unallowed_hits']} policy_skipped={policy_skipped}")
            return 3

    # --- diff check: planned impact vs actual changed files ---
    if "diff-base" in claimed or "expect-impact" in claimed:
        if "diff-base" not in claimed or "expect-impact" not in claimed:
            print("REFUSE diff check needs both --diff-base and --expect-impact"); return 2
        ref = claimed["diff-base"]
        if not REF_RE.match(ref) or ref.startswith("-") or ".." in ref:
            print(f"REFUSE diff-base not a safe ref {ref}"); return 2
        diff_root = pathlib.Path(claimed.get("diff-root", "."))
        try:
            raw_expect = pathlib.Path(claimed["expect-impact"]).read_text(encoding="utf-8")
            if raw_expect.lstrip().startswith("{"):
                try:
                    parsed = json.loads(raw_expect)
                except ValueError as e:
                    print(f"REFUSE expect-impact invalid JSON: {e}"); return 2
                files = parsed.get("files") if isinstance(parsed, dict) else None
                if not isinstance(files, list) or not all(isinstance(x, str) for x in files):
                    print("REFUSE expect-impact files must be a list of strings"); return 2
                expected = set(files)
            else:
                expected = {ln.strip() for ln in raw_expect.splitlines() if ln.strip()}
        except OSError as e:
            print(f"REFUSE expect-impact unreadable: {e}"); return 2
        try:
            segs = {}
            for name, spec in (("committed", f"{ref}..HEAD"), ("worktree", "HEAD")):
                rr = subprocess.run(["git", "diff", "--name-only", spec],
                                    shell=False, capture_output=True, text=True,
                                    cwd=str(diff_root), timeout=60)
                if rr.returncode != 0:
                    print(f"REFUSE git diff {name} failed rc={rr.returncode}: {rr.stderr.strip()[:200]}"); return 2
                segs[name] = {p for p in rr.stdout.splitlines() if p.strip()}
            r = rr
            u = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"],
                               shell=False, capture_output=True, text=True,
                               cwd=str(diff_root), timeout=60)
        except (OSError, subprocess.TimeoutExpired) as e:
            print(f"REFUSE git diff failed to run: {e}"); return 2
        if r.returncode != 0:
            print(f"REFUSE git diff failed rc={r.returncode}: {r.stderr.strip()[:200]}"); return 2
        changed = segs["committed"] | segs["worktree"]
        untracked = set()
        if u.returncode == 0:
            untracked = {p for p in u.stdout.splitlines() if p.strip()}
            changed |= untracked
        drift = sorted(changed - expected)
        report["diff_check"] = {"base": ref, "segments": {k: sorted(v) for k, v in segs.items()},
                                "untracked": sorted(untracked),
                                "changed": sorted(changed),
                                "expected": sorted(expected), "drift": drift}
        if drift:
            report["pass"] = False
            print(json.dumps(report, ensure_ascii=False))
            print(f"REFUSE scope drift {len(drift)} files outside expected impact: {drift}")
            return 4

    bad = [k for k in actual if claimed[k] != actual[k]]
    report["pass"] = not bad
    print(json.dumps(report, ensure_ascii=False))
    if bad:
        for k in bad:
            print(f"REFUSE {k} 期望={claimed[k]} 實際={actual[k]}")
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
