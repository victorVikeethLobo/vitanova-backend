from sqlalchemy.orm import Session
from models import UserBaseline

def get_user(db: Session, user_id: str):
    return db.query(UserBaseline).filter(UserBaseline.user_id == user_id).first()

def create_or_update_user(db: Session, user_id: str, features: dict):
    user = get_user(db, user_id)

    if not user:
        user = UserBaseline(
            user_id=user_id,
            **features,
            uploads=1
        )
        db.add(user)
    else:
        # Incremental average (VERY important to explain to judges)
        n = user.uploads
        for k, v in features.items():
            old = getattr(user, k)
            setattr(user, k, (old * n + v) / (n + 1))

        user.uploads += 1

    db.commit()
    db.refresh(user)
    return user
