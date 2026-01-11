# backend/services/database.py

from database import SessionLocal
from models import Keyword, UserKeyword

async def get_all_user_keywords():
    db = SessionLocal()
    try:
        keywords = (
            db.query(Keyword.keyword)
            .join(UserKeyword, Keyword.id == UserKeyword.keyword_id)
            .distinct()
            .all()
        )
        return [k[0] for k in keywords]
    finally:
        db.close()
