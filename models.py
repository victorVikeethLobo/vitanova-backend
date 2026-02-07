from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from database import Base

class UserBaseline(Base):
    __tablename__ = "user_baselines"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, unique=True, index=True)
    uploads = Column(Integer, default=0)

    typing_speed = Column(Float)
    screen_time = Column(Float)
    steps = Column(Float)
    sleep_hours = Column(Float)


class RiskHistory(Base):
    __tablename__ = "risk_history"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, index=True)
    risk_score = Column(Integer)
    risk_level = Column(String)
    baseline_used = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
