from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from typing import List

from .streamer import streamer
from .data_sources import get_tick
from .utils import fetch_mock_tick
from .recommendation import recommend

router = APIRouter()

templates = Jinja2Templates(directory="backend/templates")


def normalize_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if "/" in s:
        return s
    if len(s) >= 6:
        return f"{s[:3]}/{s[3:6]}"
    return s


def get_prices_for_pair(pair: str) -> List[float]:
    # streamer.histories keys use the same pair strings (e.g., "EUR/USD")
    hist = streamer.histories.get(pair)
    if hist and len(hist) > 0:
        prices = list(hist)
        # ensure at least 2 points for indicator computations
        if len(prices) == 1:
            prices = [prices[0], prices[0]]
        return prices
    # fallback to data_sources or mock tick
    try:
        tick = get_tick(pair)
    except Exception:
        tick = fetch_mock_tick(pair)
    p = tick.get("price")
    if p is None:
        return []
    # ensure at least 2 values for indicators
    return [p, p]


@router.get("/ui")
async def ui_index(request: Request):
    """Render a tiny UI to fetch quotes and recommendations."""
    return templates.TemplateResponse("index.html", {"request": request})


@router.get("/api/ui/quote")
async def api_quote(symbol: str = "EURUSD"):
    pair = normalize_symbol(symbol)
    prices = get_prices_for_pair(pair)
    return JSONResponse(content={"pair": pair, "prices": prices})


@router.get("/api/ui/recommendation")
async def api_ui_recommend(symbol: str = "EURUSD", risk: str = "medium"):
    pair = normalize_symbol(symbol)
    prices = get_prices_for_pair(pair)
    user_profile = {"risk_tolerance": risk, "capital": 10000.0}
    rec = recommend(prices, user_profile)
    return JSONResponse(content={"pair": pair, "recommendation": rec})
