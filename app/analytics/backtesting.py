import math

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


def _validate_prices(
    prices: pd.Series,
    minimum_length: int = 2,
) -> pd.Series:
    if not isinstance(prices, pd.Series):
        raise ValueError("prices must be a pandas Series")

    if len(prices) < minimum_length:
        raise ValueError("Insufficient price history")

    if not prices.index.is_unique:
        raise ValueError("Price timestamps must be unique")

    prices = prices.sort_index().astype(float)

    if not np.isfinite(prices.to_numpy()).all():
        raise ValueError("Prices must be finite")

    if (prices <= 0).any():
        raise ValueError("Prices must be positive")

    return prices


def _validate_costs(
    fee_rate: float,
    slippage_rate: float,
) -> float:
    if not 0 <= fee_rate < 1:
        raise ValueError("Invalid fee_rate")

    if not 0 <= slippage_rate < 1:
        raise ValueError("Invalid slippage_rate")

    cost_rate = fee_rate + slippage_rate

    if cost_rate >= 1:
        raise ValueError("Combined trading cost must be below 1")

    return cost_rate


def _calculate_trade_statistics(trades: list[dict]) -> dict:
    winning_trades = [
        trade for trade in trades
        if trade["return_pct"] > 0
    ]

    losing_trades = [
        trade for trade in trades
        if trade["return_pct"] < 0
    ]

    gross_profit = sum(
        trade["return_pct"] for trade in winning_trades
    )

    gross_loss = abs(sum(
        trade["return_pct"] for trade in losing_trades
    ))

    return {
        "trade_entries": len(trades),
        "winning_trades": len(winning_trades),
        "losing_trades": len(losing_trades),
        "win_rate_pct": (
            len(winning_trades) / len(trades) * 100
            if trades else 0.0
        ),
        "profit_factor": (
            gross_profit / gross_loss
            if gross_loss > 0 else None
        ),
    }


def _calculate_sharpe(
    returns: pd.Series,
    periods_per_year: int,
) -> float | None:
    standard_deviation = returns.std(ddof=1)

    if (
        pd.isna(standard_deviation)
        or standard_deviation <= 0
    ):
        return None

    return float(
        returns.mean()
        / standard_deviation
        * math.sqrt(periods_per_year)
    )


def _build_trades(
    prices: pd.Series,
    position: pd.Series,
    cost_rate: float,
) -> list[dict]:
    trades = []
    current_trade = None

    for i in range(len(position)):
        previous_position = (
            position.iloc[i - 1] if i > 0 else 0
        )
        current_position = position.iloc[i]

        execution_index = max(i - 1, 0)
        execution_time = int(prices.index[execution_index])
        execution_price = float(prices.iloc[execution_index])

        if previous_position == 0 and current_position == 1:
            current_trade = {
                "entry_timestamp": execution_time,
                "entry_price": execution_price,
            }

        elif previous_position == 1 and current_position == 0:
            if current_trade is not None:
                gross_return = (
                    execution_price / current_trade["entry_price"] - 1
                )

                net_return = (
                    (1 - cost_rate)
                    * (1 + gross_return)
                    * (1 - cost_rate)
                    - 1
                )

                trades.append({
                    **current_trade,
                    "exit_timestamp": execution_time,
                    "exit_price": execution_price,
                    "return_pct": net_return * 100,
                    "status": "closed",
                })

                current_trade = None

    if current_trade is not None:
        exit_price = float(prices.iloc[-1])

        gross_return = (
            exit_price / current_trade["entry_price"] - 1
        )

        net_return = (
            (1 - cost_rate)
            * (1 + gross_return)
            * (1 - cost_rate)
            - 1
        )

        trades.append({
            **current_trade,
            "exit_timestamp": int(prices.index[-1]),
            "exit_price": exit_price,
            "return_pct": net_return * 100,
            "status": "forced_exit",
        })

    return trades



def backtest_sma_crossover(
    prices: pd.Series,
    fast: int = 20,
    slow: int = 50,
    fee_rate: float = 0.001,
    slippage_rate: float = 0.0005,
    periods_per_year: int = 8760,
) -> dict:

    if fast < 1 or slow <= fast:
        raise ValueError("Invalid moving average periods")

    if periods_per_year < 1:
        raise ValueError("periods_per_year must be positive")

    prices = _validate_prices(prices, slow + 1)
    cost_rate = _validate_costs(fee_rate, slippage_rate)

    fast_ma = prices.rolling(fast).mean()
    slow_ma = prices.rolling(slow).mean()

    signal = (fast_ma > slow_ma).astype(int)

    # Signal at candle t is executed for candle t+1.
    position = signal.shift(1).fillna(0).astype(int)

    market_returns = prices.pct_change(
        fill_method=None
    ).fillna(0)

    turnover = position.diff().abs()
    turnover.iloc[0] = position.iloc[0]

    trading_costs = turnover * cost_rate

    strategy_factors = (
        (1 + position * market_returns)
        * (1 - trading_costs)
    )

    forced_exit = bool(position.iloc[-1] == 1)

    if forced_exit:
        strategy_factors.iloc[-1] *= 1 - cost_rate

    strategy_returns = strategy_factors - 1

    strategy_equity = strategy_factors.cumprod()
    benchmark_equity = (1 + market_returns).cumprod()

    strategy_drawdown = (
        strategy_equity / strategy_equity.cummax() - 1
    )

    benchmark_drawdown = (
        benchmark_equity / benchmark_equity.cummax() - 1
    )

    trades = _build_trades(
        prices,
        position,
        cost_rate,
    )

    total_costs_pct = (
        1 - (1 - trading_costs).prod()
    )

    if forced_exit:
        total_costs_pct = (
            1
            - (1 - trading_costs).prod()
            * (1 - cost_rate)
        )

    trade_statistics = _calculate_trade_statistics(trades)

    return {
        "parameters": {
            "fast_period": fast,
            "slow_period": slow,
            "fee_rate": fee_rate,
            "slippage_rate": slippage_rate,
            "periods_per_year": periods_per_year,
        },
        "metrics": {
            "strategy_return_pct": float(
                (strategy_equity.iloc[-1] - 1) * 100
            ),
            "buy_hold_return_pct": float(
                (benchmark_equity.iloc[-1] - 1) * 100
            ),
            "strategy_max_drawdown_pct": float(
                strategy_drawdown.min() * 100
            ),
            "buy_hold_max_drawdown_pct": float(
                benchmark_drawdown.min() * 100
            ),
            "total_fees_and_slippage_pct": float(
                total_costs_pct * 100
            ),
            "sharpe_ratio": _calculate_sharpe(
                strategy_returns,
                periods_per_year,
            ),
            **trade_statistics,
        },
        "trades": trades,
        "data": [
            {
                "timestamp": int(index),
                "price": float(prices.loc[index]),
                "position": int(position.loc[index]),
                "strategy_equity": float(
                    strategy_equity.loc[index]
                ),
                "benchmark_equity": float(
                    benchmark_equity.loc[index]
                ),
                "drawdown_pct": float(
                    strategy_drawdown.loc[index] * 100
                ),
            }
            for index in prices.index
        ],
    }


def _create_forecasting_features(
    prices: pd.Series,
    volume: pd.Series | None = None,
) -> pd.DataFrame:
    features = pd.DataFrame(index=prices.index)

    features["return_1"] = prices.pct_change(
        fill_method=None
    )

    features["return_3"] = prices.pct_change(
        3,
        fill_method=None,
    )

    features["return_6"] = prices.pct_change(
        6,
        fill_method=None,
    )

    sma_20 = prices.rolling(20).mean()

    features["sma_ratio"] = prices / sma_20 - 1

    features["volatility_20"] = (
        prices.pct_change(fill_method=None)
        .rolling(20)
        .std()
    )

    delta = prices.diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False,
    ).mean()

    avg_loss = losses.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False,
    ).mean()

    rs = avg_gain / avg_loss

    rsi = 100 - (100 / (1 + rs))

    rsi = rsi.mask(
        (avg_loss == 0) & (avg_gain > 0),
        100,
    )

    rsi = rsi.mask(
        (avg_gain == 0) & (avg_loss > 0),
        0,
    )

    rsi = rsi.mask(
        (avg_gain == 0) & (avg_loss == 0),
        50,
    )

    features["rsi_14"] = rsi

    if volume is not None:
        if not isinstance(volume, pd.Series):
            raise ValueError("volume must be a pandas Series")

        volume = volume.reindex(prices.index).astype(float)

        if (
            volume.isna().any()
            or not np.isfinite(volume.to_numpy()).all()
            or (volume < 0).any()
        ):
            raise ValueError("Volume must be finite and non-negative")

        features["volume_change"] = volume.pct_change(
            fill_method=None
        )
    else:
        features["volume_change"] = 0.0

    return features.replace(
        [np.inf, -np.inf],
        np.nan,
    )


def backtest_forecasting_model(
    prices: pd.Series,
    volume: pd.Series | None = None,
    initial_train_size: int = 500,
    step_size: int = 24,
    max_train_samples: int = 1000,
    prediction_threshold: float = 0.0,
    fee_rate: float = 0.001,
    slippage_rate: float = 0.0005,
    periods_per_year: int = 8760,
    n_estimators: int = 100,
    random_state: int = 42,
) -> dict:
    """
    Walk-forward backtest for the Random Forest forecasting model.

    Each prediction uses information available at candle t.
    Its position is applied to the return of candle t+1.

    The strategy is long-only:
        prediction > threshold  -> long
        otherwise               -> cash
    """

    if initial_train_size < 30:
        raise ValueError("initial_train_size must be at least 30")

    if step_size < 1:
        raise ValueError("step_size must be positive")

    if max_train_samples < initial_train_size:
        raise ValueError(
            "max_train_samples must be >= initial_train_size"
        )

    if prediction_threshold < 0:
        raise ValueError("prediction_threshold cannot be negative")

    if periods_per_year < 1:
        raise ValueError("periods_per_year must be positive")

    if n_estimators < 1:
        raise ValueError("n_estimators must be positive")

    prices = _validate_prices(
        prices,
        initial_train_size + 30,
    )

    cost_rate = _validate_costs(
        fee_rate,
        slippage_rate,
    )

    if volume is not None:
        if not volume.index.is_unique:
            raise ValueError("Volume timestamps must be unique")

        volume = volume.sort_index()

    features = _create_forecasting_features(
        prices,
        volume,
    )

    # Target at t = return from t to t+1.
    targets = prices.pct_change(
        fill_method=None
    ).shift(-1)

    dataset = features.copy()
    dataset["target"] = targets

    dataset = dataset.replace(
        [np.inf, -np.inf],
        np.nan,
    ).dropna()

    feature_columns = list(features.columns)

    if len(dataset) <= initial_train_size:
        raise ValueError(
            "Insufficient valid samples for walk-forward backtest"
        )

    X = dataset[feature_columns]
    y = dataset["target"]

    predictions = pd.Series(
        index=X.index,
        dtype=float,
        name="predicted_return",
    )

    folds = []

    # Rolling walk-forward validation.
    # Purge the last training label to enforce strict temporal separation.
    for start in range(
        initial_train_size,
        len(X),
        step_size,
    ):
        end = min(start + step_size, len(X))

        train_start = max(
            0,
            start - max_train_samples,
        )

        X_train = X.iloc[train_start:start - 1]
        y_train = y.iloc[train_start:start - 1]

        X_test = X.iloc[start:end]

        model = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=6,
            min_samples_leaf=3,
            random_state=random_state,
            n_jobs=1,
        )

        model.fit(X_train, y_train)

        fold_predictions = model.predict(X_test)

        predictions.iloc[start:end] = fold_predictions

        folds.append({
            "train_samples": len(X_train),
            "test_samples": len(X_test),
            "first_test_timestamp": int(X_test.index[0]),
            "last_test_timestamp": int(X_test.index[-1]),
        })

    predictions = predictions.dropna()

    if predictions.empty:
        raise ValueError("No out-of-sample predictions generated")

    # A prediction at t is used for the next candle's return.
    signal = (
        predictions > prediction_threshold
    ).astype(int)

    position = (
        signal.reindex(prices.index)
        .shift(1)
        .fillna(0)
        .astype(int)
    )

    market_returns = prices.pct_change(
        fill_method=None
    ).fillna(0)

    turnover = position.diff().abs()
    turnover.iloc[0] = position.iloc[0]

    trading_costs = turnover * cost_rate

    strategy_factors = (
        (1 + position * market_returns)
        * (1 - trading_costs)
    )

    forced_exit = bool(position.iloc[-1] == 1)

    if forced_exit:
        strategy_factors.iloc[-1] *= 1 - cost_rate

    strategy_returns = strategy_factors - 1

    strategy_equity = strategy_factors.cumprod()
    evaluation_start = predictions.index[0]
    evaluation_index = prices.loc[evaluation_start:].index
    benchmark_equity = prices.loc[evaluation_index] / prices.loc[evaluation_start]

    strategy_drawdown = (
        strategy_equity / strategy_equity.cummax() - 1
    )

    benchmark_drawdown = (
        benchmark_equity / benchmark_equity.cummax() - 1
    )

    trades = _build_trades(
        prices,
        position,
        cost_rate,
    )

    total_costs_pct = (
        1 - (1 - trading_costs).prod()
    )

    if forced_exit:
        total_costs_pct = (
            1
            - (1 - trading_costs).prod()
            * (1 - cost_rate)
        )

    actuals = y.reindex(predictions.index)

    predicted_directions = np.sign(
        predictions.to_numpy()
    )

    actual_directions = np.sign(
        actuals.to_numpy()
    )

    directional_mask = predicted_directions != 0

    directional_accuracy = (
        float(
            (
                predicted_directions[directional_mask]
                == actual_directions[directional_mask]
            ).mean() * 100
        )
        if directional_mask.any()
        else None
    )

    mae = float(
        np.mean(
            np.abs(
                predictions.to_numpy()
                - actuals.to_numpy()
            )
        )
    )

    rmse = float(
        np.sqrt(
            np.mean(
                (
                    predictions.to_numpy()
                    - actuals.to_numpy()
                ) ** 2
            )
        )
    )

    trade_statistics = _calculate_trade_statistics(trades)

    return {
        "parameters": {
            "strategy": "random_forest_long_cash",
            "execution": "signal at close t, execute at close t, earn return t to t+1",
            "purged_training_rows": 1,
            "initial_train_size": initial_train_size,
            "step_size": step_size,
            "max_train_samples": max_train_samples,
            "prediction_threshold": prediction_threshold,
            "fee_rate": fee_rate,
            "slippage_rate": slippage_rate,
            "periods_per_year": periods_per_year,
            "n_estimators": n_estimators,
            "random_state": random_state,
        },
        "forecast_metrics": {
            "mae": mae,
            "rmse": rmse,
            "direction_accuracy_pct": directional_accuracy,
            "prediction_samples": len(predictions),
            "evaluation_start_timestamp": int(evaluation_start),
        },
        "metrics": {
            "strategy_return_pct": float(
                (strategy_equity.iloc[-1] - 1) * 100
            ),
            "buy_hold_return_pct": float(
                (benchmark_equity.iloc[-1] - 1) * 100
            ),
            "strategy_max_drawdown_pct": float(
                strategy_drawdown.min() * 100
            ),
            "buy_hold_max_drawdown_pct": float(
                benchmark_drawdown.min() * 100
            ),
            "total_fees_and_slippage_pct": float(
                total_costs_pct * 100
            ),
            "sharpe_ratio": _calculate_sharpe(
                strategy_returns.loc[evaluation_index],
                periods_per_year,
            ),
            **trade_statistics,
        },
        "folds": folds,
        "trades": trades,
        "data": [
            {
                "timestamp": int(index),
                "price": float(prices.loc[index]),
                "position": int(position.loc[index]),
                "predicted_return": (
                    float(predictions.loc[index])
                    if index in predictions.index
                    else None
                ),
                "strategy_equity": float(
                    strategy_equity.loc[index]
                ),
                "benchmark_equity": float(
                    benchmark_equity.loc[index]
                ),
                "drawdown_pct": float(
                    strategy_drawdown.loc[index] * 100
                ),
            }
            for index in evaluation_index
        ],
    }