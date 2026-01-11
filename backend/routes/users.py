from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import get_current_user
from schemas import UserOut, UserUpdate
from models import User
from database import SessionLocal
from utils.auth import get_password_hash

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/me", response_model=UserOut)
def get_my_profile(current_user: User = Depends(get_current_user)):
    """Retorna o perfil do usuário autenticado"""
    return current_user

@router.put("/me", response_model=UserOut)
def update_my_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza o perfil do usuário autenticado"""
    # Verifica se o email já está em uso por outro usuário
    if user_data.email != current_user.email:
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email já está em uso")
    
    # Atualiza os campos
    current_user.name = user_data.name
    current_user.email = user_data.email
    
    db.commit()
    db.refresh(current_user)
    
    return current_user
