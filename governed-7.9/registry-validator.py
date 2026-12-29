import pathlib
#!/usr/bin/env python3
"""baseline語義:--debt檔對HEAD:registry-debt.md比較,工作區未提交會誤判,輸出須註對象。
Registry validator: form/record only, does not judge content quality.
Usage: registry-validator.py [registry.md] [--debt debt.md]
Exit: 0 = no new violations (known debt may be reported)
      1 = new violations
      2 = FATAL structure error
"""
import re, sys, hashlib, pathlib
from datetime import datetime, timezone, timedelta

BEGIN = "<!-- DATA-BEGIN -->"
END = "<!-- DATA-END -->"
HEADER = "| 父編號 | 時戳HKT | 硬約束類別 | 封存hash | 首捉分類 | 結果 |"
PARENT = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z]+$")
TS = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2} HKT$")
HASH = re.compile(r"^[0-9a-f]{64}$")
SLASH = re.compile(r"^[^/|\s][^/|]*(\/[^/|\s][^/|]*)*$")
HKT = timezone(timedelta(hours=8))

def parse_ts(s):
    return datetime.strptime(s, "%Y-%m-%d %H:%M HKT").replace(tzinfo=HKT)

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("registry", nargs="?")
    ap.add_argument("--debt")
    ap.add_argument("--debt-max", type=int, default=None)
    ap.add_argument("--debt-baseline-from-git", action="store_true")
    ap.add_argument("--debt-baseline-ref", required=False)
    ap.add_argument("--require-hash-verify",action="store_true")
    ap.add_argument("--hash-file", action="append", default=[], help="FILE:HEX recompute sha256")
    a = ap.parse_args()
    try:
        sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/"toolkit")); from gates import require,GateError
        _mode=require("policy/hash-verify-required").decode().strip()
    except GateError as e:
        print(f"FATAL: {e.msg}",file=sys.stderr); return e.code
    if (a.debt_baseline_from_git or a.debt_baseline_ref) and not (a.debt and a.debt_baseline_from_git and a.debt_baseline_ref):
        print("FATAL: debt參數須成套 --debt --debt-baseline-from-git --debt-baseline-ref"); return 2
    if a.debt_max is not None and (not a.debt or a.debt_max < 0):
        print("FATAL: --debt-max 須與 --debt 同用且非負"); return 2
    debt_path = pathlib.Path(a.debt) if a.debt else None
    path = pathlib.Path(a.registry) if a.registry else pathlib.Path(__file__).with_name("auto-sample-registry.md")
    try:
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            print("FATAL: 編碼含BOM，須UTF-8無BOM"); return 2
        lines = raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as ex:
        print(f"FATAL: 編碼非合法UTF-8 byte_offset={ex.start}"); return 2
    except OSError as ex:
        print(f"FATAL: registry檔讀不到 path={path} error={ex.strerror or ex}")
        return 2

    begins = [i for i, l in enumerate(lines) if l.strip() == BEGIN]
    ends = [i for i, l in enumerate(lines) if l.strip() == END]
    if len(begins) != 1 or len(ends) != 1 or begins[0] > ends[0]:
        print(f"FATAL: 數據區標記缺失或多於一個 begin={len(begins)} end={len(ends)} 期望各1")
        return 2
    b, e = begins[0], ends[0]

    debt = {}
    debt_count = {}
    violations, warnings = [], []
    _bad_sig=0; _bad_ids=[]
    if debt_path and not debt_path.exists():
        print(f"FATAL: 指定的債務檔不存在 path={debt_path}")
        return 2
    if debt_path:
        try:
            _debt_bytes=debt_path.read_bytes()
            _debt_lines=_debt_bytes.decode("utf-8").splitlines()
        except (OSError,UnicodeDecodeError) as ex:
            print(f"FATAL debt檔讀不到 {ex}"); return 2
        for dl in _debt_lines:
            if dl.strip() and not dl.startswith("#"):
                parts = [p.strip() for p in dl.split("|")]
                if len(parts) < 3:
                    print(f"FATAL debt壞行 {dl!r}"); return 2
                if len(parts) >= 3:
                    if not re.fullmatch(r"\d+:[0-9a-f]{16}", parts[1]):
                        _bad_sig+=1; _bad_ids.append("bad:"+hashlib.sha256(dl.encode()).hexdigest()[:16]); violations.append(("NEW", f"NEW DEBT-SIG-BAD debt簽名格式不符 期望=col:sha256(actual)前16位hex 實際={parts[1]!r}")); continue
                    debt.setdefault(parts[1],[]).append(parts[0]); debt_count[parts[1]] = debt_count.get(parts[1], 0) + 1
        print(f"DEBT-LIST rows={sum(debt_count.values())} bad_sig={_bad_sig} total={sum(debt_count.values())+_bad_sig} max={a.debt_max} sha256={hashlib.sha256(_debt_bytes).hexdigest()}")
        if a.debt_baseline_from_git:
            import subprocess
            try:
                out=subprocess.run(["git","show",f"{a.debt_baseline_ref}:registry-debt.md"],cwd=pathlib.Path(__file__).parent,capture_output=True,text=True,timeout=10)
            except (OSError,subprocess.TimeoutExpired) as ex:
                print(f"FATAL git baseline失敗 {ex}"); return 2
            _base_path="registry-debt.md"
            base_count={}
            if out.returncode!=0:
                print(f"FATAL git baseline失敗 {out.stderr.strip()}"); return 2
            for l in out.stdout.splitlines():
                if l.strip() and not l.startswith("#"):
                    pp=[x.strip() for x in l.split("|")]
                    if len(pp)>=2 and re.fullmatch(r"\d+:[0-9a-f]{16}", pp[1]): base_count[pp[1]] = base_count.get(pp[1], 0) + 1
                    else:
                        _bid="bad:"+hashlib.sha256(l.encode()).hexdigest()[:16]; base_count[_bid]=base_count.get(_bid,0)+1
            base=sum(base_count.values()); _cur=dict(debt_count)
            for _bid in _bad_ids: _cur[_bid]=_cur.get(_bid,0)+1
            print(f"DEBT-GIT baseline_ref={a.debt_baseline_ref}:{_base_path} debt_file={debt_path} baseline_rows={base} current={sum(_cur.values())}")
            print(f"DEBT-REF baseline_ref={a.debt_baseline_ref} explicit; external HEAD record decides")
            added=sorted(sig for sig,c in _cur.items() if c > base_count.get(sig, 0))
            if added:
                violations.append(("NEW", f"NEW debt exceeds git baseline added_signatures={added}"))
        else:
            print("DEBT 声明上限，非機械比對")
        if a.debt_max is not None and sum(debt_count.values())+_bad_sig > a.debt_max:
            violations.append(("NEW", f"NEW debt rows {sum(debt_count.values())+_bad_sig} > max {a.debt_max} 只減不增攔截"))

    def viol(lineno, col, expect, actual):
        sig = f"{col}:{hashlib.sha256(str(actual).encode()).hexdigest()[:16]}"  # structured, no line number (line shifts must not void debt)
        if debt.get(sig):
            debt_count[sig] -= 1; _id=debt[sig].pop(0); tag=f"DEBT(ambiguous:n={len(debt[sig])+1}) WARN W_DEBT_AMBIGUOUS" if debt[sig] else f"DEBT({_id})"
        else:
            tag = "NEW"
        violations.append((tag, f"{tag} line={lineno} col={col} 期望={expect} 實際={actual!r}"))

    # outside heuristic
    for i, l in enumerate(lines):
        if b < i < e or i in (b, e):
            continue
        _ts=bool(re.search(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2} HKT", l)); _par=bool(re.search(r"\d{4}-\d{2}-\d{2}-[a-z]+", l)); _hx=bool(re.search(r"\b[0-9a-f]{8,64}\b", l)); _cat=bool(re.search(r"(?:[A-Za-z]+|[\u4e00-\u9fff]+)/(?:[A-Za-z]+|[\u4e00-\u9fff]+)", l))
        if l.count("|") >= 4 and ((_ts and (_par or _hx)) or (_cat and _par and _hx)):
            viol(i + 1, 0, "疑似數據行須在數據區內", l[:60])

    inside = lines[b + 1:e]
    if not inside or inside[0].strip() != HEADER:
        print(f"FATAL: 數據區首行表頭不符 期望={HEADER!r} 實際={inside[0] if inside else None!r}")
        return 2

    prev_ts, seen_hash = None, {}
    for idx, raw in enumerate(inside[1:], start=b + 3):  # 1-based line number
        _left_shift=False
        if not raw.strip():
            viol(idx, 0, "區內非空數據行", raw); continue
        s = raw.strip()
        if s.startswith("|"): s = s[1:]
        if s.endswith("|"): s = s[:-1]
        f = [x.strip() for x in s.split("|")]
        if len(f) != 6:
            if len(f) == 5 and TS.match(f[0]):
                viol(idx, 1, "父編號 ^\\d{4}-\\d{2}-\\d{2}-[a-z]+$（缺第1列，整行左移）", f[0])
            else:
                viol(idx, 0, "6字段", f"{len(f)}字段: {raw[:60]}")
            # still check shifted columns for accuracy
            if len(f) == 5 and TS.match(f[0]):
                f = ["", *f]; _left_shift=True
            else:
                continue
        parent, ts, cat, h, first, result = f
        if not _left_shift and not PARENT.match(parent):  # R10 專案維護者 2026-12-27: empty parent is a violation
            viol(idx, 1, "父編號 ^\\d{4}-\\d{2}-\\d{2}-[a-z]+$", parent if parent else f"empty-parent:{hashlib.sha256(raw.strip().encode()).hexdigest()[:16]}")
        if not TS.match(ts):
            viol(idx, 2, "時戳 ^\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2} HKT$", ts)
        else:
            try:
                t = parse_ts(ts)
                if prev_ts and t < prev_ts:
                    viol(idx, 2, f"時戳單調不減 >={prev_ts:%Y-%m-%d %H:%M} HKT", ts)
                if t > datetime.now(HKT):
                    viol(idx, 2, "時戳非未來", ts)
                prev_ts = t
                if PARENT.match(parent) and parent[:10] != ts[:10]:
                    warnings.append(f"WARN W_PARENT_DATE_MISMATCH line={idx} 父編號日期{parent[:10]} != 時戳日期{ts[:10]}（跨天拆分，不阻斷）")
            except ValueError:
                viol(idx, 2, "合法日期時間", ts)
        for col, name, val in [(3, "硬約束類別", cat), (5, "首捉分類", first), (6, "結果", result)]:
            if not SLASH.match(val):
                viol(idx, col, f"{name} 非空斜杠分段無空段", val)
        # Fixed rules from 2026-12-25 18:20 HKT (historical rows exempt by date):
        # hard-constraint column must contain fixed two classes 總量+外部錨;
        # result column must start with three-state vocab 未試/試過失敗/已改.
        if TS.match(ts) and ts >= "2026-12-25 18:20 HKT":
            segs = cat.split("/")
            for need in ("總量", "外部錨"):
                if need not in segs:
                    viol(idx, 3, f"硬約束固定兩類含{need}", cat)
            if not re.match(r"^(未試|試過失敗|已改)(·.*)?$", result):
                viol(idx, 6, "結果三態 未試/試過失敗/已改", result)
        if not HASH.match(h):
            viol(idx, 4, "封存hash 64位小寫hex", h)
        elif h in seen_hash:
            warnings.append(f"WARN W_DUPLICATE_HASH line={idx} col=4 hash與line={seen_hash[h]}重複，疑似重複登記")
        else:
            seen_hash[h] = idx
            if h not in {s.rpartition(":")[2] for s in a.hash_file}:
                warnings.append(f"WARN W_HASH_NONE_VERIFIED line={idx} col=4 hash未經字節復核（無path/--hash-file）")

    for spec in a.hash_file:
        fp, _, hx = spec.rpartition(":")
        try:
            actual = hashlib.sha256(pathlib.Path(fp).read_bytes()).hexdigest()
        except OSError:
            violations.append(("NEW", f"NEW line=- col=- hash-file不存在 file={fp}")); continue
        if actual != hx:
            violations.append(("NEW", f"NEW line=- col=- hash復算不符 file={fp} 期望={hx} 實際={actual}"))
    for w in warnings: print(w)
    for _, v in violations: print(v)
    new = sum(1 for tag, _ in violations if tag == "NEW")
    old = len(violations) - new
    print(f"RESULT new_violations={new} known_debt={old} warnings={len(warnings)}")
    if (a.require_hash_verify or _mode=="required") and any("W_HASH_NONE_VERIFIED" in w for w in warnings) and not new: return 2
    return 1 if new else 0

if __name__ == "__main__":
    sys.exit(main())
