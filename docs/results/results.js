window.RESULTS = {
  "generated_at": "2026-12-20 13:38",
  "dataset": {
    "title": "PubMed 每年「大腸鏡（colonoscopy）」相關論文數",
    "description": "以 NCBI PubMed E-utilities 查詢 colonoscopy[Title/Abstract] 在 1975–2025 年每年發表的論文篇數（2026-12-20 擷取）。這是示範資料，老師公布正式資料後替換即可。",
    "source_url": "https://pubmed.ncbi.nlm.nih.gov/?term=colonoscopy%5BTitle%2FAbstract%5D",
    "file": "data/demo_colonoscopy_pubmed.csv",
    "target": "publications",
    "time": "year"
  },
  "select_by": "RMSE",
  "test_size": 0.2,
  "forecast_horizon": 5,
  "best_model": "ARIMA(1,1,1)",
  "results": [
    {
      "model": "ARIMA(1,1,1)",
      "MAE": 114.063,
      "RMSE": 127.327,
      "MAPE": 5.1,
      "R2": 0.808
    },
    {
      "model": "Holt 指數平滑",
      "MAE": 121.409,
      "RMSE": 147.485,
      "MAPE": 5.565,
      "R2": 0.742
    },
    {
      "model": "二次趨勢 Quadratic trend",
      "MAE": 182.635,
      "RMSE": 240.592,
      "MAPE": 7.997,
      "R2": 0.314
    },
    {
      "model": "Naive（沿用最後一期）",
      "MAE": 453.7,
      "RMSE": 538.765,
      "MAPE": 18.899,
      "R2": -2.438
    },
    {
      "model": "隨機森林（前 3 期）",
      "MAE": 497.74,
      "RMSE": 576.341,
      "MAPE": 20.903,
      "R2": -2.935
    },
    {
      "model": "線性趨勢 Linear trend",
      "MAE": 746.123,
      "RMSE": 771.439,
      "MAPE": 32.819,
      "R2": -6.049
    }
  ],
  "preview": [
    {
      "year": 1975,
      "publications": 62
    },
    {
      "year": 1976,
      "publications": 72
    },
    {
      "year": 1977,
      "publications": 64
    },
    {
      "year": 1978,
      "publications": 57
    },
    {
      "year": 1979,
      "publications": 79
    },
    {
      "year": 1980,
      "publications": 77
    },
    {
      "year": 1981,
      "publications": 71
    },
    {
      "year": 1982,
      "publications": 88
    }
  ],
  "mode": "timeseries",
  "n_rows": 51,
  "n_train": 41,
  "n_test": 10,
  "time_range": [
    "1975",
    "2025"
  ],
  "forecast": [
    {
      "time": "2026",
      "prediction": 2950.52
    },
    {
      "time": "2027",
      "prediction": 3050.93
    },
    {
      "time": "2028",
      "prediction": 3117.88
    },
    {
      "time": "2029",
      "prediction": 3177.32
    },
    {
      "time": "2030",
      "prediction": 3235.08
    }
  ],
  "figures": [
    "fig_model_comparison.png",
    "fig_forecast.png",
    "fig_metric_bar.png"
  ]
};
