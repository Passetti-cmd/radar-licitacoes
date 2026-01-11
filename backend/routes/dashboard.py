"""
Rotas para Dashboard Avançado com métricas e funil
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
from typing import Optional
from database import SessionLocal
from dependencies import get_current_user
from models import (
    User, Tender, Match, UserTenderAction, TenderScore,
    Proposal, Notification
)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/stats")
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    days: int = Query(30, ge=1, le=365)
):
    """
    Retorna estatísticas do dashboard:
    - Licitações do mês
    - Alta aderência
    - Categorias mais comuns
    - Estados com mais oportunidades
    - Funil (encontrada → analisada → enviada → vencida)
    """
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Total de licitações encontradas
    total_tenders = (
        db.query(func.count(Match.id))
        .join(Tender)
        .filter(
            Match.user_id == current_user.id,
            Match.created_at >= start_date
        )
        .scalar() or 0
    )
    
    # Licitações com alta aderência (score >= 70)
    high_adherence = (
        db.query(func.count(TenderScore.id))
        .filter(
            TenderScore.user_id == current_user.id,
            TenderScore.score >= 70,
            TenderScore.created_at >= start_date
        )
        .scalar() or 0
    )
    
    # Categorias mais comuns (baseado em modalidade)
    top_modalities = (
        db.query(
            Tender.modalidade,
            func.count(Match.id).label("count")
        )
        .join(Match, Tender.id == Match.tender_id)
        .filter(
            Match.user_id == current_user.id,
            Match.created_at >= start_date,
            Tender.modalidade.isnot(None)
        )
        .group_by(Tender.modalidade)
        .order_by(func.count(Match.id).desc())
        .limit(5)
        .all()
    )
    
    # Estados com mais oportunidades
    top_states = (
        db.query(
            Tender.estado,
            func.count(Match.id).label("count")
        )
        .join(Match, Tender.id == Match.tender_id)
        .filter(
            Match.user_id == current_user.id,
            Match.created_at >= start_date,
            Tender.estado.isnot(None)
        )
        .group_by(Tender.estado)
        .order_by(func.count(Match.id).desc())
        .limit(5)
        .all()
    )
    
    # Funil de conversão
    # 1. Encontradas (total de matches)
    encontradas = total_tenders
    
    # 2. Analisadas (visualizadas ou com ações)
    analisadas = (
        db.query(func.count(func.distinct(UserTenderAction.tender_id)))
        .filter(
            UserTenderAction.user_id == current_user.id,
            UserTenderAction.created_at >= start_date
        )
        .scalar() or 0
    )
    
    # 3. Enviadas (propostas enviadas)
    enviadas = (
        db.query(func.count(Proposal.id))
        .filter(
            Proposal.user_id == current_user.id,
            Proposal.status.in_(["sent", "won", "lost"]),
            Proposal.created_at >= start_date
        )
        .scalar() or 0
    )
    
    # 4. Vencidas (propostas com status won)
    vencidas = (
        db.query(func.count(Proposal.id))
        .filter(
            Proposal.user_id == current_user.id,
            Proposal.status == "won",
            Proposal.created_at >= start_date
        )
        .scalar() or 0
    )
    
    # Taxa de conversão
    conversion_rate = (vencidas / enviadas * 100) if enviadas > 0 else 0
    
    return {
        "period_days": days,
        "summary": {
            "total_tenders": total_tenders,
            "high_adherence": high_adherence,
            "adherence_rate": (high_adherence / total_tenders * 100) if total_tenders > 0 else 0
        },
        "top_modalities": [
            {"modalidade": mod, "count": count}
            for mod, count in top_modalities
        ],
        "top_states": [
            {"estado": state, "count": count}
            for state, count in top_states
        ],
        "funnel": {
            "encontradas": encontradas,
            "analisadas": analisadas,
            "enviadas": enviadas,
            "vencidas": vencidas,
            "conversion_rate": round(conversion_rate, 2)
        }
    }

@router.get("/recent")
def get_recent_tenders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1, le=50)
):
    """Retorna licitações recentes com scores"""
    matches = (
        db.query(Match, Tender, TenderScore)
        .join(Tender, Match.tender_id == Tender.id)
        .outerjoin(
            TenderScore,
            and_(
                TenderScore.tender_id == Tender.id,
                TenderScore.user_id == current_user.id
            )
        )
        .filter(Match.user_id == current_user.id)
        .order_by(Match.created_at.desc())
        .limit(limit)
        .all()
    )
    
    results = []
    for match, tender, score in matches:
        results.append({
            "tender": {
                "id": tender.id,
                "title": tender.title,
                "orgao": tender.orgao,
                "modalidade": tender.modalidade,
                "valor_estimado": tender.valor_estimado,
                "cidade": tender.cidade,
                "estado": tender.estado,
                "date_posted": str(tender.date_posted) if tender.date_posted else None
            },
            "score": {
                "value": float(score.score) if score else None,
                "explanation": score.explanation if score else None
            },
            "matched_at": str(match.created_at)
        })
    
    return {"tenders": results}

