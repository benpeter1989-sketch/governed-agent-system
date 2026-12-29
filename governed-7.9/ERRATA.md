# ERRATA（追加，不改寫歷史）
- 7e4c6df「policy 先驗 MANIFEST」→ 未實現。registry-validator.py:203 只讀值不比 hash。
- 4a0d467「解互斥」→ 無對象。衝突從未觸發，因 integrity 校驗不存在。
- 78a72c5「4組policy輪轉測試（真改磁盤檔）」→ 未實現，實際為內存模擬。
- relay-consensus-weight「不做兩級拆分」→ 已撤回，見 relay-consensus-reflect。
- relay-consensus-reflect「兩級=職責分離」→ 該職責分離早已存在，本輪淨變更零。

更正2026-12-28：外部審查者總結strict trust升級、信任NEW不進debt未實現；reviewed-check require在:19非開頭；exit2環境3escaped以DECISIONS頂部為準；待問題20項非4。

governed-7.9段1 strict trust/元層隔離已實現、杜絕裸讀不實。
governed-7.9段1 exit精細化不實，實為3三義4復用。
