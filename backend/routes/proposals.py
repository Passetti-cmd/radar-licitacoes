"""
Rotas para geração e gerenciamento de propostas
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from database import SessionLocal
from dependencies import get_current_user
from models import User, Tender, Proposal
from services.proposal_generator import ProposalGenerator

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/generate/{tender_id}")
def generate_proposal(
    tender_id: int,
    proposal_type: str = Query("completa", regex="^(comercial|tecnica|completa|checklist)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Gera proposta automaticamente para uma licitação
    
    Types:
    - comercial: Proposta comercial com preços
    - tecnica: Proposta técnica
    - completa: Proposta completa (comercial + técnica)
    - checklist: Checklist de documentos
    """
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    if not tender:
        raise HTTPException(status_code=404, detail="Licitação não encontrada")
    
    generator = ProposalGenerator(db)
    
    if proposal_type == "comercial":
        proposal_data = generator.generate_commercial_proposal(current_user, tender)
    elif proposal_type == "tecnica":
        proposal_data = generator.generate_technical_proposal(current_user, tender)
    elif proposal_type == "completa":
        proposal_data = generator.generate_complete_proposal(current_user, tender)
    elif proposal_type == "checklist":
        proposal_data = generator.generate_document_checklist(tender)
        proposal_data["user_id"] = current_user.id
        proposal_data["tender_id"] = tender.id
    else:
        raise HTTPException(status_code=400, detail="Tipo de proposta inválido")
    
    proposal = generator.save_proposal(proposal_data)
    
    return {
        "id": proposal.id,
        "type": proposal.type,
        "content": proposal.content,
        "status": proposal.status,
        "created_at": str(proposal.created_at)
    }

@router.get("")
def list_proposals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    status: Optional[str] = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Lista propostas do usuário"""
    query = (
        db.query(Proposal, Tender)
        .join(Tender, Proposal.tender_id == Tender.id)
        .filter(Proposal.user_id == current_user.id)
    )
    
    if status:
        query = query.filter(Proposal.status == status)
    
    total = query.count()
    proposals = query.order_by(Proposal.created_at.desc()).offset(offset).limit(limit).all()
    
    results = []
    for proposal, tender in proposals:
        results.append({
            "id": proposal.id,
            "type": proposal.type,
            "status": proposal.status,
            "tender": {
                "id": tender.id,
                "title": tender.title,
                "orgao": tender.orgao
            },
            "created_at": str(proposal.created_at),
            "updated_at": str(proposal.updated_at)
        })
    
    return {
        "proposals": results,
        "total": total,
        "limit": limit,
        "offset": offset
    }

@router.get("/{proposal_id}")
def get_proposal(
    proposal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna uma proposta específica"""
    proposal = (
        db.query(Proposal)
        .filter(
            Proposal.id == proposal_id,
            Proposal.user_id == current_user.id
        )
        .first()
    )
    
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposta não encontrada")
    
    tender = db.query(Tender).filter(Tender.id == proposal.tender_id).first()
    
    return {
        "id": proposal.id,
        "type": proposal.type,
        "content": proposal.content,
        "status": proposal.status,
        "file_path": proposal.file_path,
        "tender": {
            "id": tender.id,
            "title": tender.title
        },
        "created_at": str(proposal.created_at),
        "updated_at": str(proposal.updated_at)
    }

@router.put("/{proposal_id}/status")
def update_proposal_status(
    proposal_id: int,
    status: str = Query(..., regex="^(draft|sent|won|lost)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza status da proposta"""
    proposal = (
        db.query(Proposal)
        .filter(
            Proposal.id == proposal_id,
            Proposal.user_id == current_user.id
        )
        .first()
    )
    
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposta não encontrada")
    
    proposal.status = status
    db.commit()
    db.refresh(proposal)
    
    return {
        "id": proposal.id,
        "status": proposal.status,
        "message": "Status atualizado com sucesso"
    }

