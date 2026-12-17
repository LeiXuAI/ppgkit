import numpy as np


def mae(pred, ref):
    """Mean absolute error, ignoring pairs where either value is nan."""
    pred = np.asarray(pred, dtype=float)
    ref = np.asarray(ref, dtype=float)
    ok = ~(np.isnan(pred) | np.isnan(ref))
    if not ok.any():
        return float("nan")
    return float(np.mean(np.abs(pred[ok] - ref[ok])))


def bland_altman(pred, ref):
    """Return (bias, lower_limit, upper_limit) of agreement (bias +/- 1.96 SD)."""
    pred = np.asarray(pred, dtype=float)
    ref = np.asarray(ref, dtype=float)
    ok = ~(np.isnan(pred) | np.isnan(ref))
    diff = pred[ok] - ref[ok]
    bias = float(np.mean(diff))
    sd = float(np.std(diff, ddof=1)) if diff.size > 1 else float("nan")
    return bias, bias - 1.96 * sd, bias + 1.96 * sd


def bootstrap_ci(values, stat=np.mean, n_boot=2000, alpha=0.05, seed=0):
    """Percentile bootstrap confidence interval.

    For subject-independent results, pass one value per subject so the
    interval reflects between-subject variation.
    """
    values = np.asarray(values, dtype=float)
    values = values[~np.isnan(values)]
    rng = np.random.default_rng(seed)
    stats = np.array(
        [stat(rng.choice(values, size=values.size, replace=True)) for _ in range(n_boot)]
    )
    return float(np.percentile(stats, 100 * alpha / 2)), float(np.percentile(stats, 100 * (1 - alpha / 2)))
