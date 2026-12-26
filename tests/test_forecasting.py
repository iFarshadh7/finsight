
import numpy as np
import pandas as pd
import pytest

from app.analytics.forecasting import (
    create_features,
    train_forecasting_model,
    FEATURE_COLUMNS,
)


@pytest.fixture
def sample_data():
    np.random.seed(42)

    returns = np.random.normal(0.001, 0.02, 200)
    prices = 100 * np.cumprod(1 + returns)

    return pd.DataFrame({
        "close": prices,
        "volume": np.random.uniform(1000, 5000, 200),
    })


def test_create_features(sample_data):
    features = create_features(sample_data)

    assert list(features.columns) == FEATURE_COLUMNS
    assert len(features) == len(sample_data)
    assert features.notna().any().all()


def test_train_forecasting_model(sample_data):
    result = train_forecasting_model(sample_data)

    assert result["model"] is not None
    assert result["training_samples"] > 0
    assert "next_return_pct" in result["prediction"]
    assert result["prediction"]["direction"] in {
        "up", "down", "neutral"
    }


def test_feature_importance(sample_data):
    result = train_forecasting_model(sample_data)

    importance = result["feature_importance"]

    assert set(importance) == set(FEATURE_COLUMNS)
    assert abs(sum(importance.values()) - 1.0) < 1e-6


def test_invalid_market_data():
    df = pd.DataFrame({
        "close": [100] * 40,
        "volume": [1000] * 39 + [-1],
    })

    with pytest.raises(ValueError):
        create_features(df)


def test_insufficient_data():
    df = pd.DataFrame({
        "close": range(1, 20),
        "volume": [1000] * 19,
    })

    with pytest.raises(ValueError):
        create_features(df)
