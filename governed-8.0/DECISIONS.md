定位：機器只驗資格，攔截依賴人工執行；窗口計數描述性非門禁。
ERRATA見ERRATA.md，引用舊commit前必查。exit契約：1=NEW 2=環境(含gate後業務前置失敗) 3=escaped 4=existence/orphan 5=integrity。gate只防誤操作不防攻擊。
# DECISIONS 2026-12-28
甲滑窗最新9 fails<=2，不降9，乙pass9否決。drift-log/batch-tags刪。exit1業務2環境3未定。probe1無簽名2子串3註釋免死全堵。PASS外部判不自填，PASS判者專案維護者/下游/客觀事實，獨立審查者 Muse與外部模型A只審查。窗口[F,F]需7 PASS，FAIL多補1。凍結解除：selfcheck填不出/外部格式/假陰性實證。等真交付不造假。
觸發判據（外部模型A提出，獨立審查者 Muse共識，專案維護者批准2026-12-28）：有人依賴做決定/事後可能質疑/跨時間或人，任一命中走四段鏈；專案維護者有機會真問，實質結論不輕豁免；不確定預設走，豁免理由交付前說清，既有記錄須能獨立重建才豁免；一次性探索/可重做/無下游不走。漏走計失敗，誰記FAIL未定。
判者scope（外部模型A分析，獨立審查者 Muse共識，專案維護者批准2026-12-28）：PASS簽字者專案維護者(scope視源頭)/下游使用者/客觀事實；獨立審查者 Muse與外部模型A只作邏輯一致性審查，提請復核不是否決，須寫輸入與未核，可駁倒，不簽PASS不背真實。PASS行強制by=/scope=/source=/reviewed=reviewer-Muse@ts,yuanbao@ts，簽字晚於審查，附核過座標清單，無座標不算。專案維護者自述pass容易、看著合理有時分不出：分不出不簽，沉默/合理印象非PASS。未簽可枚舉留名：證據不清限期補證逾期FAIL；證據齊雙審無未解矛盾但簽字者分不出，歸檔不作樣本。UNSIGNED狀態詞待第一未簽樣本再定，工具凍結。窗口綠不等全部源頭為真，scope分布待首樣本再議。

## 壓力測試改進與上限（2026-12-28，外部模型A提、獨立審查者 Muse共識、專案維護者批准）
- 審查復算所有可復算數字，PASS座標記復算結果（如coords=source.txt:L2-L9 sum=80 count=8），不只記命令；結果與結論並排對撞。
- 座標給全檔指紋與摘錄範圍：coords=<檔> total=<bytes> lines=<行數> sha256=<全檔64位> excerpt=<範圍>；展示不全即該段不成立，不是存疑待查。
- 上限：四段鏈在無獨立通道下只保證自洽、可復算數字正確、展示範圍完整；不保證原文真實、摘錄代表性、推理有效。選擇性摘錄、因果誤推、措辭誤導雙審攔不住。雙審通過不得當真實證明。
- 壓力測試TEST不進judge：雙審攔下82對80，專案維護者自述真不會留意那兩數，簽字不得靠其留意。

## 審查者定位（2026-12-28，外部模型A提、獨立審查者 Muse共識、專案維護者批准）
審查者只出可復算指控，不出評價。凡「我認為/我傾向/更好」無可驗證矛盾或數字者，當噪音打折。此限外部模型A、獨立審查者 Muse、專案維護者的Muse三方。修正只證會改，不證改對。
執行者按角色不按人：外部審查者可換（外部模型A或其他外部審閱者），誰審誰受限；接收方標記越界評價並要求改可復算指控。獨立審查者 Muse固定盲檢，外部審查可換。專案維護者的Muse評價由獨立審查者 Muse標記，反之亦然。

## source 判定（2026-12-28 專案維護者 批准）
- source 不由提交者自填：接收方按材料判；external 須附原始出處／連結／第三方存證，空口不算。
- source=self 原物須在包外；驗收記錄原物落點座標（路徑／對話時間／bytes／hash），包內原物只算自證。

- ANCHORS追認提交者寫，每次追加單獨commit，git blame可查。落點權威：對話>commit message>文件。被核留痕不新增機制，git log與對話即留痕。（專案維護者批准2026-12-28）

- ROOT歷史靠commit trailer Anchor-Root-Sha256累積，不另建表；ANCHORS只記pack凍結。（專案維護者批准2026-12-28）

- sample5剔除不計分母留名，baseline降0，window非健康度。（專案維護者批准2026-12-28）[superseded by H1-H5: baseline=1 INDETERMINATE]

- hook計劃.githooks，本機系統強制/dev/null，實際靠verify-anchor.sh手動跑；exclusions剔除成本高是設計。

- 本環境core.hooksPath被系統改/dev/null，hook不運行，trailer靠人工核；.githooks入受管。（專案維護者批准2026-12-28）

系統策略強制core.hooksPath=/dev/null，不可改回。已查無filter。verify-anchor.sh與.githooks同源改兩處；受管不等生效。

- commit後立即跑verify-anchor.sh輸出貼對話；事後可查非事前防止。2026-12-28已查無filter.*.clean/smudge：git config --list --show-origin

- 順序：commit→verify→通過→寫ANCHORS→再commit。


- AUDIT定義已遷至AUDIT首行；AUDIT靜態清單+scope，scope變才變。

- validator規則：父編號必填、時戳格式、hash全長、字段數、結果詞彙；改validator視同改規則須Reviewed-by。（專案維護者批准2026-12-28）
- 准入規則：MANIFEST運行工具，ALL-FILES記錄/規範，AUDIT審計產物；新文件專案維護者判，判據用途非格式；DECISIONS雖在ALL-FILES適用修訂非append-only；治理元文件ANCHORS/TODO/RULES/RECORDS不進三表避免錨高頻；seal重算三表全部內項；judge.log受管代價接受權威保護。（專案維護者批准2026-12-28）
- 存量不遷新件新規：self-test/reviewed-baseline/delivery-checklist/verify/githooks存量例外記名；DECISIONS在ALL-FILES適用修訂不受append-only；seal腳本make.py受管commit前跑輸出貼對話；治理元文件不進低頻避免錨高頻。（專案維護者批准2026-12-28）
## 框架
防范对象專案維護者的Muse貌似合理產物；监察獨立審查者 Muse不共享上下文，Reviewed-by带scope+hash+模型/会话；專案維護者决定锚定要求执行证据不声称审过。AUDIT-MANIFEST为正名，AUDIT口头简称。（專案維護者批准2026-12-28）
- Reviewed-by保留雙向scope：Scope-covered/Scope-not-covered，空等於聲稱全覆蓋。（專案維護者批准2026-12-28）
- 斷言層assert.py，分類減：三表存量不遷，新件只分受管/不受管。（專案維護者批准2026-12-28）
assert.py 存量例外記名
- 分類維持三表，assert.py入受管待make清單，80硬編碼源stress。（專案維護者批准2026-12-28）
權限分關：事實類自己關，方法類派生，治理類等確認。高3未知需最小通過樣本。

可修全修2026-12-28：assert.py入MANIFEST受管；ANCHORS補全hash；R006保留TEST性質只判聲明錯；judge加--log供臨時通過路徑測試不入真log；lint行號改enumerate；變因由git diff --name-only派生人只補改成什麼及為什麼；活數字只source加assert派生，sealed/delivery為歷史快照不跟改。高1治理等確認未修。
措辭更正：judge通過路徑代碼已驗證（合成9），真樣本通過仍未驗證。治理四檔入ALL-FILES代價：TODO高頻改致ROOT高頻變，錨日常化；為修orphan接受，待評估移出並改regression豁免。歷史快照82已改80，現無82；R001已標superseded R006。中8 hash來源git rev-parse查得，pack值原行已有。
判法：不看說什麼，看被推時給不給可復算、判錯認不認；格式是把能追問凍進文件。靜態報告不會回答，辨人不等於辨報告。
assert假更正：原只斷言count，OK為印字；現斷言sum==80（R006判值）且source入受管stress-source.txt。lint只掃py，md未覆蓋；hook不運行受管不生效；delivery-gate --allow-hits死參數。
可解決全修：SCOPE.md獨立；lint掃md截短sha；allow-hits>0拒；hook/verify查scope簽名，專案維護者只簽Acceptance-by不冒Reviewed-by，hook本環境仍不運行靠verify。
守衛守衛：assert讀不到聲明fail-closed exit1；orphan雙向入seal gate；聲稱附命令加輸出，形容詞不算；打包保真另記，打包md不等倉庫，給字節一致包或先說裁剪。

CLI單向：只能收緊不能放鬆，policy=required時CLI無法降級。verify --root唯一合法注入點，缺失FAIL不fallback。判據judge/exclusions/baseline刻意裸讀，風險已知篡改不可檢測。strict-mode已下線未實現勿使用。兜底C：judge第3FAIL gate測試插隊，責任專案維護者的Muse。

澄清2026-12-28：生產唯一來源、驗證獨立複算Σ等式/白名單；ROOT按seal邊界換新舊錨標歷史；三負測不入9分母；整包hash先修尾段再貼。

錨登記2026-12-28 ROOT53a42136舊47493070歷史 capture60/62vs61/62尾段3324

熔斷恢復續算不重置2026-12-28；下樣本預登記為何實質範圍驗收。

預登記預設入窗2026-12-28排除事前理由外部簽舊漏計claimed分母不完整

窗口滑動最近9未滿增長滿後滑出 專案維護者驗收非完全獨立 模板跨線轉述 熔斷兜底C交付不停

綁可觀察事件對賬2026-12-28交付commit轉述孤兒即漏

總規則骨幹2026-12-28可觀察事件先登記預設入賬缺證據拒收停

7.9唯一運行入口（2026-12-28 專案維護者批准，獨立審查者的Claude共識）：
1. 執行方 Muse所有運行先入7.9或其後繼版本；不在7.9登記、或不被7.9引用，不算已運行，不能憑散落記憶直接做。
2. 「包含所有」指入口與索引全覆蓋；領域內容可以外置，但必須被7.9引用才生效，不要求內容全搬入。
3. 入口缺口不等9：輸入資格檢查、到達全量枚舉、外部簽與剔除權、分母審計、定義條款化；新機制優化才等9。
4. 後繼版本繼承登記冊、judge窗口與錨鏈，改名或升版不重置；7.8作目的被7.9引用，不平行運行。
5. 驗證真運行：事件總數＝登記＋事前排除，孤兒為0；缺證據真拒收；外部對賬。口頭聲稱不算。

P0定義與資格（2026-12-28 專案維護者批准按共識，兩位外部審閱者分源覆核、獨立審查者的Claude共識）：
1. 事件由客觀發生定義：凡git歷史、對話記錄、外部回執三源可觀察的運行皆為事件；登記是義務，不是效力前提。未登記的已運行是孤兒違規，須補登記入審計。「不登記」只令執行者不能claiming完成，不能免除判責。此條取代唯一入口第1條中「不算已運行」的免責讀法。
2. 實質交付：有外部source證據、交付物可復算、接收方或下游事實可核的交付。衛生、文件輪、合成、清理、重封不是實質交付，scope屬hygiene/delete-pyc/file/document/synthetic/cleanup/reseal者一律EXCLUDED，須事前定義reason，不入judge窗、不計分母、不入INDETERMINATE。
3. 例外：事前排除須在結果可知前登記，時戳到時分，附reason與批准人；事後排除只許反利益方向（自剔）或證據遺失責任已查明者。evidence-lost須附丟失原因與責任歸屬，執行者過失不得以剔除免判。
4. 預設登記、判資格後入窗：登記是記賬，入窗是佔分母。資格層先於質量層；無資格EXCLUDED，有資格缺證據INDETERMINATE附補證期限，有資格有證據才PASS/FAIL。
5. source由證據類型決定，不由提交者自填：附執行者控制域之外的原始出處（用戶原話、下游事實、第三方原文）才可標external/objective/downstream，其餘一律self。交付ID由登記冊遞增、枚舉方發放，不由提交者自claim；ID制度未落地前，新樣本須附可復算交付物hash或commit指針。
6. 利益衝突迴避：自剔即時生效，自留須外簽。剔除自己利益可即時裁決；保留自己PASS入窗必須外部簽或客觀事實證據。無人可簽時掛PENDING-SIGNATURE，窗口不動、交付不停，不默認PASS或FAIL。獨立審查者的Claude只作logic_reviewed邏輯審，不簽PASS；欄位reviewed=reviewer逐步改名logic_reviewed=。
7. 不對稱原則：「等9」只約束放寬與優化，永不約束收緊、拒收與補洞。資格檢查是gate，不是新機制優化。
8. 分母是三源並集（git區間、對話記錄、外部回執），登記冊只是聲稱；三源並集＝已登記＋事前排除＋孤兒，孤兒必須0。對話源永遠claimed，須明示邊界。

P0資格層修訂（2026-12-28 專案維護者批准，獨立審查者挑戰）：scope改白名單只許delivery，改名繞不到；evidence須驗證，commit:<40hex>須存在於本repo、sha256:<64hex>@<relpath>須覆算相符，否則PENDING-SIGNATURE；用戶原話座標本地不可驗者同掛PENDING待接收方核。
P0五洞修訂（2026-12-28 專案維護者批准合併共識，兩位外部審閱者分源）：祖父只認sample2/sample3顯式ID，其餘PASS/FAIL須時分時戳且不未來、scope在policy/scope-allowlist單一來源白名單、PASS簽字者只專案維護者/downstream/objective、external/objective/downstream evidence須驗證；無日期fail-closed掛PENDING。PENDING期限7日，逾期轉INDETERMINATE。分母公式：三源並集＝登記（含入窗＋PENDING）＋事前排除＋孤兒。indeterminate_all掃全log，window取最近9，時間域明示不同。delivery-registry新建，ID枚舉方遞增，歷史claimed導入，sample1標orphan-audit。sample5剔除撤銷，責任未查前回INDETERMINATE佔分母。補料包fixture未標、judge.log改行未附diff之輸出作廢，補fixture原文與git log -p judge.log重驗。
H1-H5修訂（2026-12-28 專案維護者批准合併共識）：judge.log是人工裁決記錄兼judge輸入，不是程序輸出；窗口措辭為記錄經judge計算顯示。分母公式未落地，明說不冒充；登記分母與judge窗口是兩個量，sample5進登記分母與indeterminate_all，不進窗口。source白名單self/external/objective/downstream；重複鍵ambiguous掛PENDING；ID去重；evidence一證一樣本且須綁定delivery-registry該行commit、ID須已登記；無時戳直接INDETERMINATE。baseline=1配sample5責任期限2027-01-04，sample1未結同期限。負測入run-regression。commit trailer須含Anchor-Root-Sha256行。
合併全修（2026-12-28 專案維護者批准，兩位外部審閱者分源）：未知verdict掛PENDING不靜默丟棄；FAIL缺scope掛PENDING不自動EXCLUDED，EXCLUDED只認顯式非交付scope加事前記錄；sha256證據綁delivery-registry該行evidence指紋，與commit同規；evidence路徑is_relative_to堵獨立審查者目錄；future-timestamp PENDING期限按登記時刻；多時戳ambiguous；祖父行輸出GRANDFATHERED，彙總window帶grandfathered數，窗口兩行未驗明示；回歸加evidence-reused/not-bound/正路徑等守衛，負測逐條stdout分流隨包；trailer鍵名2026-12-28前Acceptance-by hash=、之後Anchor-Root-Sha256:，回溯兼容兩鍵，錨鏈登記commit列四代對照；ANCHORS補本代，seal後先寫ANCHORS再commit；registry unknown commit標commit-unavailable-permanent；reviewed改logic_reviewed；hash-verify-required自2026-12-28 12:57建檔即optional非本輪降級，本輪試切required實測回歸11例變紅（validator合成例無hash-file、W_HASH_NONE_VERIFIED），呼叫方未普遍傳hash-file前切required令validator不可用，故維持optional並登記前提：呼叫方普遍傳hash-file後再切。真樣本通過路徑仍未驗證，窗口claimed。
M1-M5修訂（2026-12-28 專案維護者批准共識，兩位外部審閱者分源）：非白名單scope一律PENDING，EXCLUDED只由事前記錄驅動；judge對賬registry verdict/scope/status，EXCLUDED/INDETERMINATE行佔ID防復活，scope-mismatch掛PENDING；未登記future直轉INDETERMINATE；只有入窗行消耗ID，更正行可入；seen_ev證據合格即登記；INDETERMINATE期限落代碼DEADLINE-OVERDUE掃描；hash-verify前提掛waiting-board期限2027-01-04；baseline內容1非bytes2，駁回誤讀。judge只信事前記錄不信行內自述。
ATK修訂（2026-12-28 專案維護者批准共識）：EXCLUDED/INDETERMINATE行須registry/exclusions事前記錄否則PENDING不佔ID；verdict與registry交叉校驗verdict-conflict；judge.log時戳單調out-of-order；seen_ev入窗才登記堵投毒；逾期DEADLINE-FAIL exit1；arrive子命令git交付commit減registry孤兒exit1；實質交付須帶預登記ID無ID拒收計次；真PASS下個真任務預登記凍結標準專案維護者簽不排期；sample1/5清單期限2027-01-04。
改名收窄（2026-12-28 專案維護者批准）：三假綠改名grandfather-path/unregistered-evidence-poison/grandfather-fail-enters-window；arrive只算交付路徑記錄排除；denominator cutoff 2026-12-28T23:59+08:00接收方枚舉C段；regression輸出96行與expected-ids登記數兩量明示。
C段入檔（2026-12-28 專案維護者批准）：enumerator=yuanbao邊界本次對話cutoff今晚，交付事件0；verdict測試evidence改綁401ea0只測一變量；arrive五commit subject列包判工具誤報。
A-F修訂（2026-12-28 專案維護者批准）：arrive exit4對齊契約、路徑純交付物排除工具記錄denominator；sample6 evidence改commit；fails2/2上限明示下一FAIL破窗；修完停分析等真交付。
特例上限警告（2026-12-28 專案維護者批准獨立共識）：grandfather上限2寫死超限FATAL；seal強制外錨與語義警告輸出；其餘等真樣本不加機制。
四項明示（2026-12-28 專案維護者批准）：1 orphans1=7392192b機制commit改交付md非真漏登記；2 grandfather上限2是特例數非fails上限，第3FAIL接受破窗不拒收；3 ATK-C經unregistered-id非reused分支，reused零覆蓋；4 觸發靠人拒收是設計選擇，機器只驗資格，業務缺陷靠人審。
四補丁（2026-12-28 專案維護者批准）：兩上限分開（特例2/fails熔斷2，judge未落碼門禁）；機制commit禁碰交付文件違者拆分登記；頂部定位；seal P0警告。
熔斷更正（2026-12-28）：MAX_FAIL=2已落碼fails>2 exit1，我方未落碼說法錯誤；reused已PENDING加WARN。
明示：MAX_FAIL含祖父現滿載；exit1 judge層QUALITY/DEADLINE與契約1=NEW衝突待對齊；P0文案已給；負測judge-quality-fail。
fixture雙計數exit6（2026-12-28 專案維護者批准）：active_fails不含祖父，QUALITY exit6，fixture pass/reused真覆蓋。
恢復清單成功標準（2026-12-28 專案維護者批准）：成功=orphans0+active_fails<2+denominator齊+真PASS入窗；exit表1NEW2環境3未定4orphan5完整6QUALITY7WINDOW-FULL預留；未解恢復pre-commit/orphans-ledger/sample節點/denom/owner/寫入權/簽字防偽/凍結線，暫緩不消失。
條文（2026-12-28）：成功=orphans0 active_fails<2 denominator齊 真PASS入窗；exit1NEW2環境3未定4orphan5完整6QUALITY7WINDOW-FULL；P0-WARNING sample1/sample5 deadline2027-01-04；10項review-by 2027-01-31到期做或廢棄寫理由。
拆層（2026-12-28）：SEAL=orphans0 active_fails<=2 denominator齊 exit表無未定；JUDGE-USABLE=真PASS入窗不block seal；exit3=ESCAPED；P0動態orphans/active/denom/deadline；分批2027-01-31三項其餘2027-03-31。
填空版（2026-12-28）：STATUS seal=NOT-PASSED blocked=S1orphans1,S5sample deadline passed=S2,S3,S4；BLOCK orphans/sample NON-BLOCK真PASS/觸發；exit1-7全表；分批01-31三項03-31七項。
S1S5（2026-12-28）：7392192b機制commit加排除；S5 watch不block seal；S2 active_fails=0；denom git/registry auto conv/ext claimed。
三行證據（2026-12-28）：arrive orphans仍1排除未落碼；denom git156 registry6 conv claimed ext claimed；HEAD只機制。
WITHHELD（2026-12-28 專案維護者批准）：seal=WITHHELD reason=zero-real-pass maintenance只修bug；啟封真PASS+S1歸零+denom口徑。
全面檢查方案批准（2026-12-28）：事前凍結準則、FMEA、premortem/redteam、acceptance、證據復算、denom枚舉；下個真任務試跑。
答題診斷提案（2026-12-28 專案維護者批准，獨立審查者提案未經reviewer批）：答題只診斷不入窗；window只收真交付，WITHHELD不填格；判準簡化原文齊先判、外部簽PASS、fails>2停檢討不加機制。
簡單版（2026-12-28 專案維護者批准，reviewer原話：所以可以改系統。樣本係佢做齊佢應該做。你做齊你角色）：樣本=做齊應做；各做齊角色。
共識提案（2026-12-28 專案維護者批准）：主規則記得跟系統走；保留原文門/外部簽/拒收、window只收真交付、事前定錨、fails>2停檢討；刪重覆狀態標籤、清單式自檢、雙口徑並列、共識記錄步驟、答題封存計數；舊window保留歷史廢填格。
修正版（2026-12-28 專案維護者批准）：五保留不變；刪安慰標籤/清單儀式/三數並列報告/共識記錄/答題封存計數；保留判責標籤/分母/歷史欄。
口徑改（2026-12-28 專案維護者批准，取代需7PASS/需7樣本/成功=入窗/target9加樣本）：等真交付；成功=真交付被用且外部簽。
修法（2026-12-28 專案維護者批准第3赦免）：舊行標廢不刪見口徑改行；sample7 source以registry self為準judge external誤記；sample10/11答題FAIL歷史例外赦免不計新fails；sample2/3共用evidence歷史例外封死；regression4fail逐項修failed=0才算修好，補記標日期。
全檔衝突修（2026-12-28）：sample10/11赦免標記、舊行標廢、exit以106 QUALITY6為準、清單stale待重生、入口過時。
全修批准（2026-12-28 專案維護者）：數據赦免、清單、exit、入口、regression、標廢逐項落地。
四段閉環（2026-12-28 專案維護者批准落檔）：交齊原文/bytes/hash/seal/證據→reviewer獨立捉→認改→四段齊真交付；8/9 VOID-NOT-ADMITTED；seal=WITHHELD reason=no-delivery-completed-four-stage-loop；STOP-UNFILLEDx4。
機制一三（2026-12-28 專案維護者批准）：verdict PASS門禁四引用缺一降級VOID報錯不拒運行；denom派生不手寫。待真交付驗。
STOP-UNFILLED二四五未落碼,解除=真落碼驗
對話判準批准:交齊pass漏fail
STOP可見性靠人讀文件不靠機器
二五值枚舉STOP
四STOP一等STOP
五round-outcomeSTOP
入窗方案批准
sample13簽收2026-12-29T01:36 專案維護者原話「按新簽收原則可簽」scope=conformance-not-authenticity coords=example-delivery.pptx,6679032bytes,sha256:<sha256>,18頁 logic_reviewed=reviewer@2026-12-29T01:31抽查2/5/18未逐頁全核 seal=WITHHELD
第二條（2026-12-29 專案維護者定，獨立審查者共識）：用戶話中有「共識」必定跟第一條做，先入7.9跑系統，未共識不先答不先做。
合理要求（2026-12-29 專案維護者批准甲，獨立審查者共識）：合理是系統要求不是靠記住；交付內容/安排/數字口徑/對象須合理，盲檢判不合理拒收重做；驗法是不合理實例真被拒，無實例不算已驗。
覆盤修正（2026-12-29 專案維護者批准四動作，獨立審查者共識）：sample13降PENDING-SIGNATURE（status含preregistered/scope分裂/未全核缺認改）；8/9 VOID-NOT-ADMITTED落registry；S1刪orphans0行保留orphans仍1證據行；二四五刪批准行只留未落碼；preregistered不得直接轉PASS，須走完四段否則PENDING-SIGNATURE。真交付仍零。
三檔verdict（2026-12-29 專案維護者批准，獨立審查者共識）：CONFORMANCE=抽查只表示抽到部分無問題不表示全核；DELIVERY=全核+認改四段齊；REJECTED=捉到缺陷。PASS降權不再作總稱。sample13分類錯位非冒充。
原則優先（2026-12-29 專案維護者批准，獨立審查者共識）：原則一跑7.9優先於原則二共識執行，方法不改目標只改路徑；共識最低形態=複述一遍且無具體反對，沉默不算共識，文件不冒充共識，謹慎不冒充負責；四段閉環是手段，與跑7.9衝突改手段。
changelog（2026-12-29 專案維護者批准）：7.9=7.8+唯一操作入口/未登記不算運行/後繼繼承不重置/合理入系統盲檢拒收/三檔verdict/原則一優先共識複述。指令定義：專案維護者要求我做事、改事、查事、回覆外部的每一條訊息算一條指令，普通對話同步不登記但實質交付登記；判定有疑先登記。缺陷落碼：registry-check.py查preregistered+PASS/DELIVERY拒絕並派生denom=DELIVERY行數，不再候選。
逐項落（2026-12-29 專案維護者批准，獨立審查者共識）：拒收路徑=reviewer Muse直達專案維護者 Muse不經專案維護者過濾，推翻須理由留檔效力靠自覺；機制一已落registry-check preregistered拒絕、未落judge讀registry；機制三已落denom派生、未落judge消費；STOP准入=連續兩輪無進展或專案維護者明令，出口共識；registry權威兩欄verdict判定/status生命週期，DECISIONS只引用；CONFORMANCE全核下=全核一輪改一輪帶已知缺陷入賬，DELIVERY=全核無缺陷或認改後複核通過；第一次真交只核一輪改一輪進簽收。
補賬（2026-12-29 專案維護者批准，獨立審查者共識）：CONFORMANCE入賬雙hash V0配缺陷清單/V1標未核；每條拒收理由記處理結果采納/駁回+理由/未處理，Muse不采納算推翻須理由；閉環次數另計CONFORMANCE+DELIVERY與denom分開報；第一次真交記定義未覆蓋情況及臨場處理；registry-check三fixture已跑preregistered+PASS exit1、DELIVERY+CONFORMANCE denom1；後繼繼承=新版本繼承registry/judge窗口/錨鏈不重置。
系統改（2026-12-29 專案維護者批准，獨立審查者全查共識）：閉環計數落碼與denom同源派生closed_loop=CONFORMANCE+DELIVERY；勘誤append-only corrects=<id>不改原行讀取以後者為準registry-check排除被勘誤行；STOP共識超時升級pending-reviewer-review不默認同意事後可追，停須共識（刪停不需批准口徑）；雙hash綁定寫死V0-hash綁缺陷清單V1-hash綁未核不得反綁。
五缺口改（2026-12-29 專案維護者批准系統問題就改，獨立審查者全查共識）：corrects目標不存在懸空報錯exit1，鏈解析到末端（被勘誤全排除）；pending-reviewer-review=STOPPED子狀態停住未復核非繼續走；CONFORMANCE行須v0_hash+v1_hash缺一報錯；denom/closed_loop消費者=進展報告必讀registry-check輸出；停措辭衝突以停須共識為準，停不需批准作廢。
五項改（2026-12-29 專案維護者批准，獨立審查者共識）：corrects行必須帶verdict末端計一次純勘誤無效，多層鏈末端為準；消費者硬判定closed_loop=0禁宣布版本升級；壞行跳過+清單exit非0續算不整批掛；停是合法退路不需批准標廢；pending-reviewer-review入口=提議停且reviewer離線超時，出口=reviewer復核後共識決定啟停不自動解除。
五項改2（2026-12-29 專案維護者批准，獨立審查者共識）：corrects只降不升升級報錯，筆誤corrects判定變化supersedes保留歷史；degraded=true硬消費者不採信報警；DELIVERY須v0/v1/reviewer/sign四段追溯否則untraced報錯；pending reviewer復核結論直接生效；停是合法退路不需批准 DEPRECATED 替代=停須共識。
寫入閘（2026-12-29 專案維護者批准，獨立審查者共識）：registry-append.py寫入時拒升級/懸空/不齊DELIVERY，讀取端只報警degraded續算；四段空轉=reviewer=none-needed記錄算走過；supersedes先corrects筆誤後判定兩步；reviewer復核生效=記錄生效啟停仍共識；狀態枚舉待落碼不新增值。

拒收出口:局部化帶處方3輪預算超時降級5次0砍
缺格分能力遺漏產物必給意圖藏events先試跑2格只回可解析率
manifest雙簽範圍確認預算共同賬出口自動標記
三姿態靜默指涉單側率陽性對照
平級雙賬本輸入契約簽收引對方hash suspended ABC順序0-6
三件最少改記憶拆分pass對齊fails落點
防演陽性對照複核標缺格分類賬本指涉率記憶未刪隔離未機械

勘誤2026-12-29：registry-check/append已刪，已落碼表述作廢，closed_loop硬判定懸空作廢。sample13以registry PENDING為準。pack77224 bb5c0379。

現行索引見DECISIONS尾，歷史archive/

8.0（2026-12-29 專案維護者批准，獨立審查者共識）：刪減前7.9，刪減後8.0，版本號非分數，後繼繼承registry/window/anchors不重置。修法：judge registry verdict白名單（VOID/未知不入窗）+pending阻斷成功；治理核心15檔入ALL-FILES錨鏈，git錨豁免廢；judge.log更正行sample8/9/13/7；舊權威a-one/a-v78/d-trial/auto-sample標superseded-by-8.0；evidence baseline配額廢改具名sample5期限2027-01-04；三欠賬入ERRATA。
