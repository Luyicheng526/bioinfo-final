"""
通用預測分析範本
================
讀 CSV → 切訓練/測試 → 比較多種模型 → 用指標挑最佳 → 出圖 → 輸出網站用的結果。

執行方式（在專案最上層資料夾）：
    python analysis/run_analysis.py

所有要改的設定都在 config.py，一般情況不需要改這個檔案。
"""

import json
import os
import sys
import warnings
from datetime import datetime

import matplotlib

matplotlib.use("Agg")  # 不開視窗，直接存圖
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

warnings.filterwarnings("ignore")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import config  # noqa: E402

OUT_DIR = os.path.join(ROOT, "docs", "results")
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False})
COLORS = ["#2a6f97", "#e07a5f", "#3d9970", "#8e6bbf", "#d4a017", "#5c677d"]


# ---------------------------------------------------------------------
# 評估指標
# ---------------------------------------------------------------------
def metrics(y_true, y_pred):
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    err = y_true - y_pred
    nonzero = y_true != 0
    mape = float(np.mean(np.abs(err[nonzero] / y_true[nonzero])) * 100) if nonzero.any() else float("nan")
    ss_res, ss_tot = np.sum(err**2), np.sum((y_true - y_true.mean()) ** 2)
    return {
        "MAE": float(np.mean(np.abs(err))),
        "RMSE": float(np.sqrt(np.mean(err**2))),
        "MAPE": mape,
        "R2": float(1 - ss_res / ss_tot) if ss_tot > 0 else float("nan"),
    }


# ---------------------------------------------------------------------
# 時間序列模式：用過去預測未來
# ---------------------------------------------------------------------
def ts_models(seed):
    """每個模型都是一個函式：fit_predict(y_train, steps) -> 未來 steps 期的預測值"""
    from statsmodels.tsa.arima.model import ARIMA
    from statsmodels.tsa.holtwinters import ExponentialSmoothing

    def naive(y, steps):
        return np.repeat(y[-1], steps)

    def trend(degree):
        def f(y, steps):
            t = np.arange(len(y)).reshape(-1, 1)
            m = make_pipeline(PolynomialFeatures(degree), LinearRegression()).fit(t, y)
            return m.predict(np.arange(len(y), len(y) + steps).reshape(-1, 1))
        return f

    def holt(y, steps):
        m = ExponentialSmoothing(y, trend="add", damped_trend=False).fit()
        return m.forecast(steps)

    def arima(y, steps):
        m = ARIMA(y, order=(1, 1, 1), trend="t").fit()
        return m.forecast(steps)

    def rf_lags(y, steps, n_lags=3):
        # 用「前 n_lags 期的值」預測下一期，逐步往後推
        X = np.array([y[i - n_lags:i] for i in range(n_lags, len(y))])
        target = y[n_lags:]
        m = RandomForestRegressor(n_estimators=300, random_state=seed).fit(X, target)
        hist, out = list(y), []
        for _ in range(steps):
            nxt = m.predict(np.array(hist[-n_lags:]).reshape(1, -1))[0]
            out.append(nxt)
            hist.append(nxt)
        return np.array(out)

    return {
        "Naive（沿用最後一期）": naive,
        "線性趨勢 Linear trend": trend(1),
        "二次趨勢 Quadratic trend": trend(2),
        "Holt 指數平滑": holt,
        "ARIMA(1,1,1)": arima,
        "隨機森林（前 3 期）": rf_lags,
    }


def future_time_values(t, steps):
    """依照資料原本的時間間隔，產生未來的時間點"""
    if pd.api.types.is_datetime64_any_dtype(t):
        freq = pd.infer_freq(pd.DatetimeIndex(t)) or (t.iloc[-1] - t.iloc[-2])
        return pd.date_range(t.iloc[-1], periods=steps + 1, freq=freq)[1:]
    step = np.median(np.diff(t.values))
    return t.iloc[-1] + step * np.arange(1, steps + 1)


def run_timeseries(df):
    tcol, ycol = config.TIME_COLUMN, config.TARGET_COLUMN
    if not pd.api.types.is_numeric_dtype(df[tcol]):
        df[tcol] = pd.to_datetime(df[tcol])
    df = df[[tcol, ycol]].dropna().sort_values(tcol).reset_index(drop=True)
    t, y = df[tcol], df[ycol].to_numpy(float)

    n_test = max(1, int(round(len(y) * config.TEST_SIZE)))
    y_train, y_test = y[:-n_test], y[-n_test:]
    models = ts_models(config.RANDOM_SEED)

    results, test_preds = [], {}
    for name, fn in models.items():
        try:
            pred = fn(y_train, n_test)
            test_preds[name] = pred
            results.append({"model": name, **metrics(y_test, pred)})
        except Exception as e:  # 某個模型失敗不影響其他模型
            print(f"  ! {name} 失敗：{e}")
    res = pd.DataFrame(results).sort_values(config.SELECT_BY).reset_index(drop=True)
    best = res.loc[0, "model"]

    # 用「全部資料」重新訓練最佳模型，往後預測
    future_t = future_time_values(t, config.FORECAST_HORIZON)
    future_y = models[best](y, config.FORECAST_HORIZON)

    # 圖 1：各模型在測試期的預測 vs 真實
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(t, y, color="#222", lw=2, label="Actual")
    ax.axvline(t.iloc[-n_test - 1], color="#999", ls="--", lw=1)
    ax.text(t.iloc[-n_test - 1], ax.get_ylim()[1] * 0.97, " test →", color="#666", va="top")
    for i, (name, pred) in enumerate(test_preds.items()):
        ax.plot(t.iloc[-n_test:], pred, color=COLORS[i % len(COLORS)], lw=2 if name == best else 1.2,
                alpha=1 if name == best else 0.7, label=english(name) + (" ★best" if name == best else ""))
    ax.set_title("Model comparison on held-out test period")
    ax.set_xlabel(tcol); ax.set_ylabel(ycol); ax.legend(fontsize=8, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "fig_model_comparison.png")); plt.close(fig)

    # 圖 2：最佳模型的未來預測
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(t, y, color="#222", lw=2, label="Actual")
    ax.plot([t.iloc[-1], *future_t], [y[-1], *future_y], color=COLORS[1], lw=2, ls="--", marker="o",
            label=f"Forecast ({english(best)})")
    ax.set_title(f"Forecast for next {config.FORECAST_HORIZON} periods")
    ax.set_xlabel(tcol); ax.set_ylabel(ycol); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "fig_forecast.png")); plt.close(fig)

    plot_metric_bar(res)
    forecast_rows = [{"time": fmt_time(a), "prediction": round(float(b), 2)} for a, b in zip(future_t, future_y)]
    pd.DataFrame(forecast_rows).to_csv(os.path.join(OUT_DIR, "forecast.csv"), index=False)
    return res, best, {
        "mode": "timeseries",
        "n_rows": len(y), "n_train": len(y_train), "n_test": n_test,
        "time_range": [fmt_time(t.iloc[0]), fmt_time(t.iloc[-1])],
        "forecast": forecast_rows,
        "figures": ["fig_model_comparison.png", "fig_forecast.png", "fig_metric_bar.png"],
    }


# ---------------------------------------------------------------------
# 一般回歸模式：用其他欄位預測目標欄位
# ---------------------------------------------------------------------
def run_tabular(df):
    ycol, seed = config.TARGET_COLUMN, config.RANDOM_SEED
    feats = config.FEATURE_COLUMNS or [c for c in df.select_dtypes("number").columns if c != ycol]
    df = df[feats + [ycol]].dropna()
    X, y = df[feats].to_numpy(float), df[ycol].to_numpy(float)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=config.TEST_SIZE, random_state=seed)

    models = {
        "線性回歸 Linear regression": make_pipeline(StandardScaler(), LinearRegression()),
        "Ridge 回歸": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "隨機森林 Random forest": RandomForestRegressor(n_estimators=300, random_state=seed),
        "梯度提升 Gradient boosting": GradientBoostingRegressor(random_state=seed),
    }
    cv = KFold(5, shuffle=True, random_state=seed)
    results, preds, fitted = [], {}, {}
    for name, m in models.items():
        cv_rmse = -cross_val_score(m, X_tr, y_tr, cv=cv, scoring="neg_root_mean_squared_error").mean()
        m.fit(X_tr, y_tr)
        p = m.predict(X_te)
        preds[name], fitted[name] = p, m
        results.append({"model": name, **metrics(y_te, p), "CV_RMSE": float(cv_rmse)})
    res = pd.DataFrame(results).sort_values(config.SELECT_BY).reset_index(drop=True)
    best = res.loc[0, "model"]

    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.scatter(y_te, preds[best], color=COLORS[0], alpha=0.75)
    lo, hi = min(y_te.min(), preds[best].min()), max(y_te.max(), preds[best].max())
    ax.plot([lo, hi], [lo, hi], color="#999", ls="--")
    ax.set_xlabel("Actual"); ax.set_ylabel("Predicted"); ax.set_title(f"{english(best)}: predicted vs actual")
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "fig_model_comparison.png")); plt.close(fig)

    from sklearn.inspection import permutation_importance
    imp = permutation_importance(fitted[best], X_te, y_te, n_repeats=10, random_state=seed).importances_mean
    order = np.argsort(imp)
    fig, ax = plt.subplots(figsize=(7, max(3, 0.35 * len(feats))))
    ax.barh(np.array(feats)[order], imp[order], color=COLORS[0])
    ax.set_title("Feature importance (permutation)"); ax.set_xlabel("Drop in score when shuffled")
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "fig_forecast.png")); plt.close(fig)

    plot_metric_bar(res)
    return res, best, {
        "mode": "tabular", "n_rows": len(y), "n_train": len(y_tr), "n_test": len(y_te),
        "features": feats, "forecast": [],
        "figures": ["fig_model_comparison.png", "fig_forecast.png", "fig_metric_bar.png"],
    }


# ---------------------------------------------------------------------
# 小工具
# ---------------------------------------------------------------------
EN = {"Naive（沿用最後一期）": "Naive", "線性趨勢 Linear trend": "Linear trend",
      "二次趨勢 Quadratic trend": "Quadratic trend", "Holt 指數平滑": "Holt smoothing",
      "ARIMA(1,1,1)": "ARIMA(1,1,1)", "隨機森林（前 3 期）": "Random forest (3 lags)",
      "線性回歸 Linear regression": "Linear regression", "Ridge 回歸": "Ridge",
      "隨機森林 Random forest": "Random forest", "梯度提升 Gradient boosting": "Gradient boosting"}


def english(name):  # 圖上用英文，避免電腦沒有中文字型時出現方框
    return EN.get(name, name)


def fmt_time(v):
    if isinstance(v, (pd.Timestamp, np.datetime64)):
        return str(pd.Timestamp(v).date())
    v = float(v)
    return str(int(v)) if v.is_integer() else f"{v:g}"


def plot_metric_bar(res):
    col = config.SELECT_BY
    fig, ax = plt.subplots(figsize=(8, 0.5 * len(res) + 1.5))
    names = [english(n) for n in res["model"]][::-1]
    vals = res[col].to_numpy()[::-1]
    bars = ax.barh(names, vals, color=["#bbb"] * (len(res) - 1) + [COLORS[0]])
    ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
    ax.set_title(f"{col} on test set (lower is better)"); ax.set_xlabel(col)
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "fig_metric_bar.png")); plt.close(fig)


def main():
    path = os.path.join(ROOT, config.DATA_FILE)
    df = pd.read_csv(path)
    print(f"讀取資料：{config.DATA_FILE}（{len(df)} 列，欄位：{list(df.columns)}）")
    for col in [config.TARGET_COLUMN] + ([config.TIME_COLUMN] if config.TIME_COLUMN else []):
        if col not in df.columns:
            sys.exit(f"找不到欄位「{col}」。CSV 的欄位有：{list(df.columns)}，請到 config.py 修改。")

    res, best, extra = run_timeseries(df) if config.TIME_COLUMN else run_tabular(df)

    res.round(3).to_csv(os.path.join(OUT_DIR, "model_comparison.csv"), index=False)
    summary = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "dataset": {"title": config.DATASET_TITLE, "description": config.DATASET_DESCRIPTION,
                    "source_url": config.DATASET_SOURCE_URL, "file": config.DATA_FILE,
                    "target": config.TARGET_COLUMN, "time": config.TIME_COLUMN},
        "select_by": config.SELECT_BY, "test_size": config.TEST_SIZE,
        "forecast_horizon": config.FORECAST_HORIZON,
        "best_model": best,
        "results": json.loads(res.round(3).to_json(orient="records", force_ascii=False)),
        "preview": json.loads(df.head(8).to_json(orient="records", force_ascii=False)),
        **extra,
    }
    # results.js 讓網站（docs/index.html）直接讀，連本機雙擊打開都看得到
    with open(os.path.join(OUT_DIR, "results.js"), "w", encoding="utf-8") as f:
        f.write("window.RESULTS = " + json.dumps(summary, ensure_ascii=False, indent=2) + ";\n")

    print("\n模型比較（依", config.SELECT_BY, "由好到差）：")
    print(res.round(2).to_string(index=False))
    print(f"\n★ 最佳模型：{best}")
    if extra.get("forecast"):
        print("未來預測：", ", ".join(f"{r['time']}: {r['prediction']}" for r in extra["forecast"]))
    print(f"結果已輸出到 docs/results/，打開 docs/index.html 即可查看。")


if __name__ == "__main__":
    main()
