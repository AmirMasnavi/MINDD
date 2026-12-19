# Project 2 — Day-Ahead Forecasting of EV Charging Demand

Forecast the number of charging sessions starting in each of the next 24 hours, for the whole network and for each
of the three districts. The latest statement is [TP2-MINDD2026_27-Task1+2+3+4+5.pdf](TP2-MINDD2026_27-Task1+2+3+4+5.pdf), and
the latest version of the statement is the source of requirements.

## Layout

| Path | Purpose |
| --- | --- |
| `Task1.ipynb` | Task 1: checked read, test drop, audit, hourly series, exploration, forecasting formulation, evaluation protocol and baseline scores |
| `Task2.ipynb` | Task 2: statistical models (ETS, SARIMA, SARIMAX with calendar inputs and with temperature, MSTL + ARIMA) scored under the Task 1 protocol |
| `Task3.ipynb` | Task 3: machine learning models (Ridge, k-NN, decision tree, random forest, gradient boosting) on features known at midnight, compared with Task 2 and the baselines |
| `Task4.ipynb` | Task 4: LSTM and GRU networks, the comparison of all paradigms against the baselines, the recommendation and the single scoring of the test quarter |
| `Task5.ipynb` | Task 5: tuning of ridge, sarimax_cal and GRU, selection of the final solution, its freeze record and the test evaluation (a disclosed second look at the test quarter), with stability, regime, cost, bias and consistency analyses |
| `prepared/` | Small files the notebooks save for one another. Never edited by hand |
| `docs/` | Plan, memory, the LaTeX report (`docs/report/`) and the built reports `docs/TASK1_REPORT.pdf` to `docs/TASK4_REPORT.pdf`; `docs/TASK5_REPORT.pdf` is the final report |
| `requirements.txt` | Pinned dependencies for this project (Python 3.12) |
| `Charging_Data.csv` | Dataset from Moodle, placed here and never committed |

## Running

```sh
uv pip install --python .venv/bin/python -r project2/requirements.txt   # from the repository root
cd project2
../.venv/bin/jupyter nbconvert --to notebook --execute --inplace Task1.ipynb
../.venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3600 Task2.ipynb
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  ../.venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3600 Task3.ipynb
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  ../.venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=7200 Task4.ipynb
../.venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 Task5.ipynb
```

`requirements.txt` installs the CPU build of PyTorch 2.15.0 from the PyTorch package index, which it names with
`--extra-index-url`; no GPU is needed.

Run the notebooks in task order: later tasks read the files Task 1 saves. Task 1 needs less than ten seconds of
computation; Task 2 needs about 25 minutes with 16 parallel workers, almost all of it in the 80 model fits of Section 6;
Task 3 needs about one minute and reads the committed Task 2 score files, not its forecasts; Task 4 needs 25 to
27 minutes with 16 parallel workers, most of it in the network runs and the test retrains. Two runs give
byte-identical files, except the `run_info.json` file of each task and, for Task 4, the time columns of
`task4_profiles.csv` and the figure drawn from them (`figures_task4/11_1_accuracy_cost.png`). Task 5 needs about two
hours with 16 parallel workers, most of it in the nested inner search (about 87 minutes), then the fold refits (about
26 minutes) and the test retrain (about 9 minutes).

## Files saved by Task 1

| File | Purpose |
| --- | --- |
| `task1_protocol.json` | The frozen protocol: problem, data fingerprint, periods, folds, predictors and leakage rule, metrics, breakdowns, baselines. Later tasks read it unchanged |
| `task1_hourly_series.csv` | Sessions starting per hour for the network and the three districts, 2020-01-01 to 2021-09-30, with the gap flag |
| `task1_calendar.csv` | Public holidays and adjusted working days, 2020 and 2021 |
| `task1_audit.csv` | Data-quality checks and how each was handled |
| `task1_predictor_catalogue.csv` | Every candidate input with its kind, anchor, availability, smallest lag and decision |
| `task1_folds.csv` | The four folds with issuance and session counts |
| `task1_baseline_scores.csv` | MAE, RMSE and MASE of the three baselines by level, fold and horizon (1,152 rows) |
| `task1_baseline_scores_by_period.csv` | The same errors by month and by day type |
| `task1_learned_operations_ledger.csv` | The MASE scales, fitted on each fold's training hours |
| `task1_results.json` | The numbers quoted in the notebook and the report |
| `task1_decision_log.csv` | Decisions D01 to D14 with their evidence |
| `task1_run_info.json` | Run date, run times and package versions |
| `figures_task1/` | Notebook figures, copied into `docs/report/figures/` |

## Task 2 notebook and files

`Task2.ipynb` has 12 sections: setup; Task 1 inputs and the scoring check; daily weather as a day-D forecast;
modelling choices shared by all models; structure selection on fold 1; fitting and forecasting in the four folds;
residual diagnostics; comparison with the baselines; stability over folds, horizons, levels, months and day types;
weather effect and computational cost; saved files and integrity checks; synthesis and decision log. It reads the
Task 1 files unchanged and checks their SHA-256 at the start and the end of the run.

| File | Purpose |
| --- | --- |
| `task2_structures.csv` | Every candidate structure tried on fold 1, with its AIC and the chosen one |
| `task2_fits.csv` | Coefficients, convergence and run time of the 80 (model, level, fold) fits |
| `task2_scores.csv` | MAE, RMSE and MASE of the five models by level, fold and horizon, in the Task 1 layout |
| `task2_scores_by_period.csv` | The same errors by month and by day type |
| `task2_comparison.csv` | One row per model and baseline: primary MASE, per fold, per level, cells beating the reference |
| `task2_diagnostics.csv` | Ljung-Box tests, residual autocorrelation and mean residual by group |
| `task2_weather_daily.csv` | Daily temperature per district and network, used as the day-D forecast |
| `task2_results.json` | The numbers quoted in the notebook and the report |
| `task2_decision_log.csv` | Decisions D15 to D25 with their evidence |
| `task2_learned_operations_ledger.csv` | AIC selections, coefficient estimations and MSTL decompositions with their windows |
| `task2_task1_checksums.json` | SHA-256 of every Task 1 file at the start and the end of the run |
| `task2_run_info.json` | Run date, section times, core count and package versions |
| `task2_forecasts.csv.gz` | Every validation forecast; rebuilt by the run and not committed |
| `figures_task2/` | Notebook figures, partly copied into `docs/report/figures/` |

## Task 3 notebook and files

`Task3.ipynb` has 14 sections: setup; inputs from Tasks 1 and 2 and the scoring check; feature space (eight groups,
catalogue, leakage checks); models and input preparation; inner split on fold 1 and gradient boosting settings;
feature-group ablation and the final set; settings of the five models on the final set; training and forecasting in
the four folds; comparison with the statistical models and the baselines; stability and input ranking; cost and
operational suitability; saved files and integrity checks; synthesis and decision log; robustness checks. It reads the Task 1 and Task 2
files unchanged, checks their SHA-256 at the start and the end of the run, and does not read `Charging_Data.csv`.

| File | Purpose |
| --- | --- |
| `task3_feature_catalogue.csv` | The 23 candidate features with group, source, kind, anchor, hours read, latest input and whether the final set keeps them |
| `task3_grid.csv` | Every grid point scored on the inner split of fold 1, with the chosen one per model and feature set |
| `task3_ablation.csv` | Gradient boosting with each feature group removed: MASE per fold and overall, change, folds worse, kept |
| `task3_importance.csv` | Permutation importance of the best model's inputs per fold |
| `task3_scores.csv` | MAE, RMSE and MASE of the five models by level, fold and horizon, in the Task 1 layout |
| `task3_scores_by_period.csv` | The same errors by month and by day type |
| `task3_comparison.csv` | One row per Task 3 model, Task 2 model and baseline: primary MASE, per fold, per level, cells beating mean_4w and sarimax_cal |
| `task3_results.json` | The numbers quoted in the notebook and the report |
| `task3_decision_log.csv` | Decisions D26 to D39 with their evidence |
| `task3_learned_operations_ledger.csv` | Inner-split MASE scales, fitted scalers and encoders, model fits and grid choices with their windows |
| `task3_input_checksums.json` | SHA-256 of every Task 1 and Task 2 file read, at the start and the end of the run |
| `task3_bootstrap.csv` | Paired block bootstrap of the primary MASE differences (Section 14.1) |
| `task3_grid_extension.csv` | Every point of the extended grids on the inner split of fold 1 (Section 14.2) |
| `task3_weather_test.csv` | Ridge and gradient boosting with and without the temperature of the previous day (Section 14.3) |
| `task3_robustness.json` | Settings and results of the three checks, with the SHA-256 of their inputs |
| `task3_input_task2_forecasts.csv.gz` | ETS, SARIMA and SARIMAX validation forecasts read by Section 14.1; not committed, so it must be placed in `prepared/` before the notebook is run |
| `task3_run_info.json` | Run date, section times, fit and forecast times, core count and package versions |
| `task3_forecasts.csv.gz` | Every validation forecast; rebuilt by the run and not committed |
| `figures_task3/` | Notebook figures, partly copied into `docs/report/figures/` |

## Task 4 notebook and files

`Task4.ipynb` has 15 sections: setup; inputs from Tasks 1 to 3 and the scoring check; samples and inputs (with the
leakage checks); network design; settings on fold 1's inner split; training and forecasting in the four folds; LSTM
against GRU; the sequence-only variant; cross-paradigm comparison; consistency across periods and levels; complexity,
cost and interpretability; recommendation and freeze record; test evaluation; saved files and integrity checks;
synthesis and decision log. It reads the Task 1 to Task 3 files unchanged and checks their SHA-256 at the start and
the end of the run. `Charging_Data.csv` is read once, in Section 13, after the freeze record is written. The first
complete run, on 2026-12-03, is the test evaluation of record; later runs reproduce it.

| File | Purpose |
| --- | --- |
| `task4_input_catalogue.csv` | Every input block of the networks with the hours it reads and its latest input |
| `task4_grid.csv` | Every grid point on the inner split of fold 1, per seed and mean, with the chosen setting per architecture |
| `task4_training.csv` | Sample counts, stop epoch, losses and size of every network run |
| `task4_curves.csv` | Training and early-stopping loss per epoch of every fold run |
| `task4_scores.csv` | MAE, RMSE and MASE of GRU and LSTM (mean over seeds) by level, fold and horizon, in the Task 1 layout |
| `task4_scores_seed.csv` | The same errors for each of the five seeds |
| `task4_scores_by_period.csv` | The same errors by month and by day type |
| `task4_variant.csv` | The sequence-only GRU against the full GRU |
| `task4_comparison.csv` | One row per method of Tasks 1 to 4: paradigm, primary MASE, per fold, per level, cells beating mean_4w and sarimax_cal |
| `task4_consistency.csv` | Each candidate against mean_4w and the previous step, by fold, level, horizon, month and day type |
| `task4_profiles.csv` | Fitted parameters, inputs, training and forecast seconds and interpretability of every method |
| `task4_freeze.json` | Candidates, recommendation and test protocol with their SHA-256, written before the test is read |
| `task4_test_hourly_series.csv` | Sessions per hour for the four levels, 2021-10-01 to 2021-12-31 |
| `task4_test_scores.csv` | Test MAE, RMSE and MASE of the six retrained methods by level and horizon |
| `task4_test_scores_by_period.csv` | The same test errors by level, day type and the National Day week |
| `task4_results.json` | The numbers quoted in the notebook and the report |
| `task4_decision_log.csv` | Decisions D40 to D53 with their evidence |
| `task4_learned_operations_ledger.csv` | Scales, scalers, network fits and grid choices with their windows |
| `task4_input_checksums.json` | SHA-256 of every Task 1 to Task 3 file read, at the start and the end of the run |
| `task4_run_info.json` | Run date, section times, run times, core count and package versions |
| `task4_forecasts.csv.gz`, `task4_test_forecasts.csv.gz` | Every validation and test forecast; rebuilt by the run and not committed |
| `figures_task4/` | Notebook figures, partly copied into `docs/report/figures/` with a `t4_` prefix |

## Task 5 notebook and files

`Task5.ipynb` has 16 sections: setup; inputs from Tasks 1 to 4 and the scoring check; rules fixed before any score;
search spaces; inner search in five windows; refits in the four folds; tuned against initial; selection of the final
solution; freeze record; test evaluation; temporal stability and demand regimes; computation and operational impact;
diagnostic error analysis; network and district consistency; saved files and integrity checks; synthesis and decision
log. It reads the Task 1 to Task 4 files unchanged and checks their SHA-256 at the start and the end of the run. The
Task 4 test files and `Charging_Data.csv` are only hashed until the Task 5 freeze record is written; the test quarter
was scored once in Task 4, so the Task 5 scoring is a disclosed second look under rules written before any Task 5 score. The first
complete run, on 2026-12-14, is the Task 5 test evaluation of record; later runs reproduce it, and a rerun with other
choices stops before the test.

| File | Purpose |
| --- | --- |
| `task5_search.csv` | Every searched point in the five windows (ridge 55, sarimax_cal 80, GRU 120 rows), with inner MASE, the chosen point and edge flags |
| `task5_choices.csv` | The setting each window chose per model and level, beside the initial setting, with the unstable axes |
| `task5_tuning.csv` | Tuned against initial on the four folds: primary MASE, per fold, cells and folds won, gain verdict, kept version |
| `task5_scores.csv` | MAE, RMSE and MASE of the three tuned versions by level, fold and horizon (GRU as the seed mean) |
| `task5_scores_seed.csv` | The same errors of the tuned GRU for each of the five seeds |
| `task5_scores_by_period.csv` | Validation errors of the kept versions by month and by day type |
| `task5_selection.csv` | Steps of the selection walk and the stability profile of the selected solution |
| `task5_profiles.csv` | Fitted parameters, training and forecast seconds, refit plan, cost at 30 districts and interpretability |
| `task5_freeze.json` | Final solution, competitors, verdicts, selection steps, regimes and rules with their SHA-256, written before the test is read |
| `task5_test_scores.csv` | Test MAE, RMSE and MASE of the six retrained methods by level and horizon |
| `task5_test_scores_by_period.csv` | The same test errors by week, month, day type, National Day week and demand regime |
| `task5_bias.csv` | Signed errors of the final solution by group, on validation and test, with the failure-mode flags |
| `task5_worst_days.csv` | The ten test days with the largest network error |
| `task5_consistency.csv` | Network forecast against the sum of the district forecasts, by hour and daily total, and both scored |
| `task5_results.json` | The numbers quoted in the notebook and the report |
| `task5_decision_log.csv` | Decisions D54 to D72 with their evidence |
| `task5_learned_operations_ledger.csv` | Scales, scalers, fits, stop epochs and inner-split choices with their windows |
| `task5_input_checksums.json` | SHA-256 of every Task 1 to Task 4 file and of `Charging_Data.csv`, at the start and the end of the run |
| `task5_run_info.json` | Run date, section times, search, fold and test run times, core count and package versions |
| `task5_forecasts.csv.gz`, `task5_test_forecasts.csv.gz` | Every validation and test forecast; rebuilt by the run and not committed |
| `task5_paired_tests.csv`, `task5_margins.csv` | Paired sign and Wilcoxon tests on matched score cells, and approximate 80% margins; written by `task5_paired_tests.py` from the saved score files in seconds |
| `task5_final_test_forecasts.csv` | Hourly test forecasts of the final solution, written by `task5_forecast_plot.py`, which refits it on the saved hourly series (about 10 minutes), checks its errors against `task5_test_scores.csv` and draws the forecast-against-observed figure |
| `figures_task5/` | Notebook figures, copied into `docs/report/figures/` with a `t5_` prefix |

## Final submission

The five notebooks (`Task1.ipynb` to `Task5.ipynb`), the scripts `task5_paired_tests.py` and `task5_forecast_plot.py`, the final report `docs/TASK5_REPORT.pdf`, the `prepared/` folder
and `requirements.txt`. The dataset is not included.

## Dataset

`Charging_Data.csv` is the original transaction file, without the precomputed history features of Project 1
(24 columns, one row per charging transaction, GBK text). The notebook checks its SHA-256 against the value in the
root README and in `docs/PLAN.md` and stops if the file is incomplete. An earlier browser download had stopped halfway
(254,171 rows, no Xiuzhou); if the check fails, download the file again from Moodle and wait until the download has
finished.
