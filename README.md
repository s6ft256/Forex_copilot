# Forex_copilot

Prototype: Intelligent Forex AI (fraud detection, recommendation, live feed)

This repository contains a minimal prototype showing how to wire together:

- FastAPI backend with WebSocket live feed
- Lightweight technical indicators (RSI, MACD, SMA/EMA, Bollinger, ATR)
- Prototype fraud detection (IsolationForest)
- Simple recommendation engine (rule-based) with DRL placeholder
- Unit tests for indicators

Quickstart

1. Create a Python virtual environment and install deps:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the server:

```bash
python -m backend.main
```

Server will be available at http://127.0.0.1:8000.

WebSocket live feed: ws://127.0.0.1:8000/ws/live

API endpoints:
- POST /api/recommendation  -> body: { prices: [...], user_profile: {...} }
- POST /api/fraud/score -> body: { trade_size, trades_per_min, leverage, geo_hash }

Notes & Next Steps

- Replace mock tick fetcher in `backend/utils.py` with real market feeds (OANDA/MT5/AlphaVantage).
- Persist models and audit logs to PostgreSQL; tune and train fraud models on labelled data.
- Implement and train DRL agents (e.g., PPO/DQN) on multi-year tick/candles.
- Add React + Plotly dashboard to subscribe to the WebSocket and render live charts/signals.
