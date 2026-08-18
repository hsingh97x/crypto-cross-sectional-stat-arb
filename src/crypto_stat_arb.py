
Statistical Arbitrage in Cryptocurrencies — v3

Cross-sectional momentum  reversal research using Binance.US 4-hour data.

MAIN FEATURES
-------------
1. Cross-sectional momentum and reversal signals.
2. Volumeactivity conditioning based on each asset's OWN trading history.
3. Cross-sectional volatility-scaled longshort portfolio construction.
4. Transaction-cost scenarios
      - Limit-order scenario 7 bps per unit of turnover
      - Market-order scenario 20 bps per unit of turnover
5. EMA  partial-rebalancing smoothing.
6. Reduced rebalance frequency.
7. Gross AND net performance tracked separately.
8. Annualized mean return, annualized volatility, Sharpe, max drawdown,
   alpha and beta.
9. Autocorrelation-adjusted Sharpe.
10. In-sample  out-of-sample evaluation.
11. Parameter-sensitivity grid.
12. Explicit documentation of survivorship  universe-selection limitations.

IMPORTANT RESEARCH CAVEATS
--------------------------
- The candidate universe consists of well-known cryptocurrencies selected today.
- Binance.US symbol filtering also reflects what trades TODAY.
- The coverage filter uses the complete backtest sample.
- These introduce survivorship  look-ahead risk in universe construction.
- Limit-order costs should be interpreted as an execution SCENARIO.
  A 7 bps cost assumption does NOT guarantee that passive limit orders
  would actually receive fills.


# =====================================================================
# Imports
# =====================================================================

from binance.client import Client as bnb_client
from datetime import datetime

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# =====================================================================
# Binance.US connection
# =====================================================================

client = bnb_client(tld=US)


# =====================================================================
# Candidate universe
# =====================================================================

CANDIDATE_UNIV = [
    BTCUSDT, ETHUSDT, BNBUSDT, ADAUSDT, XRPUSDT,
    SOLUSDT, DOGEUSDT, LTCUSDT, BCHUSDT, AVAXUSDT,
    LINKUSDT, ATOMUSDT, NEARUSDT, ALGOUSDT, XLMUSDT,
    ETCUSDT, ICPUSDT, HBARUSDT, VETUSDT, FILUSDT,
    EGLDUSDT, XTZUSDT, MANAUSDT, SANDUSDT, APEUSDT,
    GRTUSDT, AAVEUSDT, UNIUSDT, COMPUSDT, ZECUSDT,
    DASHUSDT, SHIBUSDT, PEPEUSDT, CRVUSDT, SUSHIUSDT,
    SNXUSDT, 1INCHUSDT, YFIUSDT, AXSUSDT, BANDUSDT,
    BATUSDT, ENJUSDT, CHZUSDT, ANKRUSDT, KNCUSDT,
    LRCUSDT,
]


# =====================================================================
# Data acquisition
# =====================================================================

def filter_supported_usdt_symbols(candidates)
    
    Keep candidate symbols that Binance.US reports as actively trading
    against USDT today.

    IMPORTANT
    This is NOT a point-in-time universe.

    A symbol that traded in 2020-2022 but was later delisted may be
    excluded here. Therefore this step introduces survivorship bias.
    

    info = client.get_exchange_info()

    valid = set()

    for s in info.get(symbols, [])

        if (
            s.get(status) == TRADING
            and s.get(quoteAsset) == USDT
        )
            valid.add(s.get(symbol))

    return [
        sym for sym in candidates
        if sym in valid
    ]


def get_binance_klines(
    symbol,
    freq,
    start_ts=2020-01-01,
    end_ts=2022-12-31
)
    
    Download Binance historical candlestick data.
    

    data = client.get_historical_klines(
        symbol,
        freq,
        start_ts,
        end_ts
    )

    columns = [
        open_time,
        open,
        high,
        low,
        close,
        volume,
        close_time,
        quote_volume,
        num_trades,
        taker_base_volume,
        taker_quote_volume,
        ignore
    ]

    df = pd.DataFrame(
        data,
        columns=columns
    )

    # Binance timestamps are in milliseconds.
    df[open_time] = df[open_time].map(
        lambda x
        datetime.utcfromtimestamp(x  1000)
    )

    df[close_time] = df[close_time].map(
        lambda x
        datetime.utcfromtimestamp(x  1000)
    )

    return df


def download_close_and_qvol(
    univ,
    freq=4h,
    start_ts=2020-01-01,
    end_ts=2022-12-31
)
    
    Build

    px
        close-price panel

    qvol
        quote-volume panel

    Rows = timestamps
    Columns = cryptocurrencies
    

    close = {}
    qvol = {}

    for sym in univ

        try

            df = get_binance_klines(
                sym,
                freq,
                start_ts=start_ts,
                end_ts=end_ts
            ).set_index(open_time)

            close[sym] = (
                df[close]
                .astype(float)
            )

            qvol[sym] = (
                df[quote_volume]
                .astype(float)
            )

        except Exception as e

            print(
                fSkipping {sym} {e}
            )

    close = (
        pd.DataFrame(close)
        .sort_index()
    )

    qvol = (
        pd.DataFrame(qvol)
        .sort_index()
    )

    if close.empty

        raise RuntimeError(
            No data downloaded. 
            Check Binance connectivitysymbols.
        )

    # Create uniform 4-hour grid.
    full_index = pd.date_range(
        close.index.min(),
        close.index.max(),
        freq=freq
    )

    # Fill only small data gaps.
    close = (
        close
        .reindex(full_index)
        .ffill(limit=3)
    )

    qvol = (
        qvol
        .reindex(full_index)
        .ffill(limit=3)
    )

    # Remove assets that contain no usable data.
    close = close.dropna(
        axis=1,
        how=all
    )

    # Keep volume columns consistent with price columns.
    qvol = (
        qvol[close.columns]
        .dropna(axis=1, how=all)
    )

    return close, qvol


# =====================================================================
# Universe construction
# =====================================================================

def build_universe(
    px,
    min_coverage=0.30
)
    
    Keep cryptocurrencies with data for at least a chosen percentage
    of the FULL backtest window.

    IMPORTANT LIMITATION
    This uses information from the entire sample to decide whether a
    cryptocurrency enters the universe.

    Therefore universe construction itself contains look-ahead bias,
    although the trading signals remain causal.
    

    coverage = (
        px.notna()
        .mean()
    )

    keep_cols = (
        coverage[
            coverage = min_coverage
        ]
        .index
        .tolist()
    )

    print(
        fCoverage filter 
        fkeeping {len(keep_cols)}  {px.shape[1]} assets 
        f(min_coverage={min_coverage.0%})
    )

    return keep_cols


# =====================================================================
# Annualization
# =====================================================================

def annualize_factor(freq str) - float
    
    Approximate number of bars per year.

    For 4-hour crypto bars

        24  4 = 6 barsday
        6  365 = 2190 barsyear
    

    f = (
        freq
        .lower()
        .strip()
    )

    if f.endswith(h)

        hours = int(
            f[-1]
        )

        return (
            24  hours
        )  365

    if f.endswith(d)

        days = int(
            f[-1]
        )

        return (
            365  days
        )

    return 365


# =====================================================================
# Statistical helpers
# =====================================================================

def zscore_cross_sectional(
    df pd.DataFrame
) - pd.DataFrame
    
    Standardize across cryptocurrencies at each timestamp.

    At each t

        z_i,t =
        (signal_i,t - mean_t)
        
        cross-sectional std_t
    

    mu = df.mean(
        axis=1
    )

    sd = (
        df.std(
            axis=1,
            ddof=0
        )
        .replace(
            0,
            np.nan
        )
    )

    return (
        df
        .sub(mu, axis=0)
        .div(sd, axis=0)
    )


def zscore_time_series(
    df pd.DataFrame,
    window=60,
    min_periods=20
) - pd.DataFrame
    
    Rolling own-history z-score for each cryptocurrency.

    Unlike the cross-sectional z-score, this asks

        Is activity unusually high for THIS coin
        relative to its recent history
    

    mu = (
        df
        .rolling(
            window=window,
            min_periods=min_periods
        )
        .mean()
    )

    sd = (
        df
        .rolling(
            window=window,
            min_periods=min_periods
        )
        .std()
        .replace(
            0,
            np.nan
        )
    )

    return (
        df - mu
    )  sd


def compute_max_drawdown(
    equity pd.Series
) - float
    
    Worst peak-to-trough percentage decline.
    

    peak = (
        equity
        .cummax()
    )

    drawdown = (
        equity  peak
        - 1.0
    )

    return float(
        drawdown.min()
    )


def alpha_beta(
    port_rets pd.Series,
    mkt_rets pd.Series,
    ann_factor float
)
    
    Regression

        portfolio return
        =
        alpha
        +
        beta  BTC return
        +
        residual

    Returns

        annualized alpha
        BTC beta
    

    df = (
        pd.concat(
            [
                port_rets,
                mkt_rets
            ],
            axis=1
        )
        .dropna()
    )

    if len(df)  50

        return (
            np.nan,
            np.nan
        )

    y = (
        df.iloc[, 0]
        .values
    )

    x = (
        df.iloc[, 1]
        .values
    )

    X = np.vstack(
        [
            np.ones_like(x),
            x
        ]
    ).T

    coef = np.linalg.lstsq(
        X,
        y,
        rcond=None
    )[0]

    alpha_bar = coef[0]

    beta = coef[1]

    alpha_ann = (
        alpha_bar
         ann_factor
    )

    return (
        float(alpha_ann),
        float(beta)
    )


# =====================================================================
# Sharpe ratios
# =====================================================================

def sharpe_autocorr_adjusted(
    net pd.Series,
    ann_factor float,
    max_lag=5
)
    
    Report both

    1. Naive annualized Sharpe
    2. Finite-lag autocorrelation-adjusted Sharpe

    The adjustment is useful because

    - EMA smoothing
    - holding weights across multiple bars
    - lower-frequency rebalancing

    can introduce serial dependence in strategy returns.

    This is best described in the project as an
    autocorrelation-adjusted Sharpe using a finite-lag correction.
    

    r = (
        net
        .dropna()
    )

    if len(r) == 0

        return (
            np.nan,
            np.nan
        )

    if r.std() == 0

        naive_sharpe = np.nan

    else

        naive_sharpe = float(
            (
                r.mean()
                
                r.std()
            )
            
            np.sqrt(
                ann_factor
            )
        )

    if len(r)  30

        return (
            naive_sharpe,
            naive_sharpe
        )

    acf = []

    for lag in range(
        1,
        max_lag + 1
    )

        a = r.autocorr(
            lag=lag
        )

        if (
            a is None
            or np.isnan(a)
        )

            a = 0.0

        acf.append(a)

    # Finite-lag autocorrelation correction.
    correction = (
        1.0
        +
        2.0
        
        sum(
            (
                1
                -
                lag
                
                (
                    max_lag
                    + 1
                )
            )
            
            acf[
                lag - 1
            ]

            for lag in range(
                1,
                max_lag + 1
            )
        )
    )

    # Protect against pathological numerical values.
    correction = max(
        correction,
        1e-6
    )

    adj_sharpe = (
        naive_sharpe
        
        np.sqrt(
            correction
        )
    )

    return (
        naive_sharpe,
        float(adj_sharpe)
    )


# =====================================================================
# Signal construction helpers
# =====================================================================

def trailing_vol(
    rets pd.DataFrame,
    window=40,
    min_periods=10,
    vol_floor=1e-6
)
    
    Trailing realized volatility by cryptocurrency.

    Used for cross-sectional risk scaling.
    

    vol = (
        rets
        .rolling(
            window=window,
            min_periods=min_periods
        )
        .std()
    )

    # Cross-sectional median used as a fallback when an asset
    # has insufficient recent data.
    row_med = (
        vol
        .median(axis=1)
    )

    vol = vol.apply(
        lambda row
        row.fillna(
            row_med.loc[
                row.name
            ]
        ),
        axis=1
    )

    vol = (
        vol
        .ffill()
    )

    return (
        vol
        .clip(
            lower=vol_floor
        )
    )


def activity_zscore_own_history(
    qvol pd.DataFrame,
    window=20,
    min_periods=5,
    ts_window=60
)
    
    Volumeactivity signal.

    Step 1
        log transform quote volume

    Step 2
        calculate rolling average volume

    Step 3
        compare each cryptocurrency's activity against ITS OWN
        historical activity.

    Positive value
        activity above recent normal

    Negative value
        activity below recent normal
    

    act = (
        np.log1p(qvol)
        .rolling(
            window=window,
            min_periods=min_periods
        )
        .mean()
    )

    return zscore_time_series(
        act,
        window=ts_window,
        min_periods=max(
            20,
            ts_window  3
        )
    )


def combine_signals(
    components,
    index
)
    
    Combine signal components correctly.

    components is a list of

        (weight, signal_dataframe)

    IMPORTANT
    Components whose portfolio weight is zero are removed completely.

    Example

        w_mom = 1.0
        w_rev = 0.0

    means reversal CANNOT

    - change signal availability
    - contribute zeros
    - alter the cross-sectional ranking
    

    active = [
        (w, s)
        for w, s in components
        if w != 0
    ]

    if not active

        return pd.DataFrame(
            np.nan,
            index=index,
            columns=components[0][1].columns
        )

    combo = sum(
        w
        
        s.fillna(0.0)

        for w, s
        in active
    )

    mask = (
        active[0][1]
        .notna()
    )

    for _, s in active[1]

        mask = (
            mask
            
            s.notna()
        )

    return (
        combo
        .where(mask)
    )


# =====================================================================
# Portfolio construction
# =====================================================================

def build_ls_weights_vol_scaled(
    signal,
    rets,
    q=0.30,
    vol_window=40,
    vol_min_periods=10,
    winsor_q=0.01,
    use_signal_strength=True
)
    
    Build cross-sectional longshort portfolio.

    At each timestamp

    1. Winsorize extreme signal values.
    2. Cross-sectionally standardize.
    3. Rank cryptocurrencies.
    4. Long top q fraction.
    5. Short bottom q fraction.
    6. Weight according to approximately

           signal
           --------
           volatility

    7. Normalize
           longs = +0.50
           shorts = -0.50

    Result
        approximately dollar-neutral portfolio
        with gross exposure around 1.0.
    

    sig = signal.copy()

    # ---------------------------------------------------------
    # Winsorization
    # ---------------------------------------------------------

    if (
        winsor_q is not None
        and
        0  winsor_q  0.5
    )

        lo = (
            sig
            .quantile(
                winsor_q,
                axis=1
            )
        )

        hi = (
            sig
            .quantile(
                1 - winsor_q,
                axis=1
            )
        )

        sig = sig.clip(
            lower=lo,
            upper=hi,
            axis=0
        )

    # Standardize signal at each bar.
    sig = zscore_cross_sectional(
        sig
    )

    # Estimate trailing realized volatility.
    vol = trailing_vol(
        rets,
        window=vol_window,
        min_periods=vol_min_periods
    ).reindex(
        sig.index
    )

    # Rank coins cross-sectionally.
    ranks = sig.rank(
        axis=1,
        method=first,
        ascending=True
    )

    # Number of available names.
    n = (
        sig
        .notna()
        .sum(axis=1)
    )

    # Number of names in EACH tail.
    k = (
        n  q
    ).astype(int)

    # Initialize weight matrix.
    w = pd.DataFrame(
        0.0,
        index=sig.index,
        columns=sig.columns
    )

    # ---------------------------------------------------------
    # Construct portfolio one timestamp at a time.
    # ---------------------------------------------------------

    for t in sig.index

        kt = k.loc[t]

        if kt  1

            continue

        rt = (
            ranks
            .loc[t]
            .dropna()
        )

        if len(rt)  2  kt

            continue

        # Lowest signals are shorted.
        shorts = (
            rt
            .nsmallest(kt)
            .index
        )

        # Highest signals are bought.
        longs = (
            rt
            .nlargest(kt)
            .index
        )

        if use_signal_strength

            long_score = (
                sig
                .loc[t, longs]
                .abs()
            )

            short_score = (
                sig
                .loc[t, shorts]
                .abs()
            )

        else

            long_score = pd.Series(
                1.0,
                index=longs
            )

            short_score = pd.Series(
                1.0,
                index=shorts
            )

        # Risk scaling.
        inv_vol_long = (
            1.0
            
            vol.loc[t, longs]
        )

        inv_vol_short = (
            1.0
            
            vol.loc[t, shorts]
        )

        # Signal strength  volatility.
        long_raw = (
            long_score
            
            inv_vol_long
        ).replace(
            [
                np.inf,
                -np.inf
            ],
            np.nan
        ).dropna()

        short_raw = (
            short_score
            
            inv_vol_short
        ).replace(
            [
                np.inf,
                -np.inf
            ],
            np.nan
        ).dropna()

        if (
            len(long_raw) == 0
            or
            len(short_raw) == 0
        )

            continue

        # Normalize long book to +50%.
        w.loc[
            t,
            long_raw.index
        ] = (
            +0.5
            
            (
                long_raw
                
                long_raw.sum()
            )
        )

        # Normalize short book to -50%.
        w.loc[
            t,
            short_raw.index
        ] = (
            -0.5
            
            (
                short_raw
                
                short_raw.sum()
            )
        )

    return w


# =====================================================================
# Core backtest
# =====================================================================

def run_backtest(
    px,
    qvol,
    freq=4h,

    mom_lookback_bars=360,
    mom_skip_bars=1,

    rev_lookback_bars=12,

    q=0.30,

    w_mom=1.0,
    w_rev=0.0,

    use_volume_conditioning=True,
    vol_activity_window=20,

    weights_vol_window=40,
    weights_vol_min_periods=10,

    execution=limit,

    one_way_turnover=True,

    smooth_lambda=0.7,

    rebalance_every=6
)
    
    Main strategy backtest.
    

    ann = annualize_factor(
        freq
    )

    # ---------------------------------------------------------
    # Asset returns
    # ---------------------------------------------------------

    rets = (
        px
        .pct_change()
    )

    # ---------------------------------------------------------
    # Momentum
    # ---------------------------------------------------------

    mom = (
        px.shift(
            mom_skip_bars
        )
        
        px.shift(
            mom_skip_bars
            +
            mom_lookback_bars
        )
        -
        1.0
    )

    # ---------------------------------------------------------
    # Reversal
    # ---------------------------------------------------------

    rev = -(
        px.shift(1)
        
        px.shift(
            1
            +
            rev_lookback_bars
        )
        -
        1.0
    )

    # ---------------------------------------------------------
    # Volumeactivity conditioning
    # ---------------------------------------------------------

    if use_volume_conditioning

        act_z = activity_zscore_own_history(
            qvol,
            window=vol_activity_window,
            min_periods=max(
                5,
                vol_activity_window  4
            )
        )

        # Leave NaN values as unavailable.
        # We DO NOT automatically classify early missing activity
        # as low activity.
        mom_c = mom.where(
            act_z  0
        )

        rev_c = rev.where(
            act_z = 0
        )

    else

        mom_c = mom

        rev_c = rev

    # ---------------------------------------------------------
    # Standardize signals across assets
    # ---------------------------------------------------------

    zs_mom = zscore_cross_sectional(
        mom_c
    )

    zs_rev = zscore_cross_sectional(
        rev_c
    )

    # ---------------------------------------------------------
    # Valid return history
    # ---------------------------------------------------------

    rets_bt = (
        rets
        .dropna(
            how=all
        )
    )

    # ---------------------------------------------------------
    # Combine signals
    # ---------------------------------------------------------

    combo = combine_signals(
        [
            (
                w_mom,
                zs_mom
            ),
            (
                w_rev,
                zs_rev
            )
        ],
        index=zs_mom.index
    )

    combo = combo.reindex(
        rets_bt.index
    )

    # ---------------------------------------------------------
    # Convert signal to target weights
    # ---------------------------------------------------------

    w = build_ls_weights_vol_scaled(
        signal=combo,
        rets=rets_bt,
        q=q,
        vol_window=weights_vol_window,
        vol_min_periods=weights_vol_min_periods,
        use_signal_strength=True
    )

    # ---------------------------------------------------------
    # Warm-up
    # ---------------------------------------------------------

    warmup = (
        max(
            mom_lookback_bars
            +
            mom_skip_bars,

            rev_lookback_bars
            +
            1,

            weights_vol_window,

            vol_activity_window
        )
        +
        5
    )

    w = (
        w
        .iloc[warmup]
    )

    rets_bt = (
        rets_bt
        .reindex(
            w.index
        )
    )

    # ---------------------------------------------------------
    # EMA  partial-rebalancing smoothing
    # ---------------------------------------------------------

    w_sm = w.copy()

    for i in range(
        1,
        len(w_sm.index)
    )

        w_sm.iloc[i] = (
            (
                1
                -
                smooth_lambda
            )
            
            w_sm.iloc[i]
            +
            smooth_lambda
            
            w_sm.iloc[
                i - 1
            ]
        )

    w = w_sm

    # ---------------------------------------------------------
    # Rebalance only every N bars
    # ---------------------------------------------------------

    if (
        rebalance_every
        is not None
        and
        rebalance_every  1
    )

        mask = (
            np.arange(
                len(w)
            )
            %
            rebalance_every
        ) == 0

        mask_s = pd.Series(
            mask,
            index=w.index
        )

        w_rb = w.copy()

        # Clear weights between scheduled rebalance bars.
        w_rb.loc[
            ~mask_s,
            
        ] = np.nan

        # Hold prior portfolio between trades.
        w = (
            w_rb
            .ffill()
        )

    # ---------------------------------------------------------
    # Avoid look-ahead
    # today's return earns yesterday's portfolio weights.
    # ---------------------------------------------------------

    w_lag = (
        w
        .shift(1)
    )

    # Only execute positions where that asset actually has a return.
    w_eff = (
        w_lag
        .where(
            rets_bt.notna(),
            0.0
        )
    )

    # ---------------------------------------------------------
    # GROSS strategy return
    # BEFORE execution costs
    # ---------------------------------------------------------

    gross = (
        w_eff
        
        rets_bt.fillna(0.0)
    ).sum(
        axis=1
    )

    # ---------------------------------------------------------
    # Turnover
    # ---------------------------------------------------------

    l1_turnover = (
        w_eff
        .diff()
        .abs()
        .sum(axis=1)
    )

    if one_way_turnover

        trn = (
            0.5
            
            l1_turnover
        )

    else

        trn = l1_turnover

    # ---------------------------------------------------------
    # Execution-cost scenario
    # ---------------------------------------------------------

    execution_lower = (
        execution
        .lower()
    )

    if execution_lower == limit

        # Course assumption
        # 7 bps commissions.

        # IMPORTANT
        # This is a SCENARIO.
        # We are not modeling probability of fill or adverse selection.
        tc_bps = 7.0

    elif execution_lower == market

        # Course assumption
        # 7 bps commission
        # +
        # 13 bps estimated slippage
        tc_bps = 20.0

    else

        raise ValueError(
            execution must be 'limit' or 'market'
        )

    transaction_cost = (
        tc_bps
        
        1e4
    )  trn

    # ---------------------------------------------------------
    # NET strategy return
    # AFTER execution costs
    # ---------------------------------------------------------

    net = (
        gross
        -
        transaction_cost
    )

    # ---------------------------------------------------------
    # Gross and net equity curves
    # ---------------------------------------------------------

    gross_equity = (
        1
        +
        gross.fillna(0.0)
    ).cumprod()

    net_equity = (
        1
        +
        net.fillna(0.0)
    ).cumprod()

    # ---------------------------------------------------------
    # Return  volatility statistics
    # ---------------------------------------------------------

    annualized_mean_return = (
        net.mean()
        
        ann
    )

    annualized_vol = (
        net.std()
        
        np.sqrt(
            ann
        )
    )

    gross_annualized_mean_return = (
        gross.mean()
        
        ann
    )

    gross_annualized_vol = (
        gross.std()
        
        np.sqrt(
            ann
        )
    )

    # ---------------------------------------------------------
    # Sharpe ratios
    # ---------------------------------------------------------

    naive_sharpe, adj_sharpe = (
        sharpe_autocorr_adjusted(
            net,
            ann_factor=ann
        )
    )

    # Gross Sharpe is useful for seeing the alpha BEFORE costs.
    gross_naive_sharpe, gross_adj_sharpe = (
        sharpe_autocorr_adjusted(
            gross,
            ann_factor=ann
        )
    )

    # ---------------------------------------------------------
    # Alpha  beta vs BTC
    # ---------------------------------------------------------

    alpha_ann = np.nan

    beta = np.nan

    if BTCUSDT in rets_bt.columns

        alpha_ann, beta = alpha_beta(
            net,
            rets_bt[
                BTCUSDT
            ],
            ann_factor=ann
        )

    # ---------------------------------------------------------
    # Performance statistics
    # ---------------------------------------------------------

    stats = {

        Start
            str(
                net.index.min()
            ),

        End
            str(
                net.index.max()
            ),

        Assets in panel
            int(
                px.shape[1]
            ),

        Avg #Names (executed)
            float(
                (
                    w_eff.abs()
                    
                    0
                )
                .sum(axis=1)
                .mean()
            ),

        Avg Gross Exposure (executed)
            float(
                w_eff
                .abs()
                .sum(axis=1)
                .mean()
            ),

        Pct Bars Invested (executed)
            float(
                (
                    w_eff
                    .abs()
                    .sum(axis=1)
                    
                    0
                )
                .mean()
            ),

        # -----------------------------------------------------
        # Gross strategy metrics
        # -----------------------------------------------------

        Gross Total Return
            float(
                gross_equity.iloc[-1]
                -
                1.0
            ),

        Gross Annualized Mean Return
            float(
                gross_annualized_mean_return
            ),

        Gross Annualized Volatility
            float(
                gross_annualized_vol
            ),

        Gross Sharpe (naive, ann.)
            gross_naive_sharpe,

        Gross Sharpe (autocorr-adj., ann.)
            gross_adj_sharpe,

        # -----------------------------------------------------
        # Net strategy metrics
        # -----------------------------------------------------

        Net Total Return
            float(
                net_equity.iloc[-1]
                -
                1.0
            ),

        Net Annualized Mean Return
            float(
                annualized_mean_return
            ),

        Net Annualized Volatility
            float(
                annualized_vol
            ),

        Sharpe (naive, ann.)
            naive_sharpe,

        Sharpe (autocorr-adj., ann.)
            adj_sharpe,

        Net Max Drawdown
            compute_max_drawdown(
                net_equity
            ),

        Gross Max Drawdown
            compute_max_drawdown(
                gross_equity
            ),

        # -----------------------------------------------------
        # Trading  execution
        # -----------------------------------------------------

        (
            Avg Turnover (one-way)
            if one_way_turnover
            else
            Avg Turnover (two-way)
        )
            float(
                trn.mean()
            ),

        TC Model (bps)
            float(
                tc_bps
            ),

        Execution Scenario
            execution_lower,

        # -----------------------------------------------------
        # Factor exposure
        # -----------------------------------------------------

        Alpha vs BTC (ann.)
            (
                float(alpha_ann)
                if
                not np.isnan(alpha_ann)
                else
                np.nan
            ),

        Beta vs BTC
            (
                float(beta)
                if
                not np.isnan(beta)
                else
                np.nan
            ),

        # -----------------------------------------------------
        # Strategy parameters
        # -----------------------------------------------------

        smooth_lambda
            float(
                smooth_lambda
            ),

        rebalance_every
            int(
                rebalance_every
            ),

        mom_lookback_bars
            int(
                mom_lookback_bars
            ),

        rev_lookback_bars
            int(
                rev_lookback_bars
            ),

        w_mom
            float(
                w_mom
            ),

        w_rev
            float(
                w_rev
            )
    }

    # Return enough data for further research and plotting.
    return {

        weights_target
            w,

        weights_executed
            w_eff,

        returns_gross
            gross,

        returns_net
            net,

        transaction_costs
            transaction_cost,

        turnover
            trn,

        equity_gross
            gross_equity,

        equity_net
            net_equity,

        signals {
            momentum
                mom,

            reversal
                rev,

            momentum_conditioned
                mom_c,

            reversal_conditioned
                rev_c,

            combined
                combo
        },

        stats
            stats
    }


# =====================================================================
# In-sample  out-of-sample evaluation
# =====================================================================

def evaluate_in_sample_out_of_sample(
    px,
    qvol,
    freq,
    params,
    split_date=2022-01-01
)
    
    Evaluate SAME fixed strategy parameters before and after split date.

    This is NOT a full walk-forward optimization.

    It is a simple robustness check

        in-sample
            period in which parameters could have been researched

        out-of-sample
            subsequent untouched period
    

    res = run_backtest(
        px,
        qvol,
        freq=freq,
        params
    )

    gross = (
        res[
            returns_gross
        ]
    )

    net = (
        res[
            returns_net
        ]
    )

    def summarize(
        gross_r,
        net_r,
        ann
    )

        if len(net_r)  30

            return {
                Gross Return
                    np.nan,

                Net Return
                    np.nan,

                Net Annualized Mean Return
                    np.nan,

                Net Annualized Volatility
                    np.nan,

                Sharpe (naive)
                    np.nan,

                Sharpe (adj)
                    np.nan,

                Max DD
                    np.nan,

                N bars
                    len(net_r)
            }

        gross_eq = (
            1
            +
            gross_r.fillna(0.0)
        ).cumprod()

        net_eq = (
            1
            +
            net_r.fillna(0.0)
        ).cumprod()

        naive, adj = (
            sharpe_autocorr_adjusted(
                net_r,
                ann
            )
        )

        return {

            Gross Return
                float(
                    gross_eq.iloc[-1]
                    -
                    1.0
                ),

            Net Return
                float(
                    net_eq.iloc[-1]
                    -
                    1.0
                ),

            Net Annualized Mean Return
                float(
                    net_r.mean()
                    
                    ann
                ),

            Net Annualized Volatility
                float(
                    net_r.std()
                    
                    np.sqrt(
                        ann
                    )
                ),

            Sharpe (naive)
                naive,

            Sharpe (adj)
                adj,

            Max DD
                compute_max_drawdown(
                    net_eq
                ),

            N bars
                len(
                    net_r
                )
        }

    ann = annualize_factor(
        freq
    )

    # ---------------------------------------------------------
    # In sample
    # ---------------------------------------------------------

    gross_is = gross[
        gross.index
        
        split_date
    ]

    net_is = net[
        net.index
        
        split_date
    ]

    # ---------------------------------------------------------
    # Out of sample
    # ---------------------------------------------------------

    gross_oos = gross[
        gross.index
        =
        split_date
    ]

    net_oos = net[
        net.index
        =
        split_date
    ]

    return {

        in_sample
            summarize(
                gross_is,
                net_is,
                ann
            ),

        out_of_sample
            summarize(
                gross_oos,
                net_oos,
                ann
            ),

        full
            res[stats]
    }


# =====================================================================
# Parameter sensitivity
# =====================================================================

def parameter_sensitivity_grid(
    px,
    qvol,
    freq,
    base_params,
    mom_grid,
    rebal_grid
)
    
    Test nearby momentum horizons and rebalance frequencies.

    Purpose

    A robust strategy should ideally perform over a REGION of
    economically sensible parameters.

    A single isolated high-Sharpe combination can be evidence of
    parameter overfitting.
    

    rows = []

    for mlb in mom_grid

        for rb in rebal_grid

            p = dict(
                base_params
            )

            p[
                mom_lookback_bars
            ] = mlb

            p[
                rebalance_every
            ] = rb

            res = run_backtest(
                px,
                qvol,
                freq=freq,
                p
            )

            rows.append({

                mom_lookback_bars
                    mlb,

                rebalance_every
                    rb,

                Net Return
                    res[
                        stats
                    ][
                        Net Total Return
                    ],

                Net Ann Vol
                    res[
                        stats
                    ][
                        Net Annualized Volatility
                    ],

                Sharpe (naive)
                    res[
                        stats
                    ][
                        Sharpe (naive, ann.)
                    ],

                Sharpe (adj)
                    res[
                        stats
                    ][
                        Sharpe (autocorr-adj., ann.)
                    ],

                Max DD
                    res[
                        stats
                    ][
                        Net Max Drawdown
                    ],

                Turnover
                    res[
                        stats
                    ][
                        Avg Turnover (one-way)
                    ]
            })

    return pd.DataFrame(
        rows
    )


# =====================================================================
# Main research run
# =====================================================================

if __name__ == __main__

    # ---------------------------------------------------------
    # Research sample
    # ---------------------------------------------------------

    freq = 4h

    start_ts = 2020-01-01

    end_ts = 2022-12-31

    # ---------------------------------------------------------
    # Current Binance.US universe filter
    # ---------------------------------------------------------

    univ = filter_supported_usdt_symbols(
        CANDIDATE_UNIV
    )

    print(
        nUniverse used 
        (supported on Binance.US TODAY — survivorship caveat applies)
    )

    print(
        univ
    )

    # ---------------------------------------------------------
    # Download data
    # ---------------------------------------------------------

    px, qvol = (
        download_close_and_qvol(
            univ,
            freq=freq,
            start_ts=start_ts,
            end_ts=end_ts
        )
    )

    # ---------------------------------------------------------
    # Coverage filter
    # ---------------------------------------------------------

    keep_cols = (
        build_universe(
            px,
            min_coverage=0.30
        )
    )

    px = px[
        keep_cols
    ]

    qvol = qvol[
        keep_cols
    ]

    # ---------------------------------------------------------
    # Baseline research parameters
    # ---------------------------------------------------------

    base_params = dict(

        # Medium-term momentum
        # 360  4 hours ≈ 60 days.
        mom_lookback_bars=360,

        # Ignore latest 4-hour bar when forming momentum.
        mom_skip_bars=1,

        # Reversal capability retained even though disabled below.
        rev_lookback_bars=12,

        # Long top 30%, short bottom 30%.
        q=0.30,

        # Current selected strategy is momentum-only.
        w_mom=1.0,

        w_rev=0.0,

        # Momentum used only during unusually high own-history activity.
        use_volume_conditioning=True,

        vol_activity_window=20,

        # Volatility scaling.
        weights_vol_window=40,

        weights_vol_min_periods=10,

        # 7-bps COURSE SCENARIO for limit-order execution.
        execution=limit,

        one_way_turnover=True,

        # EMA  partial rebalancing.
        smooth_lambda=0.7,

        # 6 four-hour bars = approximately 1 day.
        rebalance_every=6
    )

    # ---------------------------------------------------------
    # Full-sample backtest
    # ---------------------------------------------------------

    res = run_backtest(
        px=px,
        qvol=qvol,
        freq=freq,
        base_params
    )

    print(
        n
        ============================================================
    )

    print(
        FULL-SAMPLE PERFORMANCE
    )

    print(
        ============================================================
    )

    for k, v in (
        res[stats]
        .items()
    )

        print(
            f{k38} {v}
        )

    # ---------------------------------------------------------
    # In-sample vs out-of-sample
    # ---------------------------------------------------------

    print(
        n
        ============================================================
    )

    print(
        IN-SAMPLE vs OUT-OF-SAMPLE
    )

    print(
        Split date 2022-01-01
    )

    print(
        ============================================================
    )

    oos = evaluate_in_sample_out_of_sample(

        px,

        qvol,

        freq,

        base_params,

        split_date=2022-01-01
    )

    for period in [
        in_sample,
        out_of_sample
    ]

        print(
            fn{period.upper()}
        )

        for k, v in (
            oos[
                period
            ]
            .items()
        )

            print(
                f{k34} {v}
            )

    # ---------------------------------------------------------
    # Parameter sensitivity
    # ---------------------------------------------------------

    print(
        n
        ============================================================
    )

    print(
        PARAMETER SENSITIVITY
    )

    print(
        ============================================================
    )

    grid = parameter_sensitivity_grid(

        px,

        qvol,

        freq,

        base_params,

        mom_grid=[
            180,
            270,
            360,
            450
        ],

        rebal_grid=[
            3,
            6,
            12
        ]
    )

    sharpe_grid = (
        grid
        .pivot(
            index=mom_lookback_bars,
            columns=rebalance_every,
            values=Sharpe (adj)
        )
    )

    print(
        nAutocorrelation-adjusted Sharpe
    )

    print(
        sharpe_grid.round(3)
    )

    print(
        nFull sensitivity table
    )

    print(
        grid
        .round(4)
        .to_string(
            index=False
        )
    )

    # =================================================================
    # Plots
    # =================================================================

    # ---------------------------------------------------------
    # Plot 1
    # Gross vs net equity
    #
    # This directly shows the economic effect of transaction costs.
    # ---------------------------------------------------------

    plt.figure(
        figsize=(12, 6)
    )

    plt.plot(
        res[
            equity_gross
        ],
        label=Gross (before execution costs)
    )

    plt.plot(
        res[
            equity_net
        ],
        label=Net (after execution costs)
    )

    plt.title(
        Cross-Sectional Crypto Momentumn
        Gross vs Net Equity Curve
    )

    plt.xlabel(
        Date
    )

    plt.ylabel(
        Growth of $1
    )

    plt.legend()

    plt.grid(
        alpha=0.3
    )

    plt.tight_layout()

    plt.show()

    # ---------------------------------------------------------
    # Plot 2
    # Net equity only
    # ---------------------------------------------------------

    plt.figure(
        figsize=(12, 6)
    )

    plt.plot(
        res[
            equity_net
        ]
    )

    plt.title(
        Net Equity Curve — 
        Momentum + Volume Conditioning + 
        Volatility Scaling
    )

    plt.xlabel(
        Date
    )

    plt.ylabel(
        Growth of $1
    )

    plt.grid(
        alpha=0.3
    )

    plt.tight_layout()

    plt.show()

    # ---------------------------------------------------------
    # Plot 3
    # Net return distribution
    # ---------------------------------------------------------

    plt.figure(
        figsize=(10, 6)
    )

    plt.hist(
        res[
            returns_net
        ].dropna(),
        bins=60
    )

    plt.title(
        Distribution of Net 4-Hour Strategy Returns
    )

    plt.xlabel(
        Net Return
    )

    plt.ylabel(
        Frequency
    )

    plt.tight_layout()

    plt.show()

    # ---------------------------------------------------------
    # Plot 4
    # Parameter-sensitivity heatmap using matplotlib only
    # ---------------------------------------------------------

    fig, ax = plt.subplots(
        figsize=(8, 6)
    )

    image = ax.imshow(
        sharpe_grid.values,
        aspect=auto
    )

    ax.set_xticks(
        np.arange(
            len(
                sharpe_grid.columns
            )
        )
    )

    ax.set_xticklabels(
        sharpe_grid.columns
    )

    ax.set_yticks(
        np.arange(
            len(
                sharpe_grid.index
            )
        )
    )

    ax.set_yticklabels(
        sharpe_grid.index
    )

    ax.set_xlabel(
        Rebalance Every N Bars
    )

    ax.set_ylabel(
        Momentum Lookback (4h Bars)
    )

    ax.set_title(
        Parameter Sensitivity — 
        Autocorrelation-Adjusted Sharpe
    )

    # Print each Sharpe value inside its cell.
    for i in range(
        len(
            sharpe_grid.index
        )
    )

        for j in range(
            len(
                sharpe_grid.columns
            )
        )

            value = (
                sharpe_grid
                .iloc[i, j]
            )

            ax.text(
                j,
                i,
                f{value.2f},
                ha=center,
                va=center
            )

    fig.colorbar(
        image,
        ax=ax,
        label=Adjusted Sharpe
    )

    plt.tight_layout()

    plt.show()