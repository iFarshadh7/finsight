
import numpy as np
from sklearn.base import clone
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    accuracy_score,
)


def walk_forward_validation(
    model,
    X,
    y,
    initial_train_size: int = 100,
    test_size: int = 20,
    step_size: int = 20,
) -> dict:

    if len(X) != len(y):
        raise ValueError("X and y lengths must match")

    if not X.index.equals(y.index):
        raise ValueError("X and y indexes must match")

    if not X.index.is_monotonic_increasing:
        raise ValueError("Data must be chronologically sorted")

    if X.isna().any().any() or y.isna().any():
        raise ValueError("Data contains missing values")

    if initial_train_size < 1:
        raise ValueError("initial_train_size must be positive")

    if test_size < 1 or step_size < 1:
        raise ValueError("test_size and step_size must be positive")

    if initial_train_size >= len(X):
        raise ValueError("Insufficient data")

    results = []
    predictions = []
    actuals = []

    for start in range(
        initial_train_size,
        len(X),
        step_size,
    ):
        end = min(start + test_size, len(X))

        X_train = X.iloc[:start]
        y_train = y.iloc[:start]

        X_test = X.iloc[start:end]
        y_test = y.iloc[start:end]

        current_model = clone(model)
        current_model.fit(X_train, y_train)

        predicted = np.asarray(current_model.predict(X_test))

        if not np.isfinite(predicted).all():
            raise ValueError("Model produced invalid predictions")

        predictions.extend(predicted.tolist())
        actuals.extend(y_test.tolist())

        results.append({
            "train_size": len(X_train),
            "test_size": len(X_test),
            "start_index": start,
            "end_index": end,
        })

    actuals = np.asarray(actuals)
    predictions = np.asarray(predictions)

    if len(predictions) == 0:
        raise ValueError("No validation predictions generated")

    direction_accuracy = accuracy_score(
        actuals >= 0,
        predictions >= 0,
    )

    return {
        "folds": results,
        "metrics": {
            "mae": float(mean_absolute_error(actuals, predictions)),
            "rmse": float(
                np.sqrt(mean_squared_error(actuals, predictions))
            ),
            "direction_accuracy_pct": float(
                direction_accuracy * 100
            ),
        },
        "predictions": predictions.tolist(),
        "actuals": actuals.tolist(),
    }
