import pandas as pd

from hypolens.core.entities.result import Result
from hypolens.core.interfaces.tester_interface import TesterInterface


class HypothesisTesting:
    """Runs whichever test it is given, always on the data as it was measured."""

    def __init__(self, tester: TesterInterface):
        self.tester = tester

    def test(self, data1: pd.Series, data2: pd.Series, alpha: float = 0.05) -> Result:
        return self.tester.test(data1, data2, alpha)
