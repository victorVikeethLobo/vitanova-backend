from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime
import json

from database import SessionLocal, engine
from models import Base, UserBaseline, RiskHistory

# -------------------------------------------------
# DB setup
# -------------------------------------------------
Base.metadata.create_all(bind=engine)

# -------------------------------------------------
# Load population baseline
# -------------------------------------------------
with open("population_baseline.json") as f:
    POPULATION_BASELINE = json.load(f)

app = FastAPI(title="VitaNova Backend")

MIN_UPLOADS_FOR_PERSONAL_BASELINE = 5

# -------------------------------------------------
# Dependency
# -------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------------------------------------
# Request model
# -------------------------------------------------
class BehaviourData(BaseModel):
    user_id: str
    typing_speed: float
    screen_time: float
    steps: float
    sleep_hours: float

# -------------------------------------------------
# Risk Engine (Explainable Z-score)
# -------------------------------------------------
def calculate_risk(features: dict, baseline: dict) -> int:
    z_sum = 0.0

    for k, v in features.items():
        mean = baseline[k]["mean"]
        std = baseline[k]["std"] or 1.0
        z = abs(v - mean) / std
        z_sum += z

    return min(int(z_sum * 10), 100)

# -------------------------------------------------
# Recommendations Engine
# -------------------------------------------------
def generate_recommendations(risk_level: str, features: dict):
    recs = []

    if risk_level == "Low":
        recs.append("Maintain your current routine.")
        recs.append("Keep consistent sleep and activity patterns.")

    elif risk_level == "Medium":
        if features["screen_time"] > POPULATION_BASELINE["screen_time"]["mean"]:
            recs.append("Reduce screen time, especially before sleep.")
        if features["sleep_hours"] < POPULATION_BASELINE["sleep_hours"]["mean"]:
            recs.append("Aim for at least 7 hours of sleep.")
        recs.append("Take short breaks during the day.")

    else:  # High
        recs.append("Your behaviour shows significant deviation.")
        recs.append("Prioritise rest and reduce cognitive load.")
        recs.append("Reach out to someone you trust.")
        recs.append("Consider professional support if this persists.")

    return recs

# -------------------------------------------------
# Health check
# -------------------------------------------------
@app.get("/")
def root():
    return {
        "status": "VitaNova backend running",
        "timestamp": datetime.utcnow()
    }

# -------------------------------------------------
# Upload endpoint
# -------------------------------------------------
@app.post("/upload")
def upload(data: BehaviourData, db: Session = Depends(get_db)):

    user = db.query(UserBaseline).filter_by(user_id=data.user_id).first()

    if not user:
        user = UserBaseline(
            user_id=data.user_id,
            uploads=1,
            typing_speed=data.typing_speed,
            screen_time=data.screen_time,
            steps=data.steps,
            sleep_hours=data.sleep_hours
        )
        db.add(user)
    else:
        user.uploads += 1
        user.typing_speed = (user.typing_speed + data.typing_speed) / 2
        user.screen_time = (user.screen_time + data.screen_time) / 2
        user.steps = (user.steps + data.steps) / 2
        user.sleep_hours = (user.sleep_hours + data.sleep_hours) / 2

    db.commit()

    return {
        "message": "Data stored successfully",
        "uploads_collected": user.uploads
    }

# -------------------------------------------------
# Risk Score endpoint
# -------------------------------------------------
@app.get("/risk-score/{user_id}")
def risk_score(user_id: str, db: Session = Depends(get_db)):

    user = db.query(UserBaseline).filter_by(user_id=user_id).first()

    if not user:
        return {
            "error": "User not found",
            "message": "Upload data first"
        }

    features = {
        "typing_speed": user.typing_speed,
        "screen_time": user.screen_time,
        "steps": user.steps,
        "sleep_hours": user.sleep_hours
    }

    if user.uploads < MIN_UPLOADS_FOR_PERSONAL_BASELINE:
        baseline = POPULATION_BASELINE
        baseline_used = "population"
        baseline_ready = False
    else:
        baseline = {
            k: {
                "mean": getattr(user, k),
                "std": POPULATION_BASELINE[k]["std"]
            } for k in POPULATION_BASELINE
        }
        baseline_used = "personal"
        baseline_ready = True

    score = calculate_risk(features, baseline)

    if score < 30:
        level = "Low"
    elif score < 70:
        level = "Medium"
    else:
        level = "High"

    recommendations = generate_recommendations(level, features)

    db.add(RiskHistory(
        user_id=user_id,
        risk_score=score,
        risk_level=level,
        baseline_used=baseline_used,
        created_at=datetime.utcnow()
    ))
    db.commit()

    return {
        "user_id": user_id,
        "risk_score": score,
        "risk_level": level,
        "baseline_used": baseline_used,
        "baseline_ready": baseline_ready,
        "uploads_collected": user.uploads,
        "recommendations": recommendations
    }
