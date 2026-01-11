from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas import KeywordCreate
from models import Keyword, UserKeyword, User
from database import SessionLocal
from dependencies import get_current_user

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("")
def add_keyword(
    keyword_data: KeywordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    keyword_text = keyword_data.keyword.strip().lower()

    if not keyword_text:
        raise HTTPException(status_code=400, detail="Keyword não pode ser vazia.")

    # Verifica se a keyword já existe no banco
    db_keyword = db.query(Keyword).filter(Keyword.keyword == keyword_text).first()
    if not db_keyword:
        db_keyword = Keyword(keyword=keyword_text)
        db.add(db_keyword)
        db.commit()
        db.refresh(db_keyword)

    # Verifica se já está associada ao usuário
    exists = (
        db.query(UserKeyword)
        .filter_by(user_id=current_user.id, keyword_id=db_keyword.id)
        .first()
    )
    if exists:
        raise HTTPException(status_code=409, detail="Você já adicionou essa palavra.")

    # Associa
    association = UserKeyword(user_id=current_user.id, keyword_id=db_keyword.id)
    db.add(association)
    db.commit()

    return {"message": f"Palavra-chave '{keyword_text}' adicionada com sucesso."}


@router.get("")
def list_user_keywords(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista todas as keywords do usuário com seus IDs"""
    query = (
        db.query(Keyword)
        .join(UserKeyword, Keyword.id == UserKeyword.keyword_id)
        .filter(UserKeyword.user_id == current_user.id)
        .order_by(Keyword.keyword)
    )
    results = [{"id": k.id, "keyword": k.keyword} for k in query.all()]
    return {"keywords": results}


@router.delete("/{keyword_id}")
def delete_keyword(
    keyword_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove uma keyword do usuário pelo ID"""
    # Verifica se a keyword existe
    db_keyword = db.query(Keyword).filter(Keyword.id == keyword_id).first()
    if not db_keyword:
        raise HTTPException(status_code=404, detail="Palavra-chave não encontrada.")

    # Verifica se está associada ao usuário
    assoc = db.query(UserKeyword).filter(
        UserKeyword.user_id == current_user.id,
        UserKeyword.keyword_id == keyword_id
    ).first()

    if not assoc:
        raise HTTPException(status_code=404, detail="Essa palavra não está vinculada a você.")

    db.delete(assoc)
    db.commit()

    return {"message": f"Palavra-chave '{db_keyword.keyword}' removida com sucesso."}

