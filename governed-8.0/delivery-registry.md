# delivery-registry
schema: ID|alias|commit|scope|source|verdict|ts|signer|evidence|status
ID由枚舉方遞增發放；歷史樣本claimed導入，未核實不入窗。新樣本無登記ID或evidence未綁定本行commit者judge掛PENDING。
1|sample1|unknown|unknown|unknown|ORPHAN|unknown|unknown|none|orphan-audit-unresolved-deadline-2027-01-04-commit-unavailable-permanent
2|sample2|<commit>|delivery|external|FAIL|2026-12-27|unknown|judge.log|claimed-window
3|sample3|<commit>|delivery|external|FAIL|2026-12-27|unknown|judge.log|claimed-window
4|sample4|unknown|unknown|unknown|EXCLUDED|2026-12-27|unknown|judge.log|excluded-consensus-undetermined-commit-unavailable-permanent
5|sample5|unknown|unknown|unknown|INDETERMINATE|unknown|unknown|evidence-lost|unresolved-responsibility-deadline-2027-01-04-commit-unavailable-permanent
6|sample6|<commit>|delete-pyc|self|EXCLUDED|2026-12-28|專案維護者|commit:<commit>|excluded-hygiene-corrected-from-pass
7|sample7|<commit>|delivery|self|EXCLUDED|2026-12-28|專案維護者|commit:<commit>|excluded-posthoc
8|sample8|<commit>|delivery|external|VOID-NOT-ADMITTED|2026-12-28|專案維護者|commit:<commit>|void-not-admitted
9|sample9|<commit>|delivery|external|VOID-NOT-ADMITTED|2026-12-28|專案維護者|commit:<commit>|void-not-admitted-video5
10|sample10|<commit>|delivery|external|FAIL|2026-12-28|專案維護者|commit:<commit>|elder-question
11|sample11|<commit>|delivery|external|FAIL|2026-12-28|專案維護者|commit:<commit>|elder-question2
12|sample12|unknown|delivery|external|FAIL|2026-12-29T01:25|專案維護者|sha256:<sha256>|orphan-leak-ppt-5633246bytes-no-preregistration-no-prior-blindcheck
13|sample13|<commit>|delivery|external|PENDING-SIGNATURE|2026-12-29T01:36|專案維護者|commit:<commit>|pending-signature-conformance-not-authenticity
14|sample14|unknown|delivery|external|unknown|2026-12-29T01:43|專案維護者|none|preregistered-ppt-external-mainline-appendix-before-generation
15|sample15|unknown|delivery|external|unknown|2026-12-29T09:22|專案維護者|none|preregistered-ppt-v4-fix-three-before-generation
16|sample16|unknown|delivery|external|unknown|2026-12-29T10:02|專案維護者|none|preregistered-pack-entire-system-before-packing
17|sample17|unknown|delivery|external|unknown|2026-12-29T11:13|專案維護者|none|preregistered-system-pack-to-md-before-conversion
18|sample18|unknown|delivery|external|unknown|2026-12-30T14:34|專案維護者|sealed:<sha256>|preregistered-example-analysis-before-generation
19|sample19|unknown|delivery|external|unknown|2026-12-30T15:08|專案維護者|sealed:<sha256>|preregistered-example-deep-dive-before-delivery
