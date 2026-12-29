#!/usr/bin/env python3
"""Regression set for registry-validator: mutant samples must go red,
clean samples must pass. One command: python3 run-regression.py
Exit 0 = all samples behave as expected."""
import datetime, hashlib, pathlib, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).parent
_tmp = tempfile.TemporaryDirectory(prefix="governed-regression-")  # per-run OUT: no shared-dir race, outside governed
OUT = pathlib.Path(_tmp.name)
H1 = hashlib.sha256(b"clean1").hexdigest()
H2 = hashlib.sha256(b"clean2").hexdigest()
HEAD = "<!-- DATA-BEGIN -->\n| 父編號 | 時戳HKT | 硬約束類別 | 封存hash | 首捉分類 | 結果 |\n"
TAIL = "<!-- DATA-END -->\n"
def row(parent="2026-12-25-night", ts="2026-12-25 18:21 HKT", cat="總量/外部錨",
        h=H1, first="用戶先捉", result="試過失敗"):
    return f"{parent} | {ts} | {cat} | {h} | {first} | {result}\n"

SAMPLES = [
    ("clean", HEAD + row() + TAIL, 0),
    ("clean-two-rows", HEAD + row() + row(ts="2026-12-25 18:22 HKT", h=H2) + TAIL, 0),
    ("left-shift-missing-parent", HEAD + "2026-12-25 18:00 HKT | 批准/原文 | " + H1 + " | 用戶先捉 | 未改\n" + TAIL, 1),
    ("hash-short-8", HEAD + row(h="71f99897") + TAIL, 1),
    ("hash-uppercase", HEAD + row(h=H1.upper()) + TAIL, 1),
    ("hash-missing-text", HEAD + row(h="說明文字不是hash") + TAIL, 1),
    ("timestamp-future", HEAD + row(ts="2099-01-01 00:00 HKT") + TAIL, 1),
    ("timestamp-descending", HEAD + row(ts="2026-12-25 18:01 HKT") + row(ts="2026-12-25 18:00 HKT", h=H2) + TAIL, 1),
    ("timestamp-bad-format", HEAD + row(ts="2026/12/25 18:00") + TAIL, 1),
    ("slash-empty-segment", HEAD + row(cat="批准//原文") + TAIL, 1),
    ("slash-trailing", HEAD + row(cat="批准/") + TAIL, 1),
    ("empty-category", HEAD + row(cat="") + TAIL, 1),
    ("parent-bad-format", HEAD + row(parent="night-2026") + TAIL, 1),
    ("empty-parent", HEAD + "|  | 2026-12-25 18:00 HKT | 批准/原文 | " + H1 + " | 用戶先捉 | 未改 |\n" + TAIL, 1),
    ("no-begin-marker", row() + TAIL, 2),
    ("no-end-marker", HEAD + row(), 2),
    ("two-data-zones", HEAD + row() + TAIL + HEAD + row(h=H2) + TAIL, 2),
    ("empty-line-inside", HEAD + row() + "\n" + TAIL, 1),
    ("note-inside", HEAD + row() + "這是備註不是數據\n" + TAIL, 1),
    ("outside-data-row", HEAD + row() + TAIL + row(ts="2026-12-25 18:02 HKT", h=H2), 1),
    ("outside-note-pipes-clean", HEAD + row() + TAIL + "備註 | a | b | c | d\n", 0),
    ("outside-data-row-nospace", HEAD + row() + TAIL + row(ts="2026-12-25 18:02 HKT", h=H2).replace(" | ", "|"), 1),
    ("duplicate-hash-warn-only", HEAD + row() + row(ts="2026-12-25 18:22 HKT") + TAIL, 0),
    ("parent-date-mismatch-warn-only", HEAD + row(parent="2026-12-24-night") + TAIL, 0),
    ("new-row-fixed-two-clean", HEAD + row(ts="2026-12-25 18:21 HKT", cat="總量/外部錨", result="試過失敗") + TAIL, 0),
    ("new-row-missing-fixed-class", HEAD + row(ts="2026-12-25 18:21 HKT", cat="批准/原文", result="試過失敗") + TAIL, 1),
    ("bad-header", "<!-- DATA-BEGIN -->\nWRONG\n"+TAIL, 2),
    ("timestamp-illegal-date", HEAD + row(ts="2026-13-40 99:99 HKT") + TAIL, 1),
    ("new-row-bad-result-vocab", HEAD + row(ts="2026-12-25 18:21 HKT", cat="總量/外部錨", result="未改") + TAIL, 1),
]

# Content assertions: exit code alone can false-green (red for wrong reason).
# Each listed sample must also contain these exact substrings (line/col/期望/實際).
EXPECT_CONTENT = {
    "hash-short-8": ["line=3 col=4", "期望=封存hash 64位小寫hex", "實際='71f99897'"],
    "left-shift-missing-parent": ["line=3 col=1", "缺第1列，整行左移", "實際='2026-12-25 18:00 HKT'"],
    "hash-missing-text": ["line=3 col=4", "實際='說明文字不是hash'"],
    "new-row-missing-fixed-class": ["line=3 col=3", "期望=硬約束固定兩類含總量", "期望=硬約束固定兩類含外部錨"],
    "clean": ["RESULT new_violations=0","known_debt=0"],
    "clean-two-rows": ["RESULT new_violations=0","known_debt=0"],
    "slash-empty-segment": ["期望=硬約束類別 非空斜杠分段無空段"],
    "slash-trailing": ["期望=硬約束類別 非空斜杠分段無空段"],
    "empty-category": ["期望=硬約束類別 非空斜杠分段無空段"],
    "bad-header": ["FATAL: 數據區首行表頭不符"],
    "timestamp-illegal-date": ["合法日期時間"],
    "empty-parent": ["line=3 col=1", "empty-parent:"],
    "timestamp-descending": ["時戳單調不減"],
    "duplicate-hash-warn-only": ["WARN", "hash與line=", "W_HASH_NONE_VERIFIED"],
    "parent-date-mismatch-warn-only": ["WARN", "父編號日期", "W_HASH_NONE_VERIFIED"],
    "no-begin-marker": ["begin=0 end=1"],
    "no-end-marker": ["begin=1 end=0"],
    "two-data-zones": ["begin=2 end=2"],
}

total=[0]
_seen=[]
def _load_expected(text):
    ids=text.split()
    if not ids: return set(),"empty"
    if len(ids)!=len(set(ids)): return set(),"duplicate"
    return set(ids),"ok"
try:
    EXPECTED_IDS,EXPECTED_REASON=_load_expected((HERE/"expected-ids.txt").read_text(encoding="utf-8"))
except FileNotFoundError:
    EXPECTED_IDS,EXPECTED_REASON=set(),"missing"
except (OSError,UnicodeDecodeError):
    EXPECTED_IDS,EXPECTED_REASON=set(),"unreadable"
class _R:
    def __init__(self,returncode,stdout="",stderr=""): self.returncode,self.stdout,self.stderr=returncode,stdout,stderr
def _run(*args,**kw):
    kw.setdefault("capture_output",True); kw.setdefault("text",True); kw.setdefault("timeout",10)
    try: return subprocess.run(*args,**kw)
    except subprocess.TimeoutExpired: return _R(-1,"","timeout")
    except OSError as ex: return _R(-1,"",str(ex))
def _parse_entries(lines):
    entries=[]; seen=set()
    for line in lines:
        if not line.strip() or line.startswith("#"): continue
        parts=line.split(None,2)
        if len(parts)!=3: return None
        hx,sz,name=parts; name=name.strip()
        if not re.fullmatch(r"0|[1-9][0-9]*",sz): return None
        sz=int(sz)
        if not re.fullmatch(r"[0-9a-f]{64}",hx): return None
        if name in seen or name.startswith("/") or name.endswith("/") or "\\" in name or any(p in ("..",".","") for p in name.split("/")): return None
        seen.add(name); entries.append((hx,sz,name))
    return entries or None
def _check_entries(entries, base=HERE):
    if entries is None: return False
    if not entries: return False
    for hx,sz,name in entries:
        try:
            _p=base
            for _part in name.split("/"):
                _p=_p/_part
                if _p.is_symlink(): return False
            if not (base/name).resolve().is_relative_to(base.resolve()): return False
        except (OSError,RuntimeError): return False
        try: data=(base/name).read_bytes()
        except OSError: return False
        if hashlib.sha256(data).hexdigest()!=hx or len(data)!=sz: return False
    return True
_orig_print=print
def print(*a,**k):
 if a and isinstance(a[0],str) and (a[0].startswith("PASS ") or a[0].startswith("FAIL ")):
  total[0]+=1; _seen.append(a[0].split()[1])
 _orig_print(*a,**k)
def main():  # timeout=10 保險絲，無捕獲樣本，不計入判效（外部審查者B方案待用戶裁）
    failed = 0
    for name, content, expect in SAMPLES:
        f = OUT / f"{name}.md"
        f.write_text(content, encoding="utf-8")
        r = _run([sys.executable, str(HERE / "registry-validator.py"), str(f)],
                           capture_output=True, text=True, timeout=10)
        ok = r.returncode == expect and "Traceback" not in r.stderr
        need=EXPECT_CONTENT.get(name,["RESULT"] if expect!=2 else ["FATAL"]); missing=[x for x in need if x not in r.stdout]
        if missing: ok = False
        if not ok: failed += 1
        print(f"{'PASS' if ok else 'FAIL'} {name} expect_exit={expect} actual_exit={r.returncode}" + (f" missing_content={missing}" if missing else ""))
        if not ok:
            print(r.stdout.strip())
    # live registry with debt baseline must have no new violations
    r = _run([sys.executable, str(HERE / "registry-validator.py"),
                        str(HERE / "auto-sample-registry.md"), "--debt",
                        str(HERE / "registry-debt.md")], capture_output=True, text=True, timeout=10)
    ok = r.returncode == 0 and "Traceback" not in r.stderr and "DEBT(D001)" in r.stdout and "實際='71f99897'" in r.stdout and "DEBT(D002)" in r.stdout and "DEBT(D003)" in r.stdout
    if not ok: failed += 1
    print(f"{'PASS' if ok else 'FAIL'} live-registry-debt-baseline expect_exit=0 actual_exit={r.returncode} content_D001_D002={'DEBT(D001)' in r.stdout and 'DEBT(D002)' in r.stdout}")
    # manifest vs actual (hash AND size; malformed/missing = clean FAIL)
    ok=True
    for mf in [HERE/"MANIFEST.sha256",HERE/"AUDIT-MANIFEST.sha256"]:
        try: _entries=_parse_entries(mf.read_text(encoding="utf-8").splitlines())
        except (OSError,UnicodeDecodeError): _entries=None
        if not _check_entries(_entries): ok=False; _orig_print(f"FAIL manifest-mismatch {mf.name}")
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} manifest-vs-actual")
    for _name,_mf in [("root-vs-actual","ROOT.sha256"),("allfiles-vs-actual","ALL-FILES.sha256")]:
        try: _entries=_parse_entries((HERE/_mf).read_text(encoding="utf-8").splitlines())
        except (OSError,UnicodeDecodeError): _entries=None
        _ok=_check_entries(_entries)
        if not _ok: failed+=1
        print(f"{'PASS' if _ok else 'FAIL'} {_name}")
    # Governed scope = this directory (practice/governed), 專案維護者 2026-12-27
    # third option: scan full directory set vs declaration set (generator
    # FILES/files lists plus the 4 sha files). Additions inside governed
    # go red; additions outside governed are NOT detected, boundary explicit.
    import ast as _ast
    _declared=set()
    _orphan_bad=False
    for _gen in ["make.py"]:
        try: _tree=_ast.parse((HERE/_gen).read_text(encoding="utf-8"))
        except (OSError,UnicodeDecodeError,SyntaxError): _orphan_bad=True; continue
        for _node in _tree.body:
            if isinstance(_node,_ast.Assign) and any(getattr(t,"id","") in ("FILES","files","audit_files","root_files") for t in _node.targets):
                try: _declared.update(_ast.literal_eval(_node.value))
                except Exception: _declared.add(f"__literal_eval_failed__:{_gen}")
    _sha={"MANIFEST.sha256","AUDIT-MANIFEST.sha256","ALL-FILES.sha256","ROOT.sha256"}
    _declared|=_sha
    _listed=set(_sha)
    for _mf in ["MANIFEST.sha256","AUDIT-MANIFEST.sha256","ALL-FILES.sha256","ROOT.sha256"]:
        try: _mlines=(HERE/_mf).read_text(encoding="utf-8").splitlines()
        except (OSError,UnicodeDecodeError): _orphan_bad=True; continue
        for _l in _mlines:
            if _l and not _l.startswith("#"):
                _p=_l.split(None,2); _listed.add(_p[2].strip() if len(_p)==3 else _l.split()[-1])
    _actual={_p.relative_to(HERE).as_posix() for _p in HERE.rglob("*") if _p.is_file() and "__pycache__" not in _p.parts and ".git" not in _p.parts and _p.name!=".DS_Store"}
    _orphan=(_declared-_listed)|(_actual-_declared)
    _extra=(_listed-_declared)|(_declared-_actual)
    if _orphan or _extra or _orphan_bad: failed+=1
    print(f"{'PASS' if not _orphan and not _extra and not _orphan_bad else 'FAIL'} package-orphan-check orphan={sorted(_orphan)} extra={sorted(_extra)}")
    # ROOT external anchor: expected full sha256 supplied from outside the
    # package (conversation-sealed). No parameter = explicitly unanchored,
    # never counted as a pass.
    _exp=None
    if "--expected-root-sha256" in sys.argv:
        _i=sys.argv.index("--expected-root-sha256")
        _exp=sys.argv[_i+1] if _i+1<len(sys.argv) else ""
    if _exp is None and "--allow-unanchored" in sys.argv:
        print("ROOT-UNANCHORED explicit --allow-unanchored downgrade; ROOT top anchor not mechanically checked")
    elif _exp is None:
        failed+=1
        print("FAIL root-external-anchor unanchored: supply --expected-root-sha256 from outside, or explicit --allow-unanchored downgrade")
    else:
        try: _actual=hashlib.sha256((HERE/"ROOT.sha256").read_bytes()).hexdigest()
        except OSError: _actual=""
        _ok=_exp==_actual
        if not _ok: failed+=1
        print(f"{'PASS' if _ok else 'FAIL'} root-external-anchor expected={_exp} actual={_actual}")
    # hash-file samples
    try: good=hashlib.sha256((HERE/"MANIFEST.sha256").read_bytes()).hexdigest()
    except OSError: good="0"*64
    for name,hx,expect in [("hash-file-good",good,0),("hash-file-bad","0"*64,1),("hash-file-missing",good,1)]:
        target=str(HERE/"MANIFEST.sha256") if name!="hash-file-missing" else str(HERE/"nope.md")
        r=_run([sys.executable,str(HERE/"registry-validator.py"),str(HERE/"auto-sample-registry.md"),"--debt",str(HERE/"registry-debt.md"),"--hash-file",f"{target}:{hx}"],capture_output=True,text=True,timeout=10)
        ok=r.returncode==expect and "Traceback" not in r.stderr
        if not ok: failed+=1
        print(f"{'PASS' if ok else 'FAIL'} {name} expect={expect} actual={r.returncode}")
    # debt git baseline samples: unchanged vs +1 row (temp debt file, ref HEAD)
    _git=_run(["git","show","HEAD:registry-debt.md"],cwd=HERE,capture_output=True,text=True,timeout=10)
    base_debt=_git.stdout if _git.returncode==0 else ""
    _bl=[l for l in base_debt.splitlines() if l.strip() and not l.startswith("#")]
    swap="\n".join(_bl[1:])+"\nD005 | 4:0123456789abcdef | test | test\n"
    for name,content,expect in [("debt-git-unchanged",base_debt,0),("debt-git-plus-one",base_debt+"D004 | 4:0123456789abcdef | test | test\n",1),("debt-swap-one-for-one",swap,1)]:
        tf=OUT/f"{name}.md"; tf.write_text(content)
        rr=_run([sys.executable,str(HERE/"registry-validator.py"),str(HERE/"auto-sample-registry.md"),"--debt",str(tf),"--debt-max","99","--debt-baseline-from-git","--debt-baseline-ref","HEAD"],capture_output=True,text=True,timeout=10)
        need=["DEBT-GIT baseline_ref="]+(["exceeds git baseline","4:0123456789abcdef"] if expect==1 else ["baseline_rows=","current="])
        missing=[t for t in need if t not in rr.stdout]
        import re as _re
        _m=_re.search(r"baseline_rows=(\d+) current=(\d+)",rr.stdout)
        _num=bool(_m) and int(_m.group(1))>=2 and (int(_m.group(2))==int(_m.group(1))+1 if name=="debt-git-plus-one" else int(_m.group(2))==int(_m.group(1)))
        ok=rr.returncode==expect and not missing and _num and "Traceback" not in rr.stderr
        if not ok: failed+=1
        print(f"{'PASS' if ok else 'FAIL'} {name} expect={expect} actual={rr.returncode}")
    for name,args,expect,need in [("debt-sig-bad",["--debt",str(OUT/"debt-sig-bad.md")],1,["簽名格式不符","bad_sig=1","new_violations=1"]),("debt-over-max",["--debt",str(HERE/"registry-debt.md"),"--debt-max","2"],1,["只減不增"])]:
        if name=="debt-sig-bad": (OUT/"debt-sig-bad.md").write_text("D999 | bad | x | y\n")
        _reg=str(OUT/"clean.md") if name=="debt-sig-bad" else str(HERE/"auto-sample-registry.md")
        r=_run([sys.executable,str(HERE/"registry-validator.py"),_reg]+args,capture_output=True,text=True,timeout=10)
        ok=r.returncode==expect and all(t in r.stdout for t in need) and "Traceback" not in r.stderr
        if not ok: failed+=1
        print(f"{'PASS' if ok else 'FAIL'} {name} expect={expect} actual={r.returncode}")
    r=_run([sys.executable,str(HERE/"registry-validator.py"),str(HERE/"no-such-registry.md")],capture_output=True,text=True,timeout=10)
    ok=r.returncode==2 and "FATAL: registry檔讀不到" in r.stdout and "Traceback" not in r.stderr
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} registry-missing expect=2 actual={r.returncode}")
    r=_run([sys.executable,str(HERE/"registry-validator.py"),str(HERE/"auto-sample-registry.md"),"--debt",str(HERE/"no-such-debt.md")],capture_output=True,text=True,timeout=10)
    ok=r.returncode==2 and "債務檔不存在" in r.stdout and "Traceback" not in r.stderr
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} debt-missing expect=2 actual={r.returncode}")
    r=_run([sys.executable,str(HERE/"registry-validator.py"),str(HERE/"auto-sample-registry.md"),"--debt-max","2"],capture_output=True,text=True,timeout=10)
    ok=r.returncode==2 and "FATAL: --debt-max" in r.stdout and "Traceback" not in r.stderr
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} debt-max-alone-red expect=2 actual={r.returncode}")
    ok=_parse_entries(["bad line"]) is None and _parse_entries(["x"*64+" notsize name.md"]) is None
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} manifest-malformed-red")
    _mf_data=(HERE/"MANIFEST.sha256").read_bytes()
    ok=not _check_entries([(hashlib.sha256(_mf_data).hexdigest(),len(_mf_data)+1,"MANIFEST.sha256")]) and _check_entries([(hashlib.sha256(_mf_data).hexdigest(),len(_mf_data),"MANIFEST.sha256")])
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} root-size-mismatch-red")
    _h="a"*64
    for _name,_lines in [("manifest-empty-red",["# only comment"]),("manifest-duplicate-red",[f"{_h} 1 a.md",f"{'b'*64} 2 a.md"]),("manifest-nonhex-red",["g"*64+" 1 a.md"]),("manifest-traversal-red",[f"{_h} 1 ../a.md"]),("manifest-dotpath-red",[f"{_h} 1 ./a.md"])]:
        ok=_parse_entries(_lines) is None
        if not ok: failed+=1
        print(f"{'PASS' if ok else 'FAIL'} {_name}")
    (OUT/"bad2-debt.md").write_text("D998 | bad | x | y\nD999 | bad2 | x | y\n")
    r=_run([sys.executable,str(HERE/"registry-validator.py"),str(OUT/"clean.md"),"--debt",str(OUT/"bad2-debt.md"),"--debt-max","1"])
    ok=r.returncode==1 and "bad_sig=2" in r.stdout and "total=2" in r.stdout and "new_violations=3" in r.stdout
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} bad-sig-total-red expect=1 actual={r.returncode}")
    ok=_load_expected("a a")==(set(),"duplicate") and _load_expected("")==(set(),"empty") and _load_expected("a b")==({"a","b"},"ok")
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} expected-duplicate-red")
    r=_run([sys.executable,"-c","import time;time.sleep(2)"],timeout=0.1)
    ok=r.returncode==-1 and r.stderr=="timeout"
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} timeout-helper-red")
    (OUT/"badcur-debt.md").write_text("D997 | bad | x | y\n")
    r=_run([sys.executable,str(HERE/"registry-validator.py"),str(OUT/"clean.md"),"--debt",str(OUT/"badcur-debt.md"),"--debt-max","99","--debt-baseline-from-git","--debt-baseline-ref","HEAD"])
    ok=r.returncode==1 and "bad:" in r.stdout and "exceeds git baseline" in r.stdout
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} bad-baseline-red expect=1 actual={r.returncode}")
    _td=OUT/"realfile"; _td.mkdir(exist_ok=True); (_td/"sub").mkdir(exist_ok=True)
    (_td/"sub"/"a.md").write_bytes(b"hello"); _hx=hashlib.sha256(b"hello").hexdigest()
    _sym_ok=True
    for _ln,_tg,_dir in [("link.md",_td/"sub"/"a.md",False),("plink",_td/"sub",True)]:
        try: (_td/_ln).symlink_to(_tg,target_is_directory=_dir)
        except FileExistsError:
            if not (_td/_ln).is_symlink() or (_td/_ln).resolve()!=_tg.resolve(): _sym_ok=False
        except OSError: _sym_ok=False
    ok=_sym_ok and _check_entries([(_hx,5,"sub/a.md")],_td) and not _check_entries([(_hx,5,"link.md")],_td) and not _check_entries([(_hx,5,"plink/a.md")],_td)
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} entry-realfile-red")
    _h="a"*64
    ok=all(_parse_entries([x]) is None for x in [f"{_h} +1 a.md",f"{_h} 01 a.md",f"{_h} 1 a//b.md",f"{_h} 1 a.md/"])
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} entry-pathsize-red")
    (OUT/"outside-cn.md").write_text(dict((n,c) for n,c,e in SAMPLES)["clean"] + "備註 | 檢查/學習 | 2026-12-27-test | abcdef12 | x\n")
    rr=_run([sys.executable,str(HERE/"registry-validator.py"),str(OUT/"outside-cn.md")])
    ok=rr.returncode==1 and "疑似數據行" in rr.stdout
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} outside-chinese-red expect=1 actual={rr.returncode}")
    (_td/"a b.md").write_bytes(b"hello")
    _ent=_parse_entries([f"{_hx} 5 a b.md"])
    ok=_ent==[(_hx,5,"a b.md")] and _check_entries(_ent,_td)
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} manifest-space-name")
    (OUT/"outside-cn-note.md").write_text(dict((n,c) for n,c,e in SAMPLES)["clean"] + "備註 | 檢查 | 學習 | a | b\n")
    rr=_run([sys.executable,str(HERE/"registry-validator.py"),str(OUT/"outside-cn-note.md")])
    ok=rr.returncode==0
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} outside-chinese-note-clean expect=0 actual={rr.returncode}")
    _ent=_parse_entries([f"{_hx} 5 a b.md",f"{'b'*64} 1 c.md"])
    ok=_ent is not None and {e[2] for e in _ent}=={"a b.md","c.md"}
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} space-orphan-listed")
    try: (_td/"broken.md").symlink_to(_td/"no-such.md")
    except FileExistsError: pass
    except OSError: pass
    ok=(_td/"broken.md").is_symlink() and not _check_entries([(_hx,5,"broken.md")],_td)
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} broken-symlink-red")
    # multiset: two identical violations, one debt entry -> one DEBT one NEW
    reg="<!-- DATA-BEGIN -->\n| 父編號 | 時戳HKT | 硬約束類別 | 封存hash | 首捉分類 | 結果 |\n| 2026-12-24-night | 2026-12-24 23:38 HKT | 批准/原文 | 71f99897 | 用戶 | 未改 |\n| 2026-12-24-night | 2026-12-24 23:39 HKT | 批准/原文 | 71f99897 | 用戶 | 未改 |\n<!-- DATA-END -->\n"
    (OUT/"multiset-reg.md").write_text(reg); (OUT/"multiset-debt.md").write_text("D001 | 4:b67aff6714bdf407 | 71f99897 | test\n")
    r=_run([sys.executable,str(HERE/"registry-validator.py"),str(OUT/"multiset-reg.md"),"--debt",str(OUT/"multiset-debt.md")],capture_output=True,text=True,timeout=10)
    ok=r.returncode==1 and "new_violations=1 known_debt=1" in r.stdout and "Traceback" not in r.stderr
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} debt-multiset-excess expect=1 actual={r.returncode}")
    r=_run([sys.executable,str(HERE/"registry-validator.py"),str(OUT/"multiset-reg.md")],capture_output=True,text=True,timeout=10)
    ok=r.returncode==1 and "new_violations=2" in r.stdout and "債務檔" not in r.stdout
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} debt-no-flag expect=1 actual={r.returncode}")
    (OUT/"multiset-debt2.md").write_text("D001 | 4:b67aff6714bdf407 | 71f99897 | test\nD006 | 4:b67aff6714bdf407 | 71f99897 | test2\n")
    r=_run([sys.executable,str(HERE/"registry-validator.py"),str(OUT/"multiset-reg.md"),"--debt",str(OUT/"multiset-debt2.md"),"--debt-max","99"],capture_output=True,text=True,timeout=10)
    ok=r.returncode==0 and "new_violations=0 known_debt=2" in r.stdout
    if not ok: failed+=1
    print(f"{'PASS' if ok else 'FAIL'} debt-multiset-match expect=0 actual={r.returncode}")
    for name,data,need in [("encoding-bom",b"\xef\xbb\xbfx","BOM"),("encoding-invalid",b"\xff\xfe","非合法UTF-8")]:
        (OUT/f"{name}.md").write_bytes(data)
        r=_run([sys.executable,str(HERE/"registry-validator.py"),str(OUT/f"{name}.md")],capture_output=True,text=True,timeout=10)
        ok=r.returncode==2 and need in r.stdout and "Traceback" not in r.stderr
        if not ok: failed+=1
        print(f"{'PASS' if ok else 'FAIL'} {name} expect=2 actual={r.returncode}")
    hdr="<!-- DATA-BEGIN -->\n| 父編號 | 時戳HKT | 硬約束類別 | 封存hash | 首捉分類 | 結果 |\n"
    row=lambda h,t="2026-12-24 23:38 HKT": f"| 2026-12-24-night | {t} | 總量/外部錨 | {h} | 用戶 | 未試 |\n"
    cases=[("meta-hash-flip",hdr+row("a"*63+"g")+"<!-- DATA-END -->\n",1,["col=4","封存hash"]),("meta-append-legal",hdr+row("a"*64)+row("b"*64,"2026-12-24 23:39 HKT")+"<!-- DATA-END -->\n",0,["new_violations=0"]),("meta-swap-same-time",hdr+row("b"*64)+row("a"*64)+"<!-- DATA-END -->\n",0,["new_violations=0"])]
    for name,reg,exp,need in cases:
        (OUT/f"{name}.md").write_text(reg)
        r=_run([sys.executable,str(HERE/"registry-validator.py"),str(OUT/f"{name}.md")],capture_output=True,text=True,timeout=10)
        ok=r.returncode==exp and all(t in r.stdout for t in need) and "Traceback" not in r.stderr
        if not ok: failed+=1
        print(f"{'PASS' if ok else 'FAIL'} {name} expect={exp} actual={r.returncode}")
    r=_run([sys.executable,str(HERE/"self-test.py")],capture_output=True,text=True,timeout=10); ok=r.returncode==0 and "SELFTEST failed=0" in r.stdout and "missing-ref-red" in r.stdout; print(f"{'PASS' if ok else 'FAIL'} self-test-hook"); failed+=not ok
    # judge qualification negative tests (five holes + H1-H5)
    _head=_run(["git","rev-parse","HEAD"],capture_output=True,text=True).stdout.strip()
    _c2=[l.split("|")[2] for l in (HERE/"delivery-registry.md").read_text().splitlines() if l.startswith("2|")][0]
    _c6=[l.split("|")[2] for l in (HERE/"delivery-registry.md").read_text().splitlines() if l.startswith("6|")][0]
    _jcases=[("judge-no-timestamp","PASS sampleX\n","INDETERMINATE sampleX reason=missing-minute-timestamp"),
    ("judge-signer","PASS sampleG 2026-12-28T18:00 by=reviewer-Claude scope=delivery source=external evidence=commit:"+_head+"\n","signer-not-allowlisted"),
    ("judge-future","PASS sampleF 2027-06-01T00:00 by=專案維護者 scope=delivery source=external evidence=commit:"+_head+"\n","future-timestamp"),
    ("judge-pending-expired","PASS sampleOld 2026-12-01T00:00 by=專案維護者 scope=delivery source=self\n","pending-expired"),
    ("judge-source-allowlist","PASS sampleH1 2026-12-28T18:00 by=專案維護者 scope=delivery source=SELF evidence=commit:"+_head+"\n","source-not-allowlisted:SELF"),
    ("judge-ambiguous","PASS sampleH2 2026-12-28T18:00 by=專案維護者 scope=delivery source=self source=external evidence=commit:"+_head+"\n","ambiguous-line"),
    ("judge-unregistered","PASS sampleOK 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:"+_head+"\n","unregistered-id"),
    ("judge-duplicate-id","FAIL sample2 2026-12-27\nFAIL sample2 2026-12-27\n","duplicate-id"),
    ("judge-scope-excluded","PASS sample6 2026-12-28T18:00 by=專案維護者 scope=delete-pyc source=self\n","scope-not-allowlisted:delete-pyc"),
    ("judge-unknown-verdict","PASSS sample7 2026-12-28T18:00 by=專案維護者 scope=delivery source=self\n","unknown-verdict:PASSS"),
    ("judge-missing-scope-fail","FAIL sample7 2026-12-28T18:00 by=專案維護者 source=self\n","missing-scope"),
    ("judge-multi-timestamp","PASS sample7 2026-12-28T18:00 2027-06-01T00:00 by=專案維護者 scope=delivery source=self\n","ambiguous-timestamp"),
    ("judge-unregistered-evidence-poison","PASS sampleA 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:"+_head+"\nPASS sampleB 2026-12-28T18:01 by=專案維護者 scope=delivery source=external evidence=commit:"+_head+"\n","unregistered-id"),
    ("judge-grandfather-path","FAIL sample2 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:"+_head+"\n","GRANDFATHERED sample2"),
    ("judge-grandfather-fail-enters-window","FAIL sample2 2026-12-27\n","window=1/9"),
    ("judge-m1-scope-typo-fail","FAIL sample7 2026-12-28T18:00 by=專案維護者 source=self scope=deliverY\n","scope-not-allowlisted:deliverY"),
    ("judge-m2-revive-excluded","EXCLUDED sample6 hygiene 2026-12-28\nPASS sample6 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:"+_c6+"\n","duplicate-id"),
    ("judge-m3-future-unregistered","PASS sampleUnreg 2027-06-01T00:00 by=專案維護者 scope=delivery source=self\n","future-timestamp-unregistered"),
    ("judge-m4-correction","PASS sample7 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:"+_head+"\nPASS sample7 2026-12-28T18:01 by=專案維護者 scope=delivery source=self\n","self-signed-pass"),
    ("judge-atk-a-unrecorded-excluded","EXCLUDED sample7 pre-excluded 2026-12-28\nFAIL sample7 2026-12-28T18:00 by=專案維護者 scope=delivery source=self\n","unrecorded-excluded"),
    ("judge-atk-b-verdict-conflict","PASS sample2 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:"+_c2+"\n","verdict-conflict"),
    ("judge-atk-c-evidence-poison","PASS sampleFake 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:"+_head+"\nFAIL sample7 2026-12-28T18:01 by=專案維護者 scope=delivery source=self\n","unregistered-id"),
    ("judge-verdict-conflict","PASS sample3 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:"+_c2+"\n","verdict-conflict")]
    for _name,_data,_need in _jcases:
        (OUT/f"{_name}.log").write_text(_data)
        _r=_run([sys.executable,str(HERE/"make.py"),"judge","--log",str(OUT/f"{_name}.log")],capture_output=True,text=True,timeout=10)
        _ok=_need in _r.stdout and ("window=0/9" in _r.stdout or "window=1/9" in _r.stdout) and _r.returncode==3 and "fails=" in _r.stdout and "pending=" in _r.stdout
        print(f"{'PASS' if _ok else 'FAIL'} {_name}"); failed+=not _ok
    (OUT/"judge-quality-fail.log").write_text("FAIL sample7 2026-12-28T18:00 by=專案維護者 scope=delivery source=self\nFAIL sample8 2026-12-28T18:01 by=專案維護者 scope=delivery source=self\nFAIL sample9 2026-12-28T18:02 by=專案維護者 scope=delivery source=self\n")
    (OUT/"judge-quality-registry.md").write_text((HERE/"delivery-registry.md").read_text()+"7|sample7|unknown|delivery|self|FAIL|2026-12-28|專案維護者|none|test\n8|sample8|unknown|delivery|self|FAIL|2026-12-28|專案維護者|none|test\n9|sample9|unknown|delivery|self|FAIL|2026-12-28|專案維護者|none|test\n")
    _r=_run([sys.executable,str(HERE/"make.py"),"judge","--log",str(OUT/"judge-quality-fail.log"),"--registry",str(OUT/"judge-quality-registry.md")],capture_output=True,text=True,timeout=10)
    _ok=_r.returncode==6 and "QUALITY-FAIL" in _r.stderr and "active_fails=3/2" in _r.stdout
    print(f"{'PASS' if _ok else 'FAIL'} judge-quality-fail"); failed+=not _ok
    (OUT/"fixture-registry.md").write_text((HERE/"delivery-registry.md").read_text()+f"10|sampleX|{_head}|delivery|external|PASS|2026-12-28|專案維護者|commit:{_head}|fixture\n11|sampleY|{_head}|delivery|external|PASS|2026-12-28|專案維護者|commit:{_head}|fixture\n")
    (OUT/"fixture-pass.log").write_text(f"PASS sampleX 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:{_head}\n")
    _r=_run([sys.executable,str(HERE/"make.py"),"judge","--log",str(OUT/"fixture-pass.log"),"--registry",str(OUT/"fixture-registry.md")],capture_output=True,text=True,timeout=10)
    _ok="window=1/9" in _r.stdout and "pending=0" in _r.stdout; print(f"{'PASS' if _ok else 'FAIL'} fixture-pass"); failed+=not _ok
    (OUT/"fixture-reused.log").write_text(f"PASS sampleX 2026-12-28T18:00 by=專案維護者 scope=delivery source=external evidence=commit:{_head}\nPASS sampleY 2026-12-28T18:01 by=專案維護者 scope=delivery source=external evidence=commit:{_head}\n")
    _r=_run([sys.executable,str(HERE/"make.py"),"judge","--log",str(OUT/"fixture-reused.log"),"--registry",str(OUT/"fixture-registry.md")],capture_output=True,text=True,timeout=10)
    _ok="evidence-reused" in _r.stdout and "WARN EVIDENCE-REUSED" in _r.stdout; print(f"{'PASS' if _ok else 'FAIL'} fixture-reused"); failed+=not _ok
    _exp_ids=set(EXPECTED_IDS)
    if "--allow-unanchored" in sys.argv and "--expected-root-sha256" not in sys.argv: _exp_ids.discard("root-external-anchor")
    _missing=sorted(_exp_ids-set(_seen)); _extra=sorted(set(_seen)-_exp_ids)
    if _missing or _extra or len(_seen)!=len(set(_seen)):
        failed+=1; _orig_print(f"FAIL denominator-set expected={EXPECTED_REASON} missing={_missing} extra={_extra} dup={len(_seen)-len(set(_seen))}")
    _mode="anchored" if "--expected-root-sha256" in sys.argv else ("allow-unanchored" if "--allow-unanchored" in sys.argv else "unanchored")
    import subprocess as _sp; _c=open("policy/reviewed-by-cutoff").read().splitlines()[0]; _ok=_sp.run(["git","merge-base","--is-ancestor",_c,"HEAD"]).returncode==0; print(f"SENTINEL ancestor={_ok} skipped={0 if _ok else 1}")
    print(f"RESULT samples={total[0]} failed={failed} mode={_mode} expected={EXPECTED_REASON}")
    try:
        _log=HERE.parent/"logs"/"regression.log"; _log.parent.mkdir(parents=True,exist_ok=True)
        _root=hashlib.sha256((HERE/"ROOT.sha256").read_bytes()).hexdigest()
        _exp=sys.argv[sys.argv.index("--expected-root-sha256")+1] if "--expected-root-sha256" in sys.argv and sys.argv.index("--expected-root-sha256")+1<len(sys.argv) else "-"
        with _log.open("a",encoding="utf-8") as _f:_f.write(f"{datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds')} samples={total[0]} failed={failed} mode={_mode} root={_root} expected_root={_exp} root_match={_root==_exp}\n")
    except OSError as _ex: print(f"WARN regression-log {_ex}")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
