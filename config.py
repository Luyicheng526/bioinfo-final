# =====================================================================
#  設定檔：換資料時「只需要改這個檔案」
# =====================================================================
#  改完後，在終端機執行：  python analysis/run_analysis.py
#  結果會自動更新到 docs/results/，網站也就跟著更新。
# =====================================================================

# 1) 資料檔位置（放在 data/ 資料夾裡的 CSV 檔）
DATA_FILE = "data/demo_colonoscopy_pubmed.csv"

# 2) 要預測的欄位名稱（CSV 第一列的欄位名，大小寫要一模一樣）
TARGET_COLUMN = "publications"

# 3) 時間欄位名稱
#    - 如果資料是「隨時間變化」的（年、月、日期），填時間欄位名稱，例如 "year" 或 "date"
#      → 程式會用「時間序列模式」：用過去預測未來。
#    - 如果資料不是時間序列（例如用病人特徵預測某數值），填 None
#      → 程式會用「一般回歸模式」：用其他欄位預測目標欄位。
TIME_COLUMN = "year"

# 4) 用哪些欄位當作預測依據（只在 TIME_COLUMN = None 時使用）
#    填 None = 除了目標欄位以外的所有「數字」欄位都用
#    也可以指定，例如 ["age", "bmi", "bp"]
FEATURE_COLUMNS = None

# 5) 測試集比例：保留最後多少比例的資料不給模型看，拿來考試、比較模型
#    時間序列模式會保留「最後面」的資料；一般模式會隨機抽。
TEST_SIZE = 0.2

# 6) 要往後預測幾期（只在時間序列模式使用），例如 5 = 往後預測 5 年
FORECAST_HORIZON = 5

# 7) 用哪個指標選「最佳模型」："RMSE"、"MAE" 或 "MAPE"（數字越小越好）
SELECT_BY = "RMSE"

# 8) 網站上顯示的資料說明（中文）
DATASET_TITLE = "PubMed 每年「大腸鏡（colonoscopy）」相關論文數"
DATASET_DESCRIPTION = (
    "以 NCBI PubMed E-utilities 查詢 colonoscopy[Title/Abstract] 在 1975–2025 年"
    "每年發表的論文篇數（2026-12-20 擷取）。這是示範資料，老師公布正式資料後替換即可。"
)
DATASET_SOURCE_URL = "https://pubmed.ncbi.nlm.nih.gov/?term=colonoscopy%5BTitle%2FAbstract%5D"

# 9) 固定亂數種子，讓每次結果都一樣（可重現）
RANDOM_SEED = 42
