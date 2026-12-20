# 生物資訊期末報告：資料預測與最佳模型

用一份資料，**比較多種預測模型、找出最準的一個，並預測後續數據**，最後把結果做成網站。

- 🌐 網站：`https://luyicheng526.github.io/bioinfo-final/`（啟用 GitHub Pages 後才會出現，步驟見下方）
- 📊 目前用的是**示範資料**（PubMed 每年「大腸鏡」論文數）。老師公布正式資料後，照下面「換資料」三步驟即可。

## 資料夾結構

```
bioinfo-final/
├── config.py               ← ★ 換資料只要改這個檔案
├── data/                   ← 放 CSV 資料
│   └── demo_colonoscopy_pubmed.csv
├── analysis/
│   └── run_analysis.py     ← 分析程式（一般不用改）
├── docs/                   ← 網站（GitHub Pages 從這裡發布）
│   ├── index.html
│   └── results/            ← 程式自動產生的圖表與結果
├── requirements.txt        ← 需要安裝的 Python 套件
└── LICENSE
```

## 第一次使用：安裝

需要 Python 3.10 以上。在專案資料夾打開終端機（Windows 可用 PowerShell）：

```bash
pip install -r requirements.txt
python analysis/run_analysis.py
```

跑完後，雙擊打開 `docs/index.html` 就能在本機看到網站。

## 換成老師的資料（三步驟）

1. 把老師的 CSV 檔放進 `data/` 資料夾。
2. 打開 `config.py`，修改：
   - `DATA_FILE`：改成你的檔名，例如 `"data/teacher_data.csv"`
   - `TARGET_COLUMN`：要預測的欄位名稱
   - `TIME_COLUMN`：
     - 資料有時間（年、月、日期）→ 填該欄位名稱，程式會「用過去預測未來」
     - 資料沒有時間（例如用年齡、BMI 預測某數值）→ 填 `None`
   - `DATASET_TITLE`、`DATASET_DESCRIPTION`：網站上顯示的中文說明
3. 重新執行 `python analysis/run_analysis.py`，再把改動上傳到 GitHub，網站幾分鐘後就會更新。

如果欄位名稱打錯，程式會告訴你 CSV 裡實際有哪些欄位。

> 如果資料是 Excel（.xlsx），先在 Excel 用「另存新檔 → CSV UTF-8」轉成 CSV。

## 程式做了什麼

| 步驟 | 時間序列模式（有時間欄位） | 一般回歸模式（沒有時間欄位） |
|---|---|---|
| 切分資料 | 最後 20% 當測試，前面當訓練 | 隨機抽 20% 當測試；訓練集另做 5 折交叉驗證 |
| 比較模型 | Naive、線性趨勢、二次趨勢、Holt 指數平滑、ARIMA(1,1,1)、隨機森林（前 3 期） | 線性回歸、Ridge、隨機森林、梯度提升 |
| 評估指標 | MAE、RMSE、MAPE、R² | 同左，另加 CV_RMSE |
| 選最佳 | `config.py` 的 `SELECT_BY`（預設 RMSE，越小越好） | 同左 |
| 輸出 | 模型比較圖、未來預測圖、誤差長條圖、`forecast.csv` | 預測 vs 實際圖、特徵重要性圖、誤差長條圖 |

## 示範結果（PubMed 大腸鏡論文數，1975–2025）

最佳模型為 **ARIMA(1,1,1)**（測試 RMSE ≈ 127 篇，MAPE ≈ 5.1%），預測 2030 年約 3,200 篇。詳見網站。

## 授權

程式碼採 [MIT License](LICENSE)。示範資料說明見 [data/README.md](data/README.md)。
