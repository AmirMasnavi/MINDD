"""Hourly test forecasts of the final solution, plotted against the observed demand.

Refits the final solution of Task 5, SARIMAX (2,0,1)(0,1,1)24 with calendar inputs, with the setup of Task5.ipynb on
the hourly series saved in prepared/ (the raw file is not needed). The errors must match the saved test scores before
anything is written: prepared/task5_final_test_forecasts.csv and docs/report/figures/t5_10_2_forecast_observed.png.
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from statsmodels.tsa.statespace.sarimax import SARIMAX

ROOT = Path(__file__).resolve().parent
P = ROOT / "prepared"
FIGURE = ROOT / "docs" / "report" / "figures" / "t5_10_2_forecast_observed.png"
LEVELS = ["network", "Tongxiang", "Xiuzhou", "Nanhu"]
TRAIN_FROM, TEST_FROM = pd.Timestamp("2020-04-01"), pd.Timestamp("2021-10-01")
MAXITER = 500


def load_series():
    parts = [pd.read_csv(P / f"{name}.csv", parse_dates=["hour"]).set_index("hour")
             for name in ("task1_hourly_series", "task4_test_hourly_series")]
    return pd.concat(parts)[LEVELS].loc[TRAIN_FROM:].asfreq("h")


def calendar_exog(index):
    cal = pd.read_csv(P / "task1_calendar.csv", parse_dates=["date"]).set_index("date").reindex(index.normalize())
    X = pd.DataFrame({f"dow_{k}": (cal["day_of_week"].to_numpy() == k).astype(float) for k in range(1, 7)}, index=index)
    X["is_holiday"] = cal["is_holiday"].to_numpy().astype(float)
    X["is_adjusted_workday"] = cal["is_adjusted_workday"].to_numpy().astype(float)
    return X


def forecast_level(level):
    """Fit on the development hours, then forecast 24 hours from each midnight with fixed coefficients."""
    y = np.log1p(load_series()[level].astype(float))
    X = calendar_exog(y.index)
    n = int(y.index.searchsorted(TEST_FROM))
    model = {"order": (2, 0, 1), "seasonal_order": (0, 1, 1, 24)}
    params = SARIMAX(y.iloc[:n], exog=X.iloc[:n], **model).fit(disp=False, maxiter=MAXITER).params
    filtered = SARIMAX(y, exog=X, **model).filter(params)
    days = [filtered.get_prediction(start=e, end=e + 23, dynamic=True).predicted_mean for e in range(n, len(y), 24)]
    return np.maximum(np.expm1(pd.concat(days)), 0.0).rename(level)


def check(forecast, observed):
    """MAE per level against the saved test scores of the same model."""
    saved = pd.read_csv(P / "task5_test_scores.csv").query("method == 'sarimax_cal'").groupby("level")["mae"].mean()
    mae = (forecast - observed).abs().mean()
    table = pd.DataFrame({"mae": mae, "saved": saved}).loc[LEVELS]
    print(table.round(4))
    assert (table["mae"] - table["saved"]).abs().max() < 0.01, "the refit does not reproduce the saved test scores"
    return mae


def typical_week(forecast, observed):
    """The Monday-to-Sunday week with the median network MAE."""
    err = (forecast["network"] - observed["network"]).abs()
    weekly = err.groupby(err.index.normalize() - pd.to_timedelta(err.index.dayofweek, unit="D")).agg(["mean", "size"])
    weekly = weekly[weekly["size"] == 168]["mean"].sort_values()
    print(weekly.round(2).to_string())
    return weekly.index[(len(weekly) - 1) // 2]


def plot(forecast, observed):
    sns.set_theme(style="whitegrid", context="notebook")
    start = typical_week(forecast, observed)
    weeks = [("National Day week", TEST_FROM), ("Typical week", start)]
    fig, axes = plt.subplots(4, 2, figsize=(13, 11), sharey="row")
    for j, (name, first) in enumerate(weeks):
        hours = pd.date_range(first, periods=168, freq="h")
        for i, level in enumerate(LEVELS):
            ax = axes[i, j]
            o, f = observed.loc[hours, level], forecast.loc[hours, level]
            ax.plot(hours, o, color="0.35", lw=1.3, label="observed")
            ax.plot(hours, f, color="#d95f02", lw=1.8, label="forecast")
            ax.set_xlim(hours[0], hours[-1])
            ax.set_ylim(bottom=0)
            ax.text(0.99, 0.95, f"MAE {(f - o).abs().mean():.2f}", transform=ax.transAxes, ha="right", va="top",
                    fontsize=11, bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 2})
            ax.xaxis.set_major_locator(mdates.DayLocator())
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%a %d %b" if i == 3 else ""))
            ax.tick_params(axis="x", labelsize=10)
            if i == 0:
                ax.set_title(f"{name}, {first:%d %b} to {hours[-1]:%d %b %Y}")
            if j == 0:
                ax.set_ylabel(f"{level.capitalize()}\nsessions per hour")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(FIGURE, dpi=150)


if __name__ == "__main__":
    out = P / "task5_final_test_forecasts.csv"
    observed = load_series().loc[TEST_FROM:]
    if out.exists():
        forecast = pd.read_csv(out, parse_dates=["hour"]).set_index("hour")
    else:
        with ProcessPoolExecutor(4) as pool:
            forecast = pd.concat(pool.map(forecast_level, LEVELS), axis=1)
    check(forecast, observed)
    forecast.round(4).rename_axis("hour").to_csv(out)
    plot(forecast, observed)
