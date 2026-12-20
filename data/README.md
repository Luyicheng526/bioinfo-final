# 資料夾說明

把老師給的 CSV 檔放在這個資料夾，再到上一層的 `config.py` 改檔名與欄位名即可。

## 示範資料：demo_colonoscopy_pubmed.csv

- 內容：PubMed 中標題或摘要含 `colonoscopy` 的論文，1975–2025 每年篇數。
- 取得方式：NCBI E-utilities `esearch`，查詢式 `colonoscopy[Title/Abstract] AND <年>[pdat]`，2026-12-20 擷取。
- 授權：只是每年的「篇數」統計，不含任何論文內容；NLM 的 PubMed 資料可依其使用政策自由引用（https://www.nlm.nih.gov/databases/download/terms_and_conditions.html）。
- 注意：較早年份的論文常沒有摘要，篇數可能偏低；PubMed 資料會持續更新，重新查詢數字可能略有不同。
