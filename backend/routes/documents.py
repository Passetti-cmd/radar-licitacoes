"""
Rotas para download e análise de documentos de licitações
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from dependencies import get_current_user
from models import User, Tender, TenderDocument
from services.pdf_reader import PDFReader

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{tender_id}/download")
async def download_tender_document(
    tender_id: int,
    url: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Baixa PDF do edital e extrai informações
    """
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    if not tender:
        raise HTTPException(status_code=404, detail="Licitação não encontrada")
    
    pdf_reader = PDFReader()
    
    # Baixa o PDF
    file_path = await pdf_reader.download_pdf(url, tender_id)
    
    if not file_path:
        raise HTTPException(status_code=400, detail="Erro ao baixar PDF")
    
    # Extrai texto
    text = pdf_reader.extract_text(file_path)
    
    # Extrai requisitos
    requirements = pdf_reader.extract_requirements(text or "")
    
    # Gera resumo
    summary = pdf_reader.generate_summary(text or "")
    
    # Analisa pontos críticos
    critical_points = pdf_reader.analyze_critical_points(text or "")
    
    # Salva no banco
    import os
    file_size = os.path.getsize(file_path) if os.path.exists(file_path) else None
    
    document = TenderDocument(
        tender_id=tender_id,
        filename=os.path.basename(file_path),
        file_path=file_path,
        file_type="pdf",
        file_size=file_size,
        extracted_text=text,
        ai_summary=summary,
        requirements=str(requirements)  # JSON string
    )
    
    db.add(document)
    db.commit()
    db.refresh(document)
    
    return {
        "id": document.id,
        "filename": document.filename,
        "file_path": document.file_path,
        "extracted_text": document.extracted_text[:500] + "..." if document.extracted_text and len(document.extracted_text) > 500 else document.extracted_text,
        "ai_summary": document.ai_summary,
        "requirements": requirements,
        "critical_points": critical_points
    }

@router.get("/{tender_id}")
def get_tender_documents(
    tender_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista documentos de uma licitação"""
    tender = db.query(Tender).filter(Tender.id == tender_id).first()
    if not tender:
        raise HTTPException(status_code=404, detail="Licitação não encontrada")
    
    documents = (
        db.query(TenderDocument)
        .filter(TenderDocument.tender_id == tender_id)
        .all()
    )
    
    results = []
    for doc in documents:
        results.append({
            "id": doc.id,
            "filename": doc.filename,
            "file_type": doc.file_type,
            "file_size": doc.file_size,
            "has_extracted_text": bool(doc.extracted_text),
            "has_ai_summary": bool(doc.ai_summary),
            "created_at": str(doc.created_at)
        })
    
    return {"documents": results}

