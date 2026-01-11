"""
Rotas para sistema de tarefas e lembretes
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
from database import SessionLocal
from dependencies import get_current_user
from models import User, Tender, TenderTask
from pydantic import BaseModel

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class TaskCreate(BaseModel):
    tender_id: int
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    reminder_before_hours: Optional[int] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    reminder_before_hours: Optional[int] = None
    completed: Optional[bool] = None

@router.post("")
def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cria uma nova tarefa relacionada a uma licitação"""
    tender = db.query(Tender).filter(Tender.id == task_data.tender_id).first()
    if not tender:
        raise HTTPException(status_code=404, detail="Licitação não encontrada")
    
    task = TenderTask(
        user_id=current_user.id,
        tender_id=task_data.tender_id,
        title=task_data.title,
        description=task_data.description,
        due_date=task_data.due_date,
        reminder_before_hours=task_data.reminder_before_hours
    )
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "due_date": str(task.due_date) if task.due_date else None,
        "completed": task.completed,
        "created_at": str(task.created_at)
    }

@router.get("")
def list_tasks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    completed: Optional[bool] = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """Lista tarefas do usuário"""
    query = (
        db.query(TenderTask, Tender)
        .join(Tender, TenderTask.tender_id == Tender.id)
        .filter(TenderTask.user_id == current_user.id)
    )
    
    if completed is not None:
        query = query.filter(TenderTask.completed == completed)
    
    total = query.count()
    tasks = query.order_by(TenderTask.due_date.asc()).offset(offset).limit(limit).all()
    
    results = []
    for task, tender in tasks:
        results.append({
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "due_date": str(task.due_date) if task.due_date else None,
            "reminder_before_hours": task.reminder_before_hours,
            "completed": task.completed,
            "completed_at": str(task.completed_at) if task.completed_at else None,
            "tender": {
                "id": tender.id,
                "title": tender.title
            },
            "created_at": str(task.created_at)
        })
    
    return {
        "tasks": results,
        "total": total,
        "limit": limit,
        "offset": offset
    }

@router.put("/{task_id}")
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza uma tarefa"""
    task = (
        db.query(TenderTask)
        .filter(
            TenderTask.id == task_id,
            TenderTask.user_id == current_user.id
        )
        .first()
    )
    
    if not task:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    
    if task_data.title is not None:
        task.title = task_data.title
    if task_data.description is not None:
        task.description = task_data.description
    if task_data.due_date is not None:
        task.due_date = task_data.due_date
    if task_data.reminder_before_hours is not None:
        task.reminder_before_hours = task_data.reminder_before_hours
    if task_data.completed is not None:
        task.completed = task_data.completed
        if task_data.completed:
            task.completed_at = datetime.utcnow()
        else:
            task.completed_at = None
    
    db.commit()
    db.refresh(task)
    
    return {
        "id": task.id,
        "title": task.title,
        "completed": task.completed,
        "message": "Tarefa atualizada com sucesso"
    }

@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Deleta uma tarefa"""
    task = (
        db.query(TenderTask)
        .filter(
            TenderTask.id == task_id,
            TenderTask.user_id == current_user.id
        )
        .first()
    )
    
    if not task:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    
    db.delete(task)
    db.commit()
    
    return {"message": "Tarefa deletada com sucesso"}

@router.get("/upcoming")
def get_upcoming_tasks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    hours: int = Query(24, ge=1, le=168)  # Próximas X horas
):
    """Retorna tarefas com vencimento nas próximas X horas"""
    now = datetime.utcnow()
    future = now + timedelta(hours=hours)
    
    tasks = (
        db.query(TenderTask, Tender)
        .join(Tender, TenderTask.tender_id == Tender.id)
        .filter(
            TenderTask.user_id == current_user.id,
            TenderTask.completed == False,
            TenderTask.due_date.isnot(None),
            TenderTask.due_date >= now,
            TenderTask.due_date <= future
        )
        .order_by(TenderTask.due_date.asc())
        .all()
    )
    
    results = []
    for task, tender in tasks:
        results.append({
            "id": task.id,
            "title": task.title,
            "due_date": str(task.due_date),
            "tender": {
                "id": tender.id,
                "title": tender.title
            }
        })
    
    return {"tasks": results}

