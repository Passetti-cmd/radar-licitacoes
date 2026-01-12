from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid
import hashlib
import os
from pydantic import BaseModel, EmailStr
from models import User, PasswordReset
from utils.email import enviar_email
from database import get_db

router = APIRouter(tags=["Password Recovery"])


class ResetBody(BaseModel):
    token: str
    new_password: str


class EmailSchema(BaseModel):
    email: EmailStr


@router.post("/forgot-password")
def forgot_password(payload: EmailSchema, db: Session = Depends(get_db)):
    """Request password reset - sends email with reset link"""
    email = payload.email
    user = db.query(User).filter(User.email == email).first()

    # Security: generic response to prevent email enumeration
    if user:
        token = str(uuid.uuid4())
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        expires_at = datetime.utcnow() + timedelta(hours=2)

        db.add(PasswordReset(user_id=user.id, token_hash=token_hash, expires_at=expires_at))
        db.commit()

        # Get frontend URL from environment variable or use default
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
        link = f"{frontend_url}/reset?token={token}"
        enviar_email(user.email, "Password Recovery", f"Reset your password:\n{link}")

    return {"message": "If the email exists, we will send instructions."}


@router.post("/reset-password")
def reset_password(body: ResetBody, db: Session = Depends(get_db)):
    """Reset password using token from email"""
    token_hash = hashlib.sha256(body.token.encode()).hexdigest()

    reset_record = (
        db.query(PasswordReset)
        .filter(
            PasswordReset.token_hash == token_hash,
            PasswordReset.used == False,
            PasswordReset.expires_at > datetime.utcnow()
        )
        .first()
    )

    if not reset_record:
        raise HTTPException(400, "Invalid or expired token.")

    user = db.query(User).get(reset_record.user_id)
    from utils.auth import pwd_context

    user.password_hash = pwd_context.hash(body.new_password)

    reset_record.used = True
    db.commit()

    return {"message": "Password reset successfully."}
