from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid, hashlib
from pydantic import BaseModel
from models import User, PasswordReset
from utils.email import enviar_email
from database import get_db

router = APIRouter(tags=["Recuperação de Senha"])


class ResetBody(BaseModel):
    token: str
    new_password: str

from pydantic import BaseModel, EmailStr

class EmailSchema(BaseModel):
    email: EmailStr

@router.post("/forgot-password")
def forgot_password(payload: EmailSchema, db: Session = Depends(get_db)):
    email = payload.email
    user = db.query(User).filter(User.email == email).first()

    # Segurança: resposta genérica
    if user:
        token = str(uuid.uuid4())
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        expires_at = datetime.utcnow() + timedelta(hours=2)

        db.add(PasswordReset(user_id=user.id, token_hash=token_hash, expires_at=expires_at))
        db.commit()

        link = f"http://localhost:3000/reset?token={token}"
        enviar_email(user.email, "Recuperação de Senha", f"Redefina sua senha:\n{link}")

    return {"message": "Se o e-mail existir, enviaremos instruções."}

    user = db.query(User).filter(User.email == email).first()

    # Segurança: resposta genérica
    if user:
        token = str(uuid.uuid4())
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        expires_at = datetime.utcnow() + timedelta(hours=2)

        db.add(PasswordReset(user_id=user.id, token_hash=token_hash, expires_at=expires_at))
        db.commit()

        link = f"http://localhost:5173/reset?token={token}"
        enviar_email(user.email, "Recuperação de Senha", f"Redefina sua senha:\n{link}")

    return {"message": "Se o e-mail existir, enviaremos instruções."}

@router.post("/reset-password")
def reset_password(body: ResetBody, db: Session = Depends(get_db)):
    token_hash = hashlib.sha256(body.token.encode()).hexdigest()

    registro = (
        db.query(PasswordReset)
        .filter(
            PasswordReset.token_hash == token_hash,
            PasswordReset.used == False,
            PasswordReset.expires_at > datetime.utcnow()
        )
        .first()
    )

    if not registro:
        raise HTTPException(400, "Token inválido ou expirado.")

    user = db.query(User).get(registro.user_id)
    from utils.auth import pwd_context

    user.password_hash = pwd_context.hash(body.new_password)

    registro.used = True
    db.commit()

    return {"message": "Senha redefinida com sucesso."}
