import numpy as np
import pandas as pd

from hypolens import run_automated_testing

rng = np.random.default_rng(42)
control = pd.DataFrame({
    "order_value": rng.normal(50, 10, 200),       # normal
    "session_minutes": rng.exponential(5, 200),   # skewed
    "items_viewed": rng.exponential(8, 200),      # skewed, same in both groups
})
variant = pd.DataFrame({
    "order_value": rng.normal(54, 10, 200),
    "session_minutes": rng.exponential(8, 200),
    "items_viewed": rng.exponential(8, 200),
})

print(run_automated_testing(control, variant).round(4).to_string(index=False))
