from __future__ import annotations

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
import datetime

Base = declarative_base()


class UserProfile(Base):
    __tablename__ = "user_profiles"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    risk_tolerance = Column(String, default="medium")
    capital = Column(Float, default=10000.0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class TradeAudit(Base):
    __tablename__ = "trade_audits"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    trade = Column(JSON)
    fraud_score = Column(Float)
    suspicious = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
