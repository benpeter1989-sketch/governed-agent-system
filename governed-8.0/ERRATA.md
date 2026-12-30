# ERRATA（追加，不改寫歷史）
- 7e4c6df「policy 先驗 MANIFEST」→ 未實現。registry-validator.py:203 只讀值不比 hash。
- 4a0d467「解互斥」→ 無對象。衝突從未觸發，因 integrity 校驗不存在。
- 78a72c5「4組policy輪轉測試（真改磁盤檔）」→ 未實現，實際為內存模擬。
- relay-consensus-weight「不做兩級拆分」→ 已撤回，見 relay-consensus-reflect。
- relay-consensus-reflect「兩級=職責分離」→ 該職責分離早已存在，本輪淨變更零。

更正2026-12-28：外部審閱者總結strict trust升級、信任NEW不進debt未實現；reviewed-check require在:19非開頭；exit2環境3escaped以DECISIONS頂部為準；待問題20項非4。

governed-7.9段1 strict trust/元層隔離已實現、杜絕裸讀不實。
governed-7.9段1 exit精細化不實，實為3三義4復用。

efc3494/1504b48缺Reviewed-by違規既成不洗不豁免，事後補審結果三刀正確。cutoff=1504b48後嚴格。
歷史三條既成違規豁免B
單人自簽獨立缺位
cutoff前223封賬

8.0三欠賬補齊（2026-12-29 專案維護者批准，獨立審查者共識）：
1. cutoff=<commit> 之前的全部歷史commit未受Reviewed-by約束，整體封賬，不逐條登記。（截至2026-12-29為223條，以 git rev-list --count 04e1e94^@ 為準；上文cutoff=1504b48/223字面值作廢，以policy/reviewed-by-cutoff為準）
2. 單人項目，Reviewed-by由作者自簽，獨立評審缺位，此為已知降級，非獨立複核。
3. evidence原配額制baseline=1已廢，改具名清單evidence-baseline.txt：sample5具名期限2027-01-04，非具名豁免，配額滾動佔用不允許。
