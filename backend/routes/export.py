"""
Rotas para exportação de dados
"""
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from typing import Optional
from database import SessionLocal
from dependencies import get_current_user
from models import User, Tender, Match
from services.export import ExportService
from datetime import datetime

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/tenders")
def export_tenders(
    format: str = Query("excel", regex="^(pdf|excel)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Exporta licitações do usuário em PDF ou Excel
    """
    # Busca licitações do usuário
    tenders = (
        db.query(Tender)
        .join(Match, Tender.id == Match.tender_id)
        .filter(Match.user_id == current_user.id)
        .all()
    )
    
    export_service = ExportService()
    formatted_data = export_service.format_tenders_for_export(tenders)
    
    if format == "pdf":
        file_data = export_service.export_to_pdf(formatted_data, "Licitações")
        media_type = "application/pdf"
        filename = f"licitacoes_{datetime.now().strftime('%Y%m%d')}.pdf"
    else:
        file_data = export_service.export_to_excel(formatted_data, "Licitações")
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = f"licitacoes_{datetime.now().strftime('%Y%m%d')}.xlsx"
    
    return Response(
        content=file_data.read(),
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

