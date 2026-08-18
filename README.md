# Cross-Sectional Statistical Arbitrage in Cryptocurrencies

## Overview

This project investigates whether cross-sectional momentum and reversal effects can generate market-neutral returns in cryptocurrency markets.

Using 4-hour cryptocurrency price and volume data from Binance.US, the project constructs long/short portfolios based on relative momentum and reversal signals across a universe of cryptocurrencies. The strategy incorporates volatility-based position sizing, trading-activity conditioning, transaction costs, turnover controls, and out-of-sample evaluation.

The objective is not simply to identify a profitable backtest, but to evaluate whether apparent statistical-arbitrage effects remain robust after accounting for execution costs, parameter sensitivity, and out-of-sample performance.

## Research Question

Can cross-sectional momentum and reversal signals predict relative cryptocurrency returns, and do these effects remain economically significant after realistic execution costs?

## Data

Historical cryptocurrency price and trading-volume data are obtained from Binance.US using the `python-binance` API.

- Asset class: Cryptocurrencies
- Quote currency: USDT
- Frequency: 4-hour bars
- Research period: 2020–2022
- Initial universe: approximately 30–50 major cryptocurrencies
- Minimum historical coverage requirement: 30%

The strategy uses:

- Close prices for return and signal construction
- Quote volume as a proxy for trading activity and information arrival

## Methodology

### Cross-Sectional Momentum

Momentum is measured using medium-term historical returns. The primary specification uses a 360-bar lookback, corresponding to approximately 60 days of 4-hour observations.

At each rebalance date, cryptocurrencies are ranked cross-sectionally according to their momentum signals.

### Reversal

The research framework also supports short-horizon reversal signals, defined as the negative of recent returns.

Momentum and reversal can be independently weighted, allowing the framework to test momentum-only, reversal-only, and combined strategies.

### Trading Activity Conditioning

Trading volume is used as a proxy for information arrival and market activity.

Rather than comparing raw volume across different cryptocurrencies, activity is standardized relative to each cryptocurrency's own recent history.

Momentum signals are emphasized during periods of unusually high activity, consistent with the hypothesis that new information can generate persistent price movements.

### Portfolio Construction

The strategy constructs a cross-sectional long/short portfolio:

1. Rank assets according to the trading signal.
2. Long the highest-ranked assets.
3. Short the lowest-ranked assets.
4. Scale positions according to signal strength and inverse realized volatility.
5. Normalize the portfolio to approximately +50% long and -50% short exposure.

This produces an approximately dollar-neutral portfolio with gross exposure near 100%.

### Turnover Control

Two mechanisms are used to reduce excessive trading:

- Partial-rebalancing / weight smoothing
- Rebalancing every six 4-hour bars, approximately once per day

These controls reduce turnover and therefore the impact of transaction costs.

## Execution Costs

Two execution scenarios are supported:

- Limit-order scenario: 7 bps
- Market-order scenario: 20 bps

Transaction costs are applied according to portfolio turnover.

The limit-order scenario should be interpreted as a cost assumption rather than a guarantee of passive-order execution, since fill probability and adverse selection are not explicitly modeled.

## Performance Evaluation

The backtest evaluates:

- Gross total return
- Net total return
- Annualized mean return
- Annualized volatility
- Sharpe ratio
- Autocorrelation-adjusted Sharpe ratio
- Maximum drawdown
- Alpha relative to Bitcoin
- Beta relative to Bitcoin
- Portfolio turnover
- Gross exposure

## Robustness Testing

### In-Sample vs. Out-of-Sample

The research period is divided into:

- In-sample: prior to January 1, 2022
- Out-of-sample: January 1, 2022 onward

The same fixed strategy specification is evaluated in both periods to determine whether the observed effect persists outside the primary research sample.

### Parameter Sensitivity

Momentum lookback periods and rebalance frequencies are varied to determine whether performance exists across a reasonable parameter region rather than at a single optimized parameter combination.

## Results

### Gross vs. Net Performance

![Gross vs Net Equity](results/gross_vs_net_equity.png)

### Net Strategy Equity

![Net Equity Curve](results/net_equity_curve.png)

### Return Distribution

![Return Distribution](results/return_distribution.png)

### Parameter Sensitivity

![Parameter Sensitivity](results/parameter_sensitivity.png)

## Key Findings

The research identifies evidence of cross-sectional momentum during portions of the sample, particularly when momentum is conditioned on elevated trading activity.

However, performance is sensitive to transaction costs and deteriorates materially out of sample. The final specification therefore does not provide sufficiently robust evidence that the strategy, as implemented, represents a deployable statistical-arbitrage strategy.

This result highlights the importance of execution costs, parameter robustness, and out-of-sample validation when evaluating apparent quantitative trading signals.

## Limitations

Several limitations should be considered when interpreting the results:

- The cryptocurrency universe is constructed using assets known today, creating potential survivorship bias.
- Binance.US availability is checked using current exchange information rather than a historical point-in-time constituent database.
- The minimum-coverage filter uses the full backtest period and therefore introduces some look-ahead bias into universe construction.
- Limit-order fill probabilities and adverse selection are not modeled.
- Funding rates, borrow costs, and short-sale constraints are not explicitly modeled.
- Historical cryptocurrency market structure may differ materially from current market conditions.