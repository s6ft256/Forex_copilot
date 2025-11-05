"""Lightweight fraud detection using IsolationForest.

This module provides a simple anomaly scoring API for trades. In a
production system you'd persist model state, train on real historical
non-fraud and fraud-labelled data, and integrate with a secure automation
layer for locks/alerts.
"""
from __future__ import annotations

import numpy as np
from sklearn.ensemble import IsolationForest
from typing import Dict


class FraudDetector:
    def __init__(self):
        # For prototype we train on synthetic "normal" data so the model can
        # score real-looking features. Replace with historical data later.
        rng = np.random.default_rng(42)
        # features: [trade_size, trades_per_min, leverage, country_code_hash]
        normal = rng.normal(loc=[1000, 1, 5, 0], scale=[500, 0.5, 2, 1], size=(5000, 4))
        self.model = IsolationForest(contamination=0.01, random_state=42)
        self.model.fit(normal)

    def score_trade(self, trade_features: Dict[str, float]) -> Dict[str, float | bool]:
        """Return anomaly score (higher -> more like normal) and a fraud likelihood.

        trade_features should contain numeric keys: 'trade_size', 'trades_per_min', 'leverage', 'geo_hash'
        """
        vec = np.array([[
            float(trade_features.get("trade_size", 0)),
            float(trade_features.get("trades_per_min", 0)),
            float(trade_features.get("leverage", 0)),
            float(trade_features.get("geo_hash", 0)),
        ]])
        score = self.model.score_samples(vec)[0]
        # map score to likelihood 0..1 (rough): more negative => more anomalous
        likelihood = float(np.clip(( -score ) / 10.0, 0.0, 1.0))
        is_sus = likelihood > 0.5
        return {"score": float(score), "fraud_likelihood": likelihood, "suspicious": bool(is_sus)}


# single instance for app
detector = FraudDetector()
