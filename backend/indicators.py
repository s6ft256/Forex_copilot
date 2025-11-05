"""Technical indicator implementations (lightweight).

Uses pandas and numpy for vector math. These implementations are minimal
and intended for the prototype. They accept Python lists or numpy arrays.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from typing import Tuple


def sma(values, window: int) -> np.ndarray:
    s = pd.Series(values).astype(float)
    return s.rolling(window=window, min_periods=1).mean().to_numpy()


def ema(values, window: int) -> np.ndarray:
    s = pd.Series(values).astype(float)
    return s.ewm(span=window, adjust=False).mean().to_numpy()


def rsi(values, window: int = 14) -> np.ndarray:
    s = pd.Series(values).astype(float)
    delta = s.diff()
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    ma_up = up.ewm(alpha=1 / window, adjust=False).mean()
    ma_down = down.ewm(alpha=1 / window, adjust=False).mean()
    rs = ma_up / (ma_down.replace(0, np.nan))
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50).to_numpy()


def macd(values, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    s = pd.Series(values).astype(float)
    ema_fast = s.ewm(span=fast, adjust=False).mean()
    ema_slow = s.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    hist = macd_line - signal_line
    return macd_line.to_numpy(), signal_line.to_numpy(), hist.to_numpy()


def bollinger_bands(values, window: int = 20, num_std: float = 2.0) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    s = pd.Series(values).astype(float)
    ma = s.rolling(window=window, min_periods=1).mean()
    sd = s.rolling(window=window, min_periods=1).std().fillna(0)
    upper = ma + (sd * num_std)
    lower = ma - (sd * num_std)
    return ma.to_numpy(), upper.to_numpy(), lower.to_numpy()


def atr(highs, lows, closes, window: int = 14) -> np.ndarray:
    h = pd.Series(highs).astype(float)
    l = pd.Series(lows).astype(float)
    c = pd.Series(closes).astype(float)
    prev_close = c.shift(1)
    tr1 = h - l
    tr2 = (h - prev_close).abs()
    tr3 = (l - prev_close).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=window, min_periods=1).mean()
    return atr.to_numpy()


def latest_signals(prices: list[float]) -> dict:
    """Return a quick summary signals for the latest bar(s) using defaults."""
    if len(prices) < 2:
        return {"signal": "hold", "reason": "insufficient data"}
    r = rsi(prices)[-1]
    macd_line, signal_line, hist = macd(prices)
    macd_val = macd_line[-1]
    sig_val = signal_line[-1]
    ema_short = ema(prices, 12)[-1]
    ema_long = ema(prices, 26)[-1]

    # Simple rule-based
    if r < 30 and macd_val > sig_val and ema_short > ema_long:
        return {"signal": "buy", "rsi": float(r), "macd_hist": float(hist[-1])}
    if r > 70 and macd_val < sig_val and ema_short < ema_long:
        return {"signal": "sell", "rsi": float(r), "macd_hist": float(hist[-1])}
    return {"signal": "hold", "rsi": float(r), "macd_hist": float(hist[-1])}
