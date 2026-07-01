from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import SessionLocal
from models import TeacherGroup as TeacherGroupModel, User, Group
from schemas import TeacherGroup, TeacherGroupCreate, TeacherGroupUpdate
from authorization import get_current_manager

router = APIRouter(prefix="/teacher-groups", tags=["TeacherGroup"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /teacher-groups/ - получить все назначения
@router.get("/", response_model=List[TeacherGroup])
def read_teacher_groups(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(TeacherGroupModel).offset(skip).limit(limit).all()

# GET /teacher-groups/{id} - получить по ID
@router.get("/{teacher_group_id}", response_model=TeacherGroup)
def read_teacher_group(teacher_group_id: int, db: Session = Depends(get_db)):
    tg = db.query(TeacherGroupModel).filter(TeacherGroupModel.teacher_group_id == teacher_group_id).first()
    if not tg:
        raise HTTPException(status_code=404, detail="Назначение не найдено")
    return tg

# POST /teacher-groups/ - создать новое назначение
@router.post("/", response_model=TeacherGroup, status_code=201)
def create_teacher_group(tg: TeacherGroupCreate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    #проверка существования преподавателя
    teacher = db.query(User).filter(User.user_id == tg.teacher_id, User.role_id == 4).first()
    if not teacher:
        raise HTTPException(status_code=400, detail="Преподаватель не найден")
    #проверка существования группы
    group = db.get(Group, tg.group_id)
    if not group:
        raise HTTPException(status_code=400, detail="Группа не найдена")
    #проверка дубликата
    existing = db.query(TeacherGroupModel).filter(
        TeacherGroupModel.teacher_id == tg.teacher_id,
        TeacherGroupModel.group_id == tg.group_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Такое назначение уже существует")
    db_tg = TeacherGroupModel(**tg.model_dump())
    db.add(db_tg)
    db.commit()
    db.refresh(db_tg)
    return db_tg

# PUT /teacher-groups/{id} - обновить назначение
@router.put("/{teacher_group_id}", response_model=TeacherGroup)
def update_teacher_group(teacher_group_id: int, tg: TeacherGroupUpdate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_tg = db.query(TeacherGroupModel).filter(TeacherGroupModel.teacher_group_id == teacher_group_id).first()
    if not db_tg:
        raise HTTPException(status_code=404, detail="Назначение не найдено")
    for field, value in tg.model_dump(exclude_unset=True).items():
        setattr(db_tg, field, value)
    db.commit()
    db.refresh(db_tg)
    return db_tg

# DELETE /teacher-groups/{id} - удалить назначение
@router.delete("/{teacher_group_id}", status_code=204)
def delete_teacher_group(teacher_group_id: int, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_tg = db.query(TeacherGroupModel).filter(TeacherGroupModel.teacher_group_id == teacher_group_id).first()
    if not db_tg:
        raise HTTPException(status_code=404, detail="Назначение не найдено")
    db.delete(db_tg)
    db.commit()
    return