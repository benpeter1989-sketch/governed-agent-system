- [ ] pack 内 3 处旧锚值待标记 —— close when: pack 下次变更时一并处理
# 已知債務清單（新增需登記理由）
# 格式：ID | 簽名(col:sha256(實際值)前16位hex，無行號，行移不失效) | 實際值 | 說明
高3 judge close when window9
存量例外 self-test.py reviewed-baseline.txt delivery-checklist.md verify-anchor.sh .githooks
D001-D003見registry-debt.md，不重複。
- [x] P0 hash未復核WARN —— close when: validator輸出WARN且假hash不靜默
- [x] P0 策略常量外置policy/reviewed-by-cutoff —— close when: 刪檔seal FAIL、入MANIFEST
- [x] P0 regression封印 —— close when: run-regression.py在MANIFEST（已在）

- [x] P0 hash-verify policy化 policy/hash-verify-required
- [x] P0 cutoff不可達W_CUTOFF_SHA_UNREACHABLE
- [x] P0 regression隔離:當前repo,72適用本repo狀態,git case用現歷史
combo optional+off rc0 required+off rc2 optional+trust warn required+trust block
4combo seal-before not cover seal chain; trust NEW not in debt pool B; policy manifest first trim exact
manifest existence validator integrity seal verify; SUMMARY META DATA LEDGER; dev-unsealed
5P0 reconcile: manifest2level no, manifest absent no, undeclared no, overlap no, SUMMARY no; escape usable_for_delivery=false; schema v1
answer B; pending-fix; mutation red; escape devalue
no 2level; true policy test; correct 78a; mutation entry only; escape escaped:true
withdraw no2level; duty split; term no reuse; append correction
ban liangji existence integrity gate; 3assert exit4; ERRATA
gate common no expected; exit4 5; gate negative tmp

候選(2026-12-28 專案維護者)：第二選項全部共識P1P2入候選，下次再固化：多故障收集5>4、4組合正向tmp-repo、逃生門狀態機、gate防誤操作文檔。未批准實作。

排程(2026-12-28 專案維護者)：P1/P2候選於judge窗補滿9個真樣本後檢查固化；現2/9 fails2，需7個新真樣本且fails<=2；真樣本=入judge窗外部判實質交付，非文件輪/合成；未達不固化。

候選P0.5(2026-12-28 專案維護者批准入候選等9真樣本)：四場景自動化72->76、變異斷言exit5消失、gates docstring防誤操作+失效現場、機械審計run-regression:358裸讀cutoff/strict-mode無業務讀者、禁glob policy。未批准即做。

候選P0.5六行(2026-12-28 專案維護者批准等9樣本)：gate三負向72->75變異exit5消失；grep審計judge/exclusions/baseline/strict/cutoff裸讀；CLI單向只收緊；verify --root唯一注入缺失FAIL；exit3escaped6內部7樣本不足2收窄；W_CUTOFF不升級。ERRATA更正：strict trust升級/信任NEW不進debt未實現、reviewed-check非開頭、exit2/3以DECISIONS為準、問題表20非4。

兜底C(專案維護者批准)：judge第3FAIL gate三負測立即插隊，責任專案維護者的Muse。

五問候選等9(專案維護者批准)：Q1判據分層require_in白名單/judge鏈快照 Q2exit8/9先修DECISIONS矛盾 Q3兜底B gate-check.log觸發即做 Q4隔離無替代明寫 Q5anchors值對話序git未證。

評價建議候選等9(專案維護者批准)：seal警告/CI模板/一頁紙。
候選等9(2026-12-28)：覆蓋等式、受管集合唯一來源、預登記為何實質、熔斷恢復、pack舊錨。
