from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models import StudentBalance, BonusLog as BonusLogModel, User
from schemas import BonusLog
from authorization import get_current_manager

router = APIRouter(prefix="/bonus-logs", tags=["BonusLog"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET получение логов
@router.get("/", response_model=list[BonusLog])
def read_bonus_logs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    logs = db.query(BonusLogModel).offset(skip).limit(limit).all()
    return logs

# POST эндпоинт для добавления бонусов менеджером
@router.post("/add", response_model=BonusLog)
def add_bonus_lessons(user_id: int, course_id: int, amount: int, reason: str = "Добавлено менеджером", db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    #проверка студента и курса
    balance = db.query(StudentBalance).filter(
        StudentBalance.user_id == user_id,
        StudentBalance.course_id == course_id).first()
    if not balance:
        raise HTTPException(status_code=404, detail="Баланс студента не найден")

    #обновление бонусов
    balance.lessons_count += amount
    #логирование
    log_entry = BonusLogModel(
        user_id=user_id,
        course_id=course_id,
        added_bonus=amount,
        total_bonus=balance.lessons_count,
        reason=reason
    )
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry