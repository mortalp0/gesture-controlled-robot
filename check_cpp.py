"""Run the compiled classifier against all accelerometer rows."""
from pathlib import Path
import subprocess
import sys

import numpy as np

from baseline import fit, split
from verify import load_data


def check(executable):
    x, y = load_data()
    train, test = split(y)
    center, scale, means = fit(x, y, train)
    z = (x - center) / scale
    expected = np.linalg.norm(z[:, None, :] - means, axis=2).argmin(axis=1)
    samples = "".join("%.9g %.9g %.9g\n" % tuple(row) for row in x)
    result = subprocess.run([str(Path(executable).resolve())], input=samples,
                            text=True, capture_output=True, check=True)
    commands = np.array(result.stdout.split(), dtype=int)
    np.testing.assert_array_equal(commands, expected + 1)
    print(f"C++ / NumPy: {len(commands)} identical commands")
    print(f"Test: {(commands[test] == y[test] + 1).sum()}/{test.sum()}")
    stop = test & (y == 4)
    print(f"Stop: {(commands[stop] == 5).sum()}/{stop.sum()}")


if __name__ == "__main__":
    check(sys.argv[1])
