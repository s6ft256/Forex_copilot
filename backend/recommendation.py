"""Recommendation engine: lightweight rule-based + placeholder for DRL model.

This module demonstrates how to combine technical indicators with a user
profile to create buy/sell/hold recommendations and confidence levels.
"""
from __future__ import annotations

from .indicators import latest_signals
from typing import Dict


def recommend(price_history: list[float], user_profile: Dict) -> Dict:
    """Return recommendation and explanation.

    user_profile keys used: risk_tolerance ('low'|'medium'|'high'), capital
    """
    signals = latest_signals(price_history)
    base = signals.get("signal", "hold")

    # Map risk tolerance to sensitivity
    risk = user_profile.get("risk_tolerance", "medium")
    if base == "buy":
        if risk == "low":
            action = "buy_small"
            conf = 0.6
        elif risk == "medium":
            action = "buy"
            conf = 0.78
        else:
            action = "buy_aggressive"
            conf = 0.88
    elif base == "sell":
        if risk == "low":
            action = "sell_partial"
            conf = 0.7
        else:
            action = "sell"
            conf = 0.85
    else:
        action = "hold"
        conf = 0.5

    explanation = f"Rule-based signal {base}. RSI={signals.get('rsi'):.2f}, macd_hist={signals.get('macd_hist'):.5f}"
    return {"action": action, "confidence": conf, "explanation": explanation, "raw_signals": signals}


def drl_placeholder_state():
    """Placeholder where a DRL agent could be integrated later.

    In a full implementation you'd load a trained PPO/DQN model (e.g., stable-baselines3)
    and call its policy to get actions and confidence scores.
    """
    return {"status": "not implemented", "note": "DRL module placeholder. Train model with multi-year history and integrate here."}
