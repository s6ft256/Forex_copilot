import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .ws import manager
from .utils import fetch_mock_tick
from .indicators import latest_signals
from .recommendation import recommend, drl_placeholder_state
from .fraud import detector
from .streamer import streamer
from .notify import send_telegram
from .schemas import RecommendationRequest, FraudRequest
from .ui import router as ui_router

app = FastAPI(title="Forex Copilot (prototype)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# include simple UI router (templates + small JSON API)
app.include_router(ui_router)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.websocket("/ws/live")
async def websocket_live(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            data = fetch_mock_tick()
            # In-memory price history (naive) - in real app keep per-pair state
            if not hasattr(websocket_live, "history"):
                websocket_live.history = []
            websocket_live.history.append(data["price"])
            if len(websocket_live.history) > 500:
                websocket_live.history = websocket_live.history[-500:]

            signals = latest_signals(websocket_live.history)
            payload = {"tick": data, "signals": signals}
            await manager.broadcast(payload)
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        manager.disconnect(ws)


@app.on_event("startup")
async def startup_event():
    # start background streamer (uses AlphaVantage if configured, else mock)
    try:
        streamer.start()
    except Exception:
        # don't crash startup; streamer is best-effort
        pass


@app.on_event("shutdown")
async def shutdown_event():
    try:
        await streamer.stop()
    except Exception:
        pass


@app.post("/api/notify/telegram")
async def api_notify_telegram(payload: dict):
    text = payload.get("text", "test message from Forex Copilot")
    out = send_telegram(text)
    return JSONResponse(content=out)


@app.post("/api/recommendation")
async def api_recommend(req: RecommendationRequest):
    rec = recommend(req.prices, req.user_profile)
    return JSONResponse(content=rec)


@app.post("/api/fraud/score")
async def api_fraud(req: FraudRequest):
    out = detector.score_trade(req.dict())
    # In production, persist audit to DB and possibly trigger automation
    return JSONResponse(content=out)


@app.get("/api/drl/status")
async def drl_status():
    return drl_placeholder_state()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
