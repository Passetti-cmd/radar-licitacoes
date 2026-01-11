"""
Rotas para funcionalidades de IA (Score de Aderência)
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from dependencies import get_current_user
from models import User, Tender, TenderScore
from services.ai.adherence_score import AdherenceCalculator

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/score/{tender_id}")
def get_tender_score(
    tender_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calcula ou retorna score de aderência para uma licitação
    """
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    if not tender:
        raise HTTPException(status_code=404, detail="Licitação não encontrada")
    
    # Verifica se já existe score
    existing_score = (
        db.query(TenderScore)
        .filter(
            TenderScore.tender_id == tender_id,
            TenderScore.user_id == current_user.id
        )
        .first()
    )
    
    if existing_score:
        import json
        factors = json.loads(existing_score.factors) if existing_score.factors else {}
        return {
            "score": float(existing_score.score),
            "explanation": existing_score.explanation,
            "factors": factors,
            "cached": True
        }
    
    # Calcula novo score
    calculator = AdherenceCalculator(db)
    result = calculator.calculate_score(current_user, tender)
    
    # Salva no banco
    calculator.save_score(current_user, tender)
    
    return {
        "score": result["score"],
        "explanation": result["explanation"],
        "factors": result["factors"],
        "cached": False
    }

@router.post("/score/batch")
def calculate_scores_batch(
    tender_ids: list[int],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calcula scores para múltiplas licitações de uma vez
    """
    calculator = AdherenceCalculator(db)
    results = []
    
    for tender_id in tender_ids:
        tender = db.query(Tender).filter(Tender.id == tender_id).first()
        if not tender:
            continue
        
        result = calculator.calculate_score(current_user, tender)
        calculator.save_score(current_user, tender)
        
        results.append({
            "tender_id": tender_id,
            "score": result["score"],
            "explanation": result["explanation"]
        })
    
    return {"scores": results}

