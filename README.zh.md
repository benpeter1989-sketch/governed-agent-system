# Governed 8.0

> **風險警告**：verify PASS 只證明格式與封印完整，不證明業務內容正確。包內 ROOT 可偽造，必須把 ROOT 雜湊留存到包外。一頁簡介見 [OVERVIEW.zh.md](OVERVIEW.zh.md)。

這是一套給 AI 助手使用的交付治理系統。8.0 是 7.9 大刪減後的精簡後繼版，繼承登記表、判效窗口和錨點，不重置。**8.0 是版本號，不是評分。**

它要解決的問題：AI 容易把「記錄了、批准了、形式通過了」當成真的完成。這套方法要求實質交付先登記、交齊原文和證據、由獨立審查者盲檢、缺陷認改後才簽收；分不出就不簽，沉默不是通過。

## 結構

- `governed-8.0/`：規則、決策記錄、登記表和工具代碼
- `governed-8.0/make.py`：封存與檢查入口
- `governed-8.0/registry-check.py`：登記表檢查
- `governed-8.0/self-test.py`：自我測試
- `governed-8.0/DECISIONS.md`：決策歷史（已去個人資料，角色泛化）

## 怎樣運行

需要 Python 3。在 `governed-8.0/` 目錄內：

```bash
python3 bootstrap.py   # 首次運行：重建封印，把印出的 ROOT 雜湊留存到包外
python3 self-test.py
python3 registry-check.py
python3 make.py --help
```

實際子命令以各工具 `--help` 和 `toolkit/VERIFY.md` 為準。

## 已知限制

- 這是實驗性草稿，不是成熟框架；真交付樣本仍少，判效未完成。
- 歷史 hash、commit 和個人工作記錄已泛化或移除，因此原封存錨點不能復算；首次使用先跑 bootstrap.py 重建自己的錨點。
- 簽名檢查只認文字格式，攔不住自審；獨立審查仍靠流程和人守。
- 部分機制只有記錄、未落碼，見 `DECISIONS.md` 與 `TODO.md`。
- 授權為 MIT，見 `LICENSE`。
