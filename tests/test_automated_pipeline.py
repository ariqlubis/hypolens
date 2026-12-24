import subprocess
import sys

import numpy as np
import pandas as pd
import pytest
from scipy.stats import mannwhitneyu, norm, ttest_ind

from hypolens import run_automated_testing


def frame(rng, draw, columns, rows=50):
    return pd.DataFrame({f"f{i}": draw(rng, rows) for i in range(columns)})


def exponential(rng, rows):
    return rng.exponential(1.0, rows)


def test_false_positive_rate_on_skewed_data_stays_near_alpha():
    # Both samples come from the same distribution, so every "significant" is a false alarm.
    rng = np.random.default_rng(0)
    result = run_automated_testing(frame(rng, exponential, 400), frame(rng, exponential, 400))
    skewed = result[~result["normal"]]
    assert len(skewed) > 300
    p_values = np.array([np.ravel(p)[0] for p in skewed["p_value"]], dtype=float)
    assert (p_values < 0.05).mean() < 0.08


def test_skewed_columns_match_scipy_mann_whitney_on_the_raw_data():
    rng = np.random.default_rng(1)
    a, b = frame(rng, exponential, 1), frame(rng, exponential, 1)
    row = run_automated_testing(a, b).iloc[0]
    expected = mannwhitneyu(a["f0"], b["f0"], alternative="two-sided")
    assert row["method"] == "mannwhitneyu"
    assert row["statistic"] == pytest.approx(expected.statistic)
    assert row["p_value"] == pytest.approx(expected.pvalue)


def test_normal_columns_match_scipy_t_test():
    quantiles = norm.ppf(np.linspace(0.01, 0.99, 60))
    a, b = pd.DataFrame({"x": quantiles}), pd.DataFrame({"x": quantiles + 1.5})
    row = run_automated_testing(a, b).iloc[0]
    expected = ttest_ind(a["x"], b["x"])
    assert row["method"] == "ttest"
    assert row["p_value"] == pytest.approx(expected.pvalue)
    assert row["significant"]


def test_values_are_scalars():
    rng = np.random.default_rng(2)
    row = run_automated_testing(frame(rng, exponential, 1), frame(rng, exponential, 1)).iloc[0]
    assert np.isscalar(row["statistic"]) and np.isscalar(row["p_value"])


def test_negative_values_are_accepted():
    rng = np.random.default_rng(3)
    a = frame(rng, lambda r, n: r.exponential(1.0, n) - 5, 1)
    b = frame(rng, lambda r, n: r.exponential(1.0, n) - 5, 1)
    assert run_automated_testing(a, b).iloc[0]["method"] == "mannwhitneyu"


def test_missing_values_are_dropped():
    rng = np.random.default_rng(4)
    a, b = frame(rng, exponential, 1), frame(rng, exponential, 1)
    with_gaps = pd.concat([a, pd.DataFrame({"f0": [np.nan, np.nan]})], ignore_index=True)
    pd.testing.assert_frame_equal(run_automated_testing(with_gaps, b), run_automated_testing(a, b))


def test_only_shared_columns_are_tested():
    rng = np.random.default_rng(5)
    a = frame(rng, exponential, 2)
    b = frame(rng, exponential, 1).assign(other=1.0)
    assert list(run_automated_testing(a, b)["feature"]) == ["f0"]


def test_alpha_is_used():
    rng = np.random.default_rng(6)
    a, b = frame(rng, exponential, 20), frame(rng, exponential, 20)
    result = run_automated_testing(a, b, alpha=0.5)
    assert (result["significant"] == (result["p_value"] < 0.5)).all()


def test_every_module_is_packaged():
    code = "from setuptools import find_packages; print(*find_packages(include=['hypolens*']))"
    packages = subprocess.check_output([sys.executable, "-c", code], text=True).split()
    assert {"hypolens", "hypolens.core.use_cases", "hypolens.infrastructure.tests",
            "hypolens.utils"} <= set(packages)
