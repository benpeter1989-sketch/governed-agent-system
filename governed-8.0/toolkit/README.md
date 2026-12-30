# 工具包觸發位置
交付前：run-regression.py、delivery-checklist
改檔後：make.py manifest
分類：支柱validator/regression，外牆checklist，連接cross-consistency，機器mutation/matrix
改檔後：toolkit/docs-drift.py（文檔引用失效 exit5，白名單須理由+到期）
交付前：delivery-gate.py 分母外部枚舉/三態 unresolved exit3、diff drift exit4；hash只證同一bytes不證正確

orphan只governed內，界外新增不檢，明示取舍。AUDIT覆蓋checklist，包不含AUDIT正文。

重生順序 all-files -> audit -> manifest -> root。
邊界：防不住owner作惡、對話信道被換、生成器一致重寫、沒跑聲稱跑了。信任根=git歷史+人review+對話外錨。

lint-fixture標記豁免fixture hash

## lint fixture豁免
只豁免行，非測試禁用。
