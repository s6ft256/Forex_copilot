import sys
import os
import numpy as np

# Ensure repo root on path for test discovery when running from workspace
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from backend.indicators import sma, ema, rsi, macd


def test_sma_simple():
    vals = [1, 2, 3, 4, 5]
    out = sma(vals, window=3)
    assert len(out) == len(vals)
    assert round(out[-1], 6) == round((3 + 4 + 5) / 3, 6)


def test_rsi_range():
    vals = [1, 2, 3, 2, 1, 2, 3, 4, 3, 2]
    out = rsi(vals)
    assert len(out) == len(vals)
    assert all(0 <= x <= 100 for x in out)


def test_macd_shape():
    vals = np.linspace(1.0, 2.0, 50).tolist()
    macd_line, sig, hist = macd(vals)
    assert len(macd_line) == len(vals)
    assert len(sig) == len(vals)
    assert len(hist) == len(vals)
