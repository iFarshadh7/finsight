import numpy as np
import pandas as pd
import pytest

from sklearn.linear_model import LinearRegression

from app.analytics.validation import walk_forward_validation


def test_walk_forward_validation():
    X = pd.DataFrame({"x": np.arange(100)})
    y = pd.Series(np.arange(100) * 2)

    result = walk_forward_validation(
        LinearRegression(),
        X,
        y,
        initial_train_size=50,
        test_size=10,
        step_size=10,
    )

    assert len(result["folds"]) == 5
    assert result["metrics"]["mae"] < 1e-8
    assert result["metrics"]["rmse"] < 1e-8


def test_invalid_initial_train_size():
    X = pd.DataFrame({"x": range(10)})
    y = pd.Series(range(10))

    with pytest.raises(ValueError):
        walk_forward_validation(
            LinearRegression(),
            X,
            y,
            initial_train_size=10,
        )


def test_mismatched_data():
    X = pd.DataFrame({"x": range(10)})
    y = pd.Series(range(9))

    with pytest.raises(ValueError):
        walk_forward_validation(LinearRegression(), X, y)