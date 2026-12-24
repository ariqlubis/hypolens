import pandas as pd

from hypolens.core.use_cases.hypothesis_testing import HypothesisTesting
from hypolens.infrastructure.tests.non_parametric_tester import NonParametricTester
from hypolens.infrastructure.tests.scipy_parametric_tester import ScipyParametricTester
from hypolens.utils.normality_check import check_normality


def run_automated_testing(
    data1: pd.DataFrame, data2: pd.DataFrame, alpha: float = 0.05
) -> pd.DataFrame:
    """Compare every column that two independent samples share.

    A column that looks normal in both samples gets Student's t-test. Any other column gets the
    Mann-Whitney U test. Missing values are dropped per column.
    """
    results = []

    for feature in data1.columns:
        if feature not in data2.columns:
            continue

        d1, d2 = data1[feature].dropna(), data2[feature].dropna()

        normality1 = check_normality(d1.to_frame())
        normality2 = check_normality(d2.to_frame())
        is_normal = bool(normality1[feature]["normal"] and normality2[feature]["normal"])

        tester = ScipyParametricTester() if is_normal else NonParametricTester()
        result = HypothesisTesting(tester).test(d1, d2, alpha)

        results.append({
            "feature": feature,
            "method": result.method,
            "statistic": float(result.statistic),
            "p_value": float(result.p_value),
            "alpha": result.alpha,
            "significant": bool(result.significant),
            "normal": is_normal
        })

    return pd.DataFrame(results)
