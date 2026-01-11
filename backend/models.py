from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text, Date, UniqueConstraint, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base

class Company(Base):
    """Company/Organization that can have multiple users"""
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    cnpj = Column(String(18), nullable=True, unique=True)  # Brazilian company tax ID
    cnae = Column(String(20), nullable=True)  # Primary CNAE code
    description = Column(Text, nullable=True)  # Product/service description
    keywords_auto = Column(Text, nullable=True)  # Auto-generated keywords based on CNAE
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    users = relationship("User", back_populates="company")
    subscriptions = relationship("Subscription", back_populates="company")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), default="user")  # admin, manager, user
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    phone = Column(String(20), nullable=True)  # For WhatsApp notifications
    telegram_chat_id = Column(String(100), nullable=True)  # For Telegram notifications
    cnae = Column(String(20), nullable=True)  # Company CNAE code
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    company = relationship("Company", back_populates="users")

class Keyword(Base):
    __tablename__ = "keywords"

    id = Column(Integer, primary_key=True, index=True)
    keyword = Column(String(255), nullable=False, unique=True)

class UserKeyword(Base):
    __tablename__ = "user_keywords"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    keyword_id = Column(Integer, ForeignKey("keywords.id"))

    # Ensures a user cannot have the same keyword associated twice
    __table_args__ = (
        UniqueConstraint("user_id", "keyword_id", name="uq_user_keyword"),
    )

class Tender(Base):
    __tablename__ = "tenders"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(Text, nullable=False)
    link = Column(Text, nullable=True)
    objeto = Column(Text, nullable=True)  # Tender object/description
    orgao = Column(String(500), nullable=True)  # Responsible organization
    modalidade = Column(String(255), nullable=True)  # Procurement modality
    numero_processo = Column(String(255), nullable=True)  # Process number
    valor_estimado = Column(String(255), nullable=True)  # Estimated value as string (e.g., "R$ 100.000,00")
    valor_estimado_numerico = Column(Numeric(15, 2), nullable=True)  # Numeric value for calculations
    cidade = Column(String(255), nullable=True)  # City
    estado = Column(String(2), nullable=True)  # State (2 characters)
    situacao = Column(String(255), nullable=True)  # Tender status
    id_pncp = Column(String(255), nullable=True, index=True)  # PNCP portal ID
    id_externo = Column(String(255), nullable=True, index=True)  # External portal ID
    categoria = Column(String(50), nullable=True, index=True)  # Category (IT, Health, etc)
    data_sessao = Column(DateTime, nullable=True)  # Session date and time
    date_posted = Column(Date, nullable=True)  # Publication date
    ultima_atualizacao = Column(DateTime, nullable=True)  # Last update
    origin = Column(String(255), nullable=True)  # Source (PNCP, ComprasNet, etc)
    body = Column(Text, nullable=True)  # Full body text (legacy)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    matches = relationship("Match", back_populates="tender", cascade="all, delete-orphan")
    user_actions = relationship("UserTenderAction", back_populates="tender", cascade="all, delete-orphan")

class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    tender_id = Column(Integer, ForeignKey("tenders.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    keyword = Column(String(255))
    notified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    tender = relationship("Tender", back_populates="matches")

class PasswordReset(Base):
    __tablename__ = "password_resets"
    id          = Column(Integer, primary_key=True)
    user_id     = Column(Integer, ForeignKey("users.id"))
    token_hash  = Column(String(255), index=True, unique=True)
    expires_at  = Column(DateTime)
    used        = Column(Boolean, default=False)

class UserTenderAction(Base):
    """User actions on tenders: favorite, archive, ignore, and notes"""
    __tablename__ = "user_tender_actions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    tender_id = Column(Integer, ForeignKey("tenders.id"), nullable=False, index=True)
    favorited = Column(Boolean, default=False, index=True)
    archived = Column(Boolean, default=False, index=True)
    ignored = Column(Boolean, default=False, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Ensures each user has only one action per tender
    __table_args__ = (
        UniqueConstraint("user_id", "tender_id", name="uq_user_tender_action"),
    )
    
    # Relationships
    tender = relationship("Tender", back_populates="user_actions")

class Subscription(Base):
    """Subscriptions and plans"""
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    plan = Column(String(50), nullable=False)  # free, basic, premium, enterprise
    status = Column(String(20), default="active")  # active, cancelled, expired, trial
    trial_ends_at = Column(DateTime, nullable=True)
    current_period_start = Column(DateTime, nullable=True)
    current_period_end = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    company = relationship("Company", back_populates="subscriptions")

class TenderScore(Base):
    """AI-calculated adherence score for each tender"""
    __tablename__ = "tender_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    tender_id = Column(Integer, ForeignKey("tenders.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    score = Column(Numeric(5, 2), nullable=False)  # 0-100
    explanation = Column(Text, nullable=True)  # Score explanation
    factors = Column(Text, nullable=True)  # JSON with analyzed factors
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Ensures one score per user/tender
    __table_args__ = (
        UniqueConstraint("tender_id", "user_id", name="uq_tender_user_score"),
    )

class Notification(Base):
    """Notifications sent to users"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    tender_id = Column(Integer, ForeignKey("tenders.id"), nullable=True)
    type = Column(String(50), nullable=False)  # email, whatsapp, telegram, in_app
    channel = Column(String(50), nullable=False)  # email, whatsapp, telegram, dashboard
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    sent = Column(Boolean, default=False)
    sent_at = Column(DateTime, nullable=True)
    read = Column(Boolean, default=False)
    read_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class TenderTask(Base):
    """Tasks and reminders related to tenders"""
    __tablename__ = "tender_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    tender_id = Column(Integer, ForeignKey("tenders.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime, nullable=True)  # Due date
    reminder_before_hours = Column(Integer, nullable=True)  # Reminder X hours before
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class TenderDocument(Base):
    """Documents related to tenders (downloaded PDFs, attachments)"""
    __tablename__ = "tender_documents"
    
    id = Column(Integer, primary_key=True, index=True)
    tender_id = Column(Integer, ForeignKey("tenders.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  # pdf, docx, xlsx
    file_size = Column(Integer, nullable=True)  # Size in bytes
    extracted_text = Column(Text, nullable=True)  # Text extracted from PDF
    ai_summary = Column(Text, nullable=True)  # AI-generated summary
    requirements = Column(Text, nullable=True)  # Extracted requirements (JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

class Proposal(Base):
    """Automatically generated proposals"""
    __tablename__ = "proposals"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    tender_id = Column(Integer, ForeignKey("tenders.id"), nullable=False, index=True)
    type = Column(String(50), nullable=False)  # commercial, technical, complete
    content = Column(Text, nullable=False)  # Proposal content
    file_path = Column(String(500), nullable=True)  # Generated file
    status = Column(String(50), default="draft")  # draft, sent, won, lost
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AuditLog(Base):
    """Audit log of user actions"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    action = Column(String(100), nullable=False)  # view_tender, download_document, send_proposal
    entity_type = Column(String(50), nullable=True)  # tender, document, proposal
    entity_id = Column(Integer, nullable=True)
    details = Column(Text, nullable=True)  # JSON with details
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
