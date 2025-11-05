from __future__ import annotations

import time
import random
from typing import Dict
from .config import settings


def fetch_mock_tick(pair: str = "EUR/USD") -> Dict:
    """Return a mock tick/candle for development and testing.

In production, replace with real API fetcher (OANDA/MT5/AlphaVantage).
"""
    now = int(time.time())
    mid = 1.10 + random.uniform(-0.01, 0.01)
    spread = random.uniform(0.00005, 0.0005)
    return {
        "pair": pair,
        "timestamp": now,
        "bid": mid - spread / 2,
        "ask": mid + spread / 2,
        "price": mid,
        "volume": random.randint(1, 1000),
        "spread": spread,
    }
