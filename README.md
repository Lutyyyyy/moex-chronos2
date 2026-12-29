# Chronos-2 on the Moscow Exchange

How useful is a large pretrained forecasting model in finance? This project tests [Chronos-2](https://arxiv.org/abs/2510.15821) on Moscow Exchange stocks in three studies: price direction, stock selection and risk. It includes the data pipeline, fine-tuning, and a comparison with the standard tools for each job.

**Main finding:** Chronos-2 is most useful for risk. Mixed with a classical model, it matches the best classical models for value at risk and hedging, confirmed in a single final test on 2025–26 data.

## How it was tested

The risk study, the largest of the three:

![Prices go to Chronos-2 and to classical models; 265 variants are compared on 2021–24; the final models, tests and margins are fixed; then one final test on 2025–26 data](docs/pipeline.svg)

- **The rules came first.** In every study the criteria for success were fixed before the test data was used.
- **Every attempt is counted.** 238 trials in the stock selection study and 265 in the risk study are logged, and the tests are corrected for multiple comparisons.
- **The final test ran once.** The code refuses to open the 2025–26 data a second time.

## Results

| Study | Question | What came out |
|---|---|---|
| [1. Direction](forecasting/directional_experiment/README.md) | Will the price go up or down? | At chance level: right 46–51 % of the time on average per run, across price intervals, history lengths and groups of stocks |
| [2. Stock selection](forecasting/alpha_experiment/README.md) | Can its forecasts rank stocks, and does that pay? | It ranks stocks (rank correlation with later returns 0.07–0.09), mostly through known effects such as momentum and low volatility; what it adds beyond them does not cover trading costs |
| [3. Risk](forecasting/risk_experiment/README.md) | Does it help with risk forecasts, portfolios and hedges? | Level with the best classical model for value at risk and hedging; for minimum-variance portfolios the simple EWMA model had the lowest risk |

As a volatility model, Chronos-2 had a lower forecast error than EWMA, GARCH and HAR on 2021–24 (0.50 against 0.65–0.85, QLIKE); a pooled log-HAR model did about as well (0.46).

The final test of the risk study:

![Loss of Chronos relative to each classical model for value at risk, minimum-variance portfolios and hedging, with 95 % intervals](docs/figures/holdout_overview.png)

Each dot compares Chronos, mixed with a classical model, with one classical model alone; bars are 95 % intervals. An interval that includes zero means no clear difference. The two that do not, both against GARCH models, did not pass the stricter rules fixed in advance.

The final test also showed which development results hold up: the gain from fine-tuning, seen in 21 of 22 variants, did not carry over to 2025–26. Details: [Findings](FINDINGS.md).

## Limits

- One market and one period: Moscow stocks, 2020–2026, chosen by current liquidity, so companies that disappeared are missing.
- The final test is short. A small advantage could have been missed.
- Part of the 2025–26 period had been used once before, to check the direction forecasts of study 1. No risk model was chosen on it.
- It is not known whether Chronos-2 saw Moscow prices in its training.

## Read more

- [Summary](docs/summary.md), two pages, and [report](docs/report/report.pdf), eight pages
- [Findings](FINDINGS.md): all three studies in detail, and [the mistakes the checks caught](FINDINGS.md#what-the-safeguards-caught)

## Use

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt     # Python 3.12
.venv/bin/python -m pytest data_pipeline forecasting/alpha_experiment/tests forecasting/risk_experiment/tests
```

The tests run without market data. Repeating the studies needs a key for MOEX AlgoPack, whose data may not be redistributed; result tables are in each study's `results/`.

| Folder | What is in it |
|---|---|
| `data_pipeline/` | Download and cleaning of the prices ([how to run](data_pipeline/docs/usage.md)) |
| `forecasting/directional_experiment/` | Study 1: open `run.ipynb` and set `CONFIG_PATH` to a file in `configs/` |
| `forecasting/alpha_experiment/` | Study 2: `run_all.sh` |
| `forecasting/risk_experiment/` | Study 3: `risk_run.py <stage>`, stages at the end of the file; fine-tuning runs in Colab from `colab/make_bundle.py`; figures: `make_figures.py holdout` |
| `docs/` | Summary, report and figures |
