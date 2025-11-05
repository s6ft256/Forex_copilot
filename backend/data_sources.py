"""Market data connectors (Alpha Vantage + mock fallback)."""
from __future__ import annotations

import time
import httpx
from typing import Dict, Optional
from .config import settings
from .utils import fetch_mock_tick


class AlphaVantageClient:
    BASE = "https://www.alphavantage.co/query"

    def __init__(self, api_key: Optional[str] = None, client: Optional[httpx.Client] = None):
        self.api_key = api_key or settings.ALPHA_VANTAGE_KEY
        self.client = client or httpx.Client(timeout=10.0)

    def parse_pair(self, pair: str) -> (str, str):
        a, b = pair.replace('/', ' ').split()
        return a.upper(), b.upper()

    def get_rate(self, pair: str) -> Dict:
        """Return a tick-like dict for the currency pair.

        If no API key found, raises ValueError so caller can fallback to mock.
        """
        if not self.api_key:
            raise ValueError("Alpha Vantage API key not configured")
        from_symbol, to_symbol = self.parse_pair(pair)
        params = {
            "function": "CURRENCY_EXCHANGE_RATE",
            "from_currency": from_symbol,
            "to_currency": to_symbol,
            "apikey": self.api_key,
        }
        r = self.client.get(self.BASE, params=params)
        r.raise_for_status()
        data = r.json()
        key = "Realtime Currency Exchange Rate"
        if key not in data:
            raise RuntimeError(f"Unexpected response from AlphaVantage: {data}")
        info = data[key]
        price = float(info.get("5. Exchange Rate", 0))
        ts = int(time.time())
        return {
            "pair": pair,
            "timestamp": ts,
            "bid": price,
            "ask": price,
            "price": price,
            "volume": None,
            "spread": 0.0,
        }


def get_tick(pair: str = "EUR/USD") -> Dict:
    """Unified tick fetcher: try Alpha Vantage, else fallback to mock."""
    client = AlphaVantageClient()
    try:
        return client.get_rate(pair)
    except Exception:
        return fetch_mock_tick(pair)
