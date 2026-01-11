from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Match, Tender, User
from dependencies import get_current_user


router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("")
def get_user_matches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Lista os matches do usuário com paginação"""
    matches_query = (
        db.query(Match, Tender)
        .join(Tender, Match.tender_id == Tender.id)
        .filter(Match.user_id == current_user.id)
        .order_by(Match.created_at.desc())
    )
    
    total = matches_query.count()
    matches = matches_query.offset(offset).limit(limit).all()
    
    data = []
    for (match, tender) in matches:
        data.append({
            "match_id": match.id,
            "keyword": match.keyword,
            "notified": match.notified,
            "tender": {
                "id": tender.id,
                "title": tender.title,
                "link": tender.link,
                "date_posted": str(tender.date_posted) if tender.date_posted else None,
                "origin": tender.origin,
                "objeto": tender.objeto,
                "orgao": tender.orgao,
                "modalidade": tender.modalidade
            }
        })
    
    return {
        "matches": data,
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": (offset + limit) < total
    }
