# 交付前核對
原文逐字、bytes、hash、封存、HEAD全長，缺一不送。拒收追問validator為何沒攔。
誰對：專案維護者的Muse送獨立審查者的Muse前逐項對。何時：每次實質送出前。留痕：拒收記次，今晚3次。
exit2兩層：輸入層文件不存在/編碼/參數，結構層表頭/標記。編碼前置條件失敗非數據違規。
批次標籤無清單，引用條件性不能查，解除條件建批次標籤名冊。
效力邊界：自對抓知道該交沒交，抓不住不知道自己不知道；外部拒收才是閘，兩道並存。留痕記分類答案非次數。
分工：用戶方向，專案維護者的Muse執行+交付核對，獨立審查者的Muse外部閘。NEW違規先問規則錯定數據錯，唔自動修數據。validator停磨，力投交付流程。
批准分工2026-12-25：專案維護者的Muse交付核對，獨立審查者的Muse拒收+質疑規則，規則疑錯先登記不修數據。
拒收後問點解唔在清單，補入標來源。NEW寫一句點解數據錯唔係規則錯，寫唔出掛起。拒收案例原樣變回歸樣本。
七軸（2026-12-27外部審查者多角度糾正）：角色、環境、時序、輸入、規模、失敗、繞過。每軸至少一對抗用例，未走明寫未清數，不沉默跳過，不報全清。
先三軸紅測：繞過（--allow-hits 999拒、commit後diff拒、只改錨拒）、輸入（expect files非list拒、expires>90天拒、shell注入拒）、失敗（unscannable拒、hits拒、docs缺檔拒）。紅測不過不送。
剛性兩條：ROOT hash包外對話備份；ROOT變更commit必須含 Reviewed-by: <獨立方>，無則不送。其餘commit Reviewed-by軟門禁，缺失警告不阻斷，release強制。
ROOT外錨固定落點當前對話；ROOT變更後新sha256抄錄對話，未同步不送。
generated-at不進MANIFEST，落包外logs/build.log。

ALL --check平時drift append必紅，只發版封存窗口跑。approved-by與Reviewed-by同源一次簽字兩處。包內hash可一致重算偽造，防篡改只靠包外ROOT hash。commit後git cat-file blob HEAD:governed-7.9/ROOT.sha256|sha256sum復核。
Reviewed-by由獨立審查者簽scope+hash，PASS由專案維護者簽；reviewed-check只認字符串，機械攔不住自審靠人守。
教核法（外部審查者2026-12-27）：先核bytes/hash再行號；validator簽名不含行號multiset、左移補齊、時戳單調；regression三重判據exit+無Traceback+內容、分母expected-ids、外錨不帶紅、orphan三方；gate白名單三態diff三段寧拒勿放；執行層源码齊、簽字獨立、互釘算術逐項勾。
七軸四軸補走：角色owner/Muse分、環境.git排除、時序commit後diff、規模分母外部枚舉，未清數=0。
生成器改動同commit寫明行號原因；降級必WARN留痕；fallback單一來源失敗即失敗；外錨靠git log。
