# Project 2 — Day-Ahead Forecasting of EV Charging Demand

Forecast the number of charging sessions starting in each of the next 24 hours, for the whole network and for each
of the three districts. The latest statement is [TP2-MINDD2026_27-Task1+2+3.pdf](TP2-MINDD2026_27-Task1+2+3.pdf), and
the latest version of the statement is the source of requirements.

## Layout

| Path | Purpose |
| --- | --- |
| `Task1.ipynb` | Task 1: checked read, test drop, audit, hourly series, exploration, forecasting formulation, evaluation protocol and baseline scores |
| `Task2.ipynb` | Task 2: statistical models (ETS, SARIMA, SARIMAX with calendar inputs and with temperature, MSTL + ARIMA) scored under the Task 1 protocol |
| `Task3.ipynb` | Task 3: machine learning models (Ridge, k-NN, decision tree, random forest, gradient boosting) on features known at midnight, compared with Task 2 and the baselines |
| `prepared/` | Small files the notebooks save for one another. Never edited by hand |
| `docs/` | Plan, memory, the LaTeX report (`docs/report/`) and the built reports `docs/TASK1_REPORT.pdf`, `docs/TASK2_REPORT.pdf` and `docs/TASK3_REPORT.pdf` |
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
```

Run the notebooks in task order: later tasks read the files Task 1 saves. Task 1 needs less than ten seconds of
computation; Task 2 needs about 25 minutes with 16 parallel workers, almost all of it in the 80 model fits of Section 6;
Task 3 needs about one minute and reads the committed Task 2 score files, not its forecasts. Two runs give
byte-identical files, except `task1_run_info.json`, `task2_run_info.json` and `task3_run_info.json`.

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

`Task3.ipynb` has 13 sections: setup; inputs from Tasks 1 and 2 and the scoring check; feature space (eight groups,
catalogue, leakage checks); models and input preparation; inner split on fold 1 and gradient boosting settings;
feature-group ablation and the final set; settings of the five models on the final set; training and forecasting in
the four folds; comparison with the statistical models and the baselines; stability and input ranking; cost and
operational suitability; saved files and integrity checks; synthesis and decision log. It reads the Task 1 and Task 2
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
| `task3_run_info.json` | Run date, section times, fit and forecast times, core count and package versions |
| `task3_forecasts.csv.gz` | Every validation forecast; rebuilt by the run and not committed |
| `figures_task3/` | Notebook figures, partly copied into `docs/report/figures/` |

## Dataset

`Charging_Data.csv` is the original transaction file, without the precomputed history features of Project 1
(24 columns, one row per charging transaction, GBK text). The notebook checks its SHA-256 against the value in the
root README and in `docs/PLAN.md` and stops if the file is incomplete. An earlier browser download had stopped halfway
(254,171 rows, no Xiuzhou); if the check fails, download the file again from Moodle and wait until the download has
finished.
