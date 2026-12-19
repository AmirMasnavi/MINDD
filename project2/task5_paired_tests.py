"""Paired comparisons and approximate prediction margins from the saved score files.

Reads only files in prepared/ (no raw data, no model fit) and writes
prepared/task5_paired_tests.csv and prepared/task5_margins.csv.
"""
from pathlib import Path

import pandas as pd
from scipy.stats import binomtest, wilcoxon

P = Path("prepared")
KEY = ["level", "fold", "horizon"]


def load(name):
    d = pd.read_csv(P / f"{name}.csv")
    d["level"] = d["level"].str.lower()
    return d


val = pd.concat([load(f) for f in
                 ["task1_baseline_scores", "task2_scores", "task3_scores", "task4_scores"]])
test = load("task5_test_scores")
test = test[(test["method"] != "gru") | (test["version"] == "tuned")]


def paired(df, a, b, keys, split):
    x = df[df.method == a].set_index(keys)["mase"]
    y = df[df.method == b].set_index(keys)["mase"]
    d = (x - y.reindex(x.index)).dropna()
    wins = int((d < 0).sum())
    return dict(split=split, model_a=a, model_b=b, cells=len(d),
                mean_mase_diff=round(d.mean(), 4), a_lower_in=wins,
                sign_test_p=round(binomtest(wins, len(d)).pvalue, 4),
                wilcoxon_p=round(wilcoxon(d).pvalue, 4))


pairs = [("sarimax_cal", "sarima"), ("sarimax_cal", "ridge"), ("sarimax_cal", "gru"),
         ("lstm", "gru"), ("ridge", "mean_4w"), ("sarimax_cal", "mean_4w"),
         ("gru", "mean_4w")]
rows = [paired(val, a, b, KEY, "validation") for a, b in pairs]
rows += [paired(test, a, b, ["level", "horizon"], "test")
         for a, b in [("sarimax_cal", "ridge"), ("sarimax_cal", "gru"),
                      ("sarimax_cal", "mean_4w")]]
out = pd.DataFrame(rows)
out.to_csv(P / "task5_paired_tests.csv", index=False)
print(out.to_string(index=False))

# Approximate 80% margin: 1.28 x test RMSE per horizon block, final solution, normal errors assumed.
t = test[test.method == "sarimax_cal"].copy()
t["block"] = pd.cut(t.horizon, [0, 6, 12, 18, 24], labels=["1-6", "7-12", "13-18", "19-24"])
m = t.groupby(["level", "block"], observed=True)["rmse"].mean().mul(1.2816).round(2)
m = m.unstack("block")
m.to_csv(P / "task5_margins.csv")
print(m.to_string())
