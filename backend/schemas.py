from pydantic import BaseModel
from typing import Optional, Any, Dict


class UserProfileIn(BaseModel):
    username: str
    risk_tolerance: Optional[str] = "medium"
    capital: Optional[float] = 10000.0


class RecommendationRequest(BaseModel):
    prices: list[float]
    user_profile: Dict[str, Any]


class FraudRequest(BaseModel):
    trade_size: float
    trades_per_min: float
    leverage: float
    geo_hash: float
