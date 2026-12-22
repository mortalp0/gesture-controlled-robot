"""Replay the embedded classifier against the five recorded gestures."""
import json
from pathlib import Path
import re

import numpy as np

ROOT = Path(__file__).resolve().parent
LABELS = ("Adelante", "Atrás", "Derecha", "Izquierda", "Detener")


def load_data():
    data = ROOT / "data"
    groups = [np.load(data / f"P{i}.npy") for i in range(1, 6)]
    x = np.load(data / "P.npy")
    y = np.load(data / "T.npy")
    np.testing.assert_equal(x.shape, (574, 3))
    np.testing.assert_equal(y.shape, (574, 1))
    np.testing.assert_equal([len(g) for g in groups], [139, 122, 138, 85, 90])
    np.testing.assert_array_equal(x, np.concatenate(groups))
    np.testing.assert_array_equal(y[:, 0], np.repeat(np.arange(5), list(map(len, groups))))
    if not np.isfinite(x).all():
        raise ValueError("Non-finite accelerometer data")
    return x, y.ravel().astype(int)


def predict(x):
    header = (ROOT / "firmware/transmitter/model.h").read_text(encoding="utf8")

    def get(name):
        match = re.search(r"double\s+" + name + r"(?:\[\d+\])+\s*=\s*([^;]+);", header)
        values = match.group(1).replace("{", "[").replace("}", "]")
        return np.array(json.loads(values))

    scaled = (x - get("mean")) / get("dstd")
    hidden = np.maximum(0, scaled @ get("W1").T + get("b1"))
    # Softmax preserves the order of logits.
    return np.argmax(hidden @ get("W2").T + get("b2"), axis=1)


def replay():
    x, y = load_data()
    matrix = np.zeros((5, 5), dtype=int)
    np.add.at(matrix, (y, predict(x)), 1)
    return matrix


if __name__ == "__main__":
    matrix = replay()
    print("Filas reales y columnas predichas en orden de comando 1 a 5")
    for label, row in zip(LABELS, matrix):
        print(f"{label:12}", *[f"{n:4}" for n in row])
    print(f"Coincidencias históricas {matrix.trace()}/{matrix.sum()} ({matrix.trace()/matrix.sum():.2%})")
