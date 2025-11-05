"""Background streamer: maintains per-pair history, computes signals and broadcasts via WebSocket."""
from __future__ import annotations

import asyncio
from collections import deque, defaultdict
from typing import Dict
from .data_sources import get_tick
from .ws import manager
from .indicators import latest_signals


class Streamer:
    def __init__(self, pairs: list[str] = None, max_history: int = 500):
        self.pairs = pairs or ["EUR/USD"]
        self.max_history = max_history
        self.histories: Dict[str, deque[float]] = defaultdict(lambda: deque(maxlen=self.max_history))
        self._task = None
        self._running = False

    async def _loop(self):
        self._running = True
        try:
            while self._running:
                for pair in self.pairs:
                    tick = get_tick(pair)
                    price = tick.get("price")
                    if price is not None:
                        self.histories[pair].append(price)
                    prices = list(self.histories[pair])
                    signals = latest_signals(prices)
                    payload = {"pair": pair, "tick": tick, "signals": signals}
                    await manager.broadcast(payload)
                    # small sleep between pairs to avoid tight loop
                    await asyncio.sleep(0.2)
                await asyncio.sleep(0.8)
        finally:
            self._running = False

    def start(self, loop: asyncio.AbstractEventLoop | None = None):
        if self._task is not None:
            return
        loop = loop or asyncio.get_event_loop()
        self._task = loop.create_task(self._loop())

    async def stop(self):
        self._running = False
        if self._task:
            await asyncio.wait_for(self._task, timeout=5.0)
            self._task = None


streamer = Streamer()
