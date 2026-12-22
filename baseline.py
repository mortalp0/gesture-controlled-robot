"""Compare two classifiers on the same stratified subset."""
import numpy as np
from verify import LABELS, load_data, predict


def split(y):
    rng = np.random.default_rng(42)
    test = np.zeros(y.size, dtype=bool)
    for i in range(5):
        indices = np.flatnonzero(y == i)
        test[rng.permutation(indices)[:round(indices.size * .2)]] = True
    return ~test, test


def fit(x, y, train):
    center, scale = x[train].mean(0), x[train].std(0)
    z = (x - center) / scale
    means = np.array([z[train & (y == i)].mean(0) for i in range(5)])
    return center, scale, means


def compare():
    x, y = load_data()
    train, test = split(y)
    center, scale, means = fit(x, y, train)
    z = (x - center) / scale
    distances = np.linalg.norm(z[test, None, :] - means, axis=2)
    return y[test], predict(x[test]), distances.argmin(axis=1)


if __name__ == "__main__":
    actual, historical, baseline = compare()
    for name, predicted in [("Red histórica", historical), ("Centroides", baseline)]:
        print(name, f"{(actual == predicted).sum()}/{len(actual)}")
        for i, label in enumerate(LABELS):
            print(label, np.bincount(predicted[actual == i], minlength=5))
