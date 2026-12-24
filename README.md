# HypoLens

[![Tests](https://github.com/ariqlubis/hypolens/actions/workflows/python-package.yml/badge.svg)](https://github.com/ariqlubis/hypolens/actions/workflows/python-package.yml)

Compare two pandas DataFrames column by column. HypoLens checks each column for normality, picks a suitable two-sample test, and returns everything in one table.

```python
from hypolens import run_automated_testing

run_automated_testing(control, variant)
```

| feature | method | statistic | p_value | alpha | significant | normal |
|---|---|---:|---:|---:|---|---|
| order_value | ttest | -3.8013 | 0.0002 | 0.05 | True | True |
| session_minutes | mannwhitneyu | 15383.0 | 0.0001 | 0.05 | True | False |
| items_viewed | mannwhitneyu | 20562.0 | 0.6272 | 0.05 | False | False |

This is the output of [`example/compare_samples.py`](example/compare_samples.py), rounded. `items_viewed` was drawn from the same distribution in both groups, and the test correctly finds no difference.

## Install

```bash
pip install git+https://github.com/ariqlubis/hypolens.git
```

Needs Python 3.10 or newer. Installs pandas and SciPy.

## How a test is chosen

```mermaid
flowchart LR
    A[Column in both DataFrames] --> B[Drop missing values]
    B --> C{Shapiro-Wilk:<br/>both samples look normal?}
    C -- yes --> D[Student's t-test]
    C -- no --> E[Mann-Whitney U]
    D --> F[Result table]
    E --> F
```

Every test runs on the data as measured, with no transformation.

## Does it hold up?

The test suite compares 400 pairs of skewed samples (50 rows each) where **no real difference exists**. At `alpha = 0.05`, a sound method should raise a false alarm about 5% of the time or less.

| Version | False alarms |
|---|---:|
| 0.1.0 | 25.5% |
| 0.2.0 | 2.3% |

Version 0.1.0 applied a Box-Cox transform to each group separately before testing. Each group got its own scale, so the two were no longer comparable. Version 0.2.0 removes that step, and a regression test guards against its return.

## Structure

```text
hypolens/
  core/             result type, tester interface, use case
  infrastructure/   SciPy t-test and Mann-Whitney implementations
  utils/            normality check and the pipeline
```

To add another test, implement `TesterInterface`.

## Limits

- For two independent samples only. Paired data needs a different test.
- The t-test assumes equal variances in both groups.
- p-values are not corrected for multiple comparisons. With many columns, apply a correction such as Holm or Benjamini-Hochberg.
- Shapiro-Wilk flags tiny deviations in very large samples, so those columns will mostly get Mann-Whitney.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

[MIT](LICENSE)
