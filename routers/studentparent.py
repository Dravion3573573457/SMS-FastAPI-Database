from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import SessionLocal
from models import StudentParent as StudentParentModel, User
from schemas import StudentParent, StudentParentCreate, StudentParentUpdate
from authorization import get_current_manager

router = APIRouter(prefix="/student-parents", tags=["StudentParent"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /student-parents/ - все связи
@router.get("/", response_model=List[StudentParent])
def read_student_parents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(StudentParentModel).offset(skip).limit(limit).all()

# GET /student-parents/{id} - связь по ID
@router.get("/{student_parent_id}", response_model=StudentParent)
def read_student_parent(student_parent_id: int, db: Session = Depends(get_db)):
    sp = db.query(StudentParentModel).filter(StudentParentModel.student_parent_id == student_parent_id).first()
    if not sp:
        raise HTTPException(status_code=404, detail="Связь не найдена")
    return sp

# GET /student-parents/{id} - связь по родителю, вывод всех детей у одного родителя
@router.get("/by-parent/{parent_id}", response_model=list[StudentParent])
def read_student_parent(parent_id: int, db: Session = Depends(get_db)):
    return db.query(StudentParentModel).filter(StudentParentModel.parent_id == parent_id).all()

# POST /student-parents/ - создать новую связь
@router.post("/", response_model=StudentParent, status_code=201)
def create_student_parent(sp: StudentParentCreate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    #проверка student_id должен быть учеником (role_id=3)
    student = db.query(User).filter(User.user_id == sp.student_id, User.role_id == 3).first()
    if not student:
        raise HTTPException(status_code=400, detail="Ученик не найден или неверная роль")
    #проверка parent_id должен быть родителем (role_id=2)
    parent = db.query(User).filter(User.user_id == sp.parent_id, User.role_id == 2).first()
    if not parent:
        raise HTTPException(status_code=400, detail="Родитель не найден или неверная роль")
    #проверка дубликата
    existing = db.query(StudentParentModel).filter(
        StudentParentModel.student_id == sp.student_id,
        StudentParentModel.parent_id == sp.parent_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Такая связь уже существует")
    db_sp = StudentParentModel(**sp.model_dump())
    db.add(db_sp)
    db.commit()
    db.refresh(db_sp)
    return db_sp

# PUT /student-parents/{id} - обновить связь
@router.put("/{student_parent_id}", response_model=StudentParent)
def update_student_parent(student_parent_id: int, sp: StudentParentUpdate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_sp = db.query(StudentParentModel).filter(StudentParentModel.student_parent_id == student_parent_id).first()
    if not db_sp:
        raise HTTPException(status_code=404, detail="Связь не найдена")
    for field, value in sp.model_dump(exclude_unset=True).items():
        setattr(db_sp, field, value)
    db.commit()
    db.refresh(db_sp)
    return db_sp

# DELETE /student-parents/{id} - удалить связь
@router.delete("/{student_parent_id}", status_code=204)
def delete_student_parent(student_parent_id: int, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_sp = db.query(StudentParentModel).filter(StudentParentModel.student_parent_id == student_parent_id).first()
    if not db_sp:
        raise HTTPException(status_code=404, detail="Связь не найдена")
    db.delete(db_sp)
    db.commit()
    return