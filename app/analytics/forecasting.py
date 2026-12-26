import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


FEATURE_COLUMNS = [
    "return_1",
    "return_3",
    "return_6",
    "sma_ratio",
    "volatility_20",
    "rsi_14",
    "volume_change",
]


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    required = {"close", "volume"}

    if not required.issubset(df.columns):
        raise ValueError("DataFrame must contain close and volume")

    if len(df) < 30:
        raise ValueError("At least 30 candles are required")

    if (
        df["close"].isna().any()
        or df["volume"].isna().any()
        or (df["close"] <= 0).any()
        or (df["volume"] < 0).any()
    ):
        raise ValueError("Invalid market data")

    features = pd.DataFrame(index=df.index)

    returns = df["close"].pct_change(fill_method=None)

    features["return_1"] = returns
    features["return_3"] = df["close"].pct_change(3)
    features["return_6"] = df["close"].pct_change(6)

    sma_20 = df["close"].rolling(20).mean()
    features["sma_ratio"] = df["close"] / sma_20 - 1

    features["volatility_20"] = returns.rolling(20).std()

    delta = df["close"].diff()

    gains = delta.clip(lower=0).ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False,
    ).mean()

    losses = -delta.clip(upper=0).ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False,
    ).mean()

    rs = gains / losses.replace(0, np.nan)
    features["rsi_14"] = 100 - 100 / (1 + rs)

    features.loc[
        (losses == 0) & (gains > 0), "rsi_14"
    ] = 100

    features.loc[
        (gains == 0) & (losses > 0), "rsi_14"
    ] = 0

    features.loc[
        (gains == 0) & (losses == 0), "rsi_14"
    ] = 50

    features["volume_change"] = df["volume"].pct_change(
        fill_method=None
    ).replace([np.inf, -np.inf], np.nan)

    return features.replace([np.inf, -np.inf], np.nan)


def _calculate_metrics(
    predictions: np.ndarray,
    actuals: np.ndarray,
) -> dict:
    predictions = np.asarray(predictions, dtype=float)
    actuals = np.asarray(actuals, dtype=float)

    if len(predictions) == 0:
        raise ValueError("No predictions available")

    if len(predictions) != len(actuals):
        raise ValueError("Predictions and actuals must have equal length")

    if not np.isfinite(predictions).all():
        raise ValueError("Predictions contain invalid values")

    if not np.isfinite(actuals).all():
        raise ValueError("Actuals contain invalid values")

    mae = mean_absolute_error(actuals, predictions)
    rmse = np.sqrt(mean_squared_error(actuals, predictions))

    nonzero_actuals = actuals != 0
    nonzero_predictions = predictions != 0

    # Direction accuracy is undefined when the model
    # never makes a directional prediction.
    if not nonzero_predictions.any():
        directional_accuracy = None

    elif nonzero_actuals.any():
        directional_accuracy = float(
            (
                np.sign(predictions[nonzero_actuals])
                == np.sign(actuals[nonzero_actuals])
            ).mean() * 100
        )

    else:
        directional_accuracy = None

    coverage = int(
        (nonzero_predictions & nonzero_actuals).sum()
    )

    total_directional_cases = int(nonzero_actuals.sum())

    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "direction_accuracy_pct": directional_accuracy,
        "directional_coverage_pct": (
            float(coverage / total_directional_cases * 100)
            if total_directional_cases
            else None
        ),
        "neutral_prediction_pct": float(
            (predictions == 0).mean() * 100
        ),
        "samples": len(predictions),
    }


def train_forecasting_model(
    df: pd.DataFrame,
    n_estimators: int = 100,
    random_state: int = 42,
) -> dict:

    if n_estimators < 1:
        raise ValueError("n_estimators must be positive")

    features = create_features(df)

    target = df["close"].pct_change(
        fill_method=None
    ).shift(-1)

    dataset = features.copy()
    dataset["target"] = target
    dataset = dataset.dropna()

    if len(dataset) < 30:
        raise ValueError("Insufficient training samples")

    X = dataset[FEATURE_COLUMNS]
    y = dataset["target"]

    model = RandomForestRegressor(
        n_estimators=n_estimators,
        max_depth=6,
        min_samples_leaf=3,
        random_state=random_state,
        n_jobs=-1,
    )

    model.fit(X, y)

    latest_features = features[FEATURE_COLUMNS].iloc[[-1]]

    if latest_features.isna().any().any():
        raise ValueError("Latest features contain missing values")

    prediction = float(model.predict(latest_features)[0])

    return {
        "model": model,
        "prediction": {
            "next_return_pct": prediction * 100,
            "direction": (
                "up" if prediction > 0
                else "down" if prediction < 0
                else "neutral"
            ),
        },
        "training_samples": len(dataset),
        "feature_importance": {
            name: float(value)
            for name, value in zip(
                FEATURE_COLUMNS,
                model.feature_importances_,
            )
        },
    }


def evaluate_forecasting_model(
    df: pd.DataFrame,
    initial_train_size: int = 100,
    test_size: int = 20,
    step_size: int = 20,
) -> dict:

    if initial_train_size < 1:
        raise ValueError("initial_train_size must be positive")

    if test_size < 1 or step_size < 1:
        raise ValueError("test_size and step_size must be positive")

    features = create_features(df)

    target = df["close"].pct_change(
        fill_method=None
    ).shift(-1)

    dataset = features.copy()
    dataset["target"] = target
    dataset = dataset.dropna()

    if len(dataset) <= initial_train_size:
        raise ValueError("Insufficient data for validation")

    X = dataset[FEATURE_COLUMNS]
    y = dataset["target"]

    model_predictions = []
    previous_return_predictions = []
    actuals = []
    folds = []

    start = initial_train_size

    while start < len(dataset):
        end = min(start + test_size, len(dataset))

        X_train = X.iloc[:start]
        y_train = y.iloc[:start]

        X_test = X.iloc[start:end]
        y_test = y.iloc[start:end]

        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=6,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1,
        )

        model.fit(X_train, y_train)

        fold_predictions = model.predict(X_test)

        model_predictions.extend(
            fold_predictions.tolist()
        )

        # Use the latest known return as a baseline.
        previous_return_predictions.extend(
            X_test["return_1"].tolist()
        )

        actuals.extend(y_test.tolist())

        folds.append({
            "train_size": start,
            "test_size": end - start,
            "start_index": start,
            "end_index": end,
        })

        start += step_size

    actuals_array = np.asarray(actuals, dtype=float)
    model_array = np.asarray(model_predictions, dtype=float)

    previous_array = np.asarray(
        previous_return_predictions,
        dtype=float,
    )

    zero_array = np.zeros_like(actuals_array)

    return {
        "folds": folds,
        "metrics": _calculate_metrics(
            model_array,
            actuals_array,
        ),
        "predictions": model_array.tolist(),
        "actuals": actuals_array.tolist(),
        "baselines": {
            "zero_prediction": _calculate_metrics(
                zero_array,
                actuals_array,
            ),
            "previous_return": _calculate_metrics(
                previous_array,
                actuals_array,
            ),
        },
    }