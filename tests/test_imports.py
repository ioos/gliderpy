"""Test importing gliderpy without the optional plotting dependencies."""

import subprocess
import sys

SCRIPT = """
import sys
import warnings

for name in ("matplotlib", "cartopy", "gsw"):
    sys.modules[name] = None  # Simulate a missing package.

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    import gliderpy

assert not [w for w in caught if "gliderpy" in str(w.message)]

import pandas as pd

try:
    pd.DataFrame().plot_ts()
except ModuleNotFoundError as err:
    assert "gliderpy[plotting]" in str(err)
else:
    raise AssertionError("expected ModuleNotFoundError")
"""


def test_import_without_plotting_dependencies():
    """Import is silent and plotting fails with an install hint."""
    subprocess.run([sys.executable, "-c", SCRIPT], check=True)  # noqa: S603
