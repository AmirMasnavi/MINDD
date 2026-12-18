# Work plan

Project 2 asks (statement `TP2-MINDD2026_27-Task1+2+3+4+5.pdf`, Section 2):

> To what extent can historical charging activity, temporal patterns, and other relevant information be used to
> accurately forecast hourly electric-vehicle charging demand over the next 24 hours, at both network and district
> levels?

Owners and reviewers are still unassigned, so replace `TBD` when the team allocates work.

## Task 1 deliverables

| Deliverable | Content | Owner / reviewer | Status |
| --- | --- | --- | --- |
| `Task1.ipynb` | Checked read, test drop, audit, four hourly series, exploration, formulation, protocol, baseline scores, synthesis | TBD / TBD | Complete on 2026-11-18; runs in under ten seconds, two runs give identical files |
| `prepared/task1_*` | Protocol, series, calendar, audit, predictor catalogue, folds, baseline scores (also by period), results, run information, decision log, ledger, 10 figures | TBD / TBD | Generated on 2026-11-18 |
| `docs/report/main.tex` and `docs/TASK1_REPORT.pdf` | Task 1 chapters and one closing Synthesis chapter | TBD / TBD | Complete on 2026-11-18 (18 pages, main text 12); teammate review pending |

## Decisions fixed before the data work

These come from the Task 1 specification (2026-11-18) and are written into the notebook's decision log when it runs.

- Forecasts are issued once a day at 00:00, with data up to the hour starting at 23:00 of the previous day, for the
  24 hours of the issuance day. Horizon h is clock hour h-1.
- The 24 values come from a direct strategy with one shared model: one row per target hour, inputs known at 00:00
  only, hour of day as an input.
- Evaluation reuses the four Project 1 folds: training from 2020-04-01, validation quarters 2020-Q4, 2021-Q1,
  2021-Q2 and 2021-Q3, test from 2021-10-01, no purge gap.
- The primary score is MASE averaged over the 24 horizons, then over the 4 levels with equal weight, then over the 4
  folds. MAE and RMSE per level are secondary scores.

## Task 2 deliverables

| Deliverable | Content | Owner / reviewer | Status |
| --- | --- | --- | --- |
| `Task2.ipynb` | Task 1 inputs and scoring check, daily weather, shared modelling choices, structure selection on fold 1, fits and forecasts in four folds, residual diagnostics, comparison with the baselines, stability, weather effect and cost, synthesis | TBD / TBD | Complete on 2026-11-20; runs in about 25 minutes on 16 workers, two runs give identical files |
| `prepared/task2_*` | Structures, fits, scores (also by period), comparison, diagnostics, daily weather, results, run information, decision log (D15 to D25), ledger, Task 1 checksums, figures; `task2_forecasts.csv.gz` is regenerated and not committed | TBD / TBD | Generated on 2026-11-20 |
| Task 2 chapter in `docs/report/main.tex` and `docs/TASK2_REPORT.pdf` | Task 2 chapter before a rewritten Synthesis | TBD / TBD | Complete on 2026-11-20; teammate review pending |

## Decisions fixed before the Task 2 modelling

These come from the Task 2 specification and its clarifications (2026-11-19). The notebook writes them into
`prepared/task2_decision_log.csv` when it runs.

- The Task 1 protocol is reused unchanged: series, folds, test period, metrics, primary score and baselines.
  Project 1's preparation does not apply, and revising the folds after the baseline scores are known would mean
  choosing the evaluation after seeing results.
- Five variants of four families: Holt-Winters ETS (season 24), SARIMA (season 24), SARIMAX with calendar inputs and
  the same with day-D temperature, and MSTL (periods 24 and 168) with an ARIMA on the remainder.
- Each structure is chosen once per level on fold 1's training window by AIC over a short listed grid. Only the
  coefficients are re-estimated in each fold.
- Every model works on log(1 + count). Forecasts come back as max(exp(x) - 1, 0), and the clipped cases are counted.
- Statistical models forecast the 24 hours from their state at 00:00, using data up to the hour starting at 23:00 of
  the previous day (filter with fixed coefficients, then a dynamic prediction). D10 stays for feature-based models.
- Notebook and report use impersonal voice (constitution 2.0.2).

## Task 3 deliverables

| Deliverable | Content | Owner / reviewer | Status |
| --- | --- | --- | --- |
| `Task3.ipynb` | Task 1 and Task 2 inputs and scoring check, feature space and leakage checks, models and preparation, inner split on fold 1, feature-group ablation, settings, training and forecasting in four folds, comparison with Task 2 and the baselines, stability and input ranking, cost and suitability, synthesis | TBD / TBD | Complete on 2026-11-27; runs in about one minute, two runs give identical files |
| `prepared/task3_*` | Feature catalogue, grid, ablation, importance, scores (also by period), comparison, results, run information, decision log (D26 to D39), ledger, input checksums, figures; `task3_forecasts.csv.gz` is regenerated and not committed | TBD / TBD | Generated on 2026-11-27 |
| Task 3 chapter in `docs/report/main.tex` and `docs/TASK3_REPORT.pdf` | Task 3 chapter before a rewritten Synthesis | TBD / TBD | Complete on 2026-11-27 (33 pages); teammate review pending |

## Decisions fixed before the Task 3 modelling

These come from the Task 3 specification and its clarifications (2026-11-26 and 2026-11-27). The notebook writes
them into `prepared/task3_decision_log.csv` when it runs.

- The Task 1 protocol and the Task 2 scores are reused unchanged. Weather stays out of the inputs (D23).
- Five models: Ridge, k-NN and a decision tree from the course, and a random forest and gradient boosting, which are
  not covered in class and were found through research.
- Every model uses the D10 direct layout: one row per (issuance, level, horizon), one shared model, inputs known at
  00:00.
- Eight feature groups: the four D11 groups plus the layout pair (hour of day, level), recent activity before 00:00,
  deviation from the usual level, same-hour exponentially weighted means and calendar extensions.
- Run order: gradient boosting is tuned on the full set, a group ablation on the four folds fixes the final set, then
  all five models are tuned on the final set and trained once per fold.
- Keep rule: a group stays if removing it raises the primary MASE and the fold MASE in at least 3 of the 4 folds.
  Hour of day and level always stay (D10).
- Settings come from a short listed grid scored on an inner split of fold 1's training window: inner training
  2020-04-01 to 2020-08-05, inner validation 2020-08-06 to 2020-09-30.
- The machine learning model with the lowest primary MASE is carried forward. It replaces sarimax_cal as the best
  model so far only if its primary MASE is lower than 0.7536 and it wins at least 9 of the 16 (level, fold) cells.
- Notebook and report use impersonal voice (constitution 2.1.0).

## Task 4 deliverables

| Deliverable | Content | Owner / reviewer | Status |
| --- | --- | --- | --- |
| `Task4.ipynb` | Inputs and scoring check, samples and inputs, network design, settings on fold 1's inner split, training in four folds, LSTM against GRU, sequence-only variant, comparison of 15 methods, consistency, complexity and cost, recommendation and freeze record, test evaluation, saved files, synthesis | TBD / TBD | Complete on 2026-12-03; runs in 25 to 27 minutes on 16 workers; two runs give identical files apart from the run-time records; teammate review pending |
| `prepared/task4_*` | Input catalogue, grid, training runs, loss curves, scores (per seed, by period), comparison, variant, consistency, profiles, freeze record, test series and scores, results, run information, decision log (D40 to D53), ledger, input checksums, figures; the two forecast files are regenerated and not committed | TBD / TBD | Complete on 2026-12-03; teammate review pending |
| Task 4 chapter in `docs/report/main.tex` and `docs/TASK4_REPORT.pdf` | Task 4 chapter before the final Synthesis | TBD / TBD | Complete on 2026-12-03 (43 pages); teammate review pending |

## Decisions fixed before the Task 4 modelling

These come from the Task 4 specification and its clarifications (2026-12-03). The notebook writes them into
`prepared/task4_decision_log.csv` when it runs.

- The Task 1 protocol and the Task 2 and Task 3 results are reused unchanged. Weather stays out of the inputs (D23).
- LSTM and GRU networks read a sequence of past hours and output the 24 hours of day D at once. One network per
  architecture serves the four levels, with the level as an input.
- Four input blocks: the hourly sequence with its calendar, the issuance-anchored Task 3 summaries as static inputs,
  the calendar of day D and the level. The output can be a correction to the same-hour EWM (7-day half-life).
- Settings come from an 8-point grid (base, lookback 168 or 336 hours, 16 or 32 units) on fold 1's inner split, with
  three seeds per point and early stopping on 2020-06-11 to 2020-08-05.
- Each fold trains five seeds. Early stopping uses the last 56 days of the training window, then the network is
  retrained on the whole window. The score is the mean of the per-seed scores.
- GRU is the RNN candidate unless LSTM has a lower primary MASE and wins at least 9 of the 16 (level, fold) cells.
- The recommendation walks mean_4w, ridge, sarimax_cal and the RNN candidate in that order, and steps up only on a
  lower primary MASE and at least 9 of 16 cells.
- A freeze record is saved before the test quarter is read. The six methods (three baselines, sarimax_cal, ridge and
  the RNN candidate) are retrained on 2020-04-01 to 2021-09-30 and scored once on 2021-10-01 to 2021-12-31.
- PyTorch 2.15.0 (CPU build) is added to `requirements.txt` (D40).
- Notebook and report use impersonal voice.

## Task 5 deliverables

| Deliverable | Content | Owner / reviewer | Status |
| --- | --- | --- | --- |
| `Task5.ipynb` | Inputs and scoring check, rules fixed before any score, search spaces, nested inner search in five windows, refits in the four folds, tuned against initial, selection, freeze record, test evaluation (second look), stability and demand regimes, computation and operational impact, error diagnostics, network and district consistency, saved files, synthesis | TBD / TBD | In progress |
| `prepared/task5_*` | Search, choices, tuning, scores (also per seed and by period), selection, profiles, freeze record, test scores (also by period), bias, worst days, consistency, results, run information, decision log (D54 to D72), ledger, input checksums, figures; the two forecast files are regenerated and not committed | TBD / TBD | In progress |
| Task 5 chapter in `docs/report/main.tex` and `docs/TASK5_REPORT.pdf` | Task 5 chapter, the final Synthesis and the declaration on the use of AI tools | TBD / TBD | In progress |

## Decisions fixed before the Task 5 modelling

These come from the Task 5 specification and its clarifications (2026-12-14). The notebook writes them into
`prepared/task5_decision_log.csv` when it runs.

- The Task 1 protocol and the Task 2 to 4 results are reused unchanged. Weather stays out of the inputs (D23).
- Three models are tuned, one per paradigm: ridge, sarimax_cal and gru.
- Grid search, nested in five windows (the four fold training windows and the development period), with the last 56
  days of each window as inner validation and the inner MASE as criterion.
- Search spaces: ridge alpha from 0.1 to 10,000 (11 points); sarimax_cal (p, q) in (2,1), (3,1), (2,2), (3,2) per
  level; gru lookback 336 or 504 hours, 8 or 16 units, dropout 0.2 or 0.4, with three seeds per point.
- Gain rule: a tuned model replaces its initial setting only with a lower primary MASE, at least 9 of 16 cells and at
  least 3 of 4 folds.
- Selection walk on the kept versions: mean_4w, ridge, sarimax_cal, gru, stepping up only on a lower primary MASE and
  at least 9 of 16 cells.
- Demand regimes from the development profile (peak 11:00 to 16:59, night 01:00 to 06:59) and a failure-mode rule
  (10% relative bias, 60% of errors with the same sign, same sign in validation), both fixed before any score.
- A Task 5 freeze record is written before the test quarter is read. The test quarter was scored once in Task 4, so the
  Task 5 scoring is a disclosed second look under constitution 2.2.0; the Task 4 test files are not opened before the
  freeze.
- No new package. Notebook and report use impersonal voice.

## Source fingerprints (SHA-256)

| File | Rows | SHA-256 | Status |
| --- | --- | --- | --- |
| `Charging_Data.csv` | 441,077 | `6f3643db401327ec4f4a074109987706e421896869acac26a8ee1a5c6e3b45ee` | Complete copy downloaded again from Moodle on 2026-11-18 (85.6 MB, GBK text, CRLF line ends, 24 columns, three districts, last line complete). The earlier truncated copy must not be used |
