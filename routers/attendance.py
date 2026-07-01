from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import SessionLocal
from models import Attendance as AttendanceModel, User, Lesson
from schemas import Attendance, AttendanceCreate, AttendanceUpdate

router = APIRouter(prefix="/attendance", tags=["Attendance"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /attendance/ - все записи
@router.get("/", response_model=List[Attendance])
def read_attendance(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(AttendanceModel).offset(skip).limit(limit).all()

# GET /attendance/{id} - записи по ID
@router.get("/{attendance_id}", response_model=Attendance)
def read_attendance_record(attendance_id: int, db: Session = Depends(get_db)):
    record = db.query(AttendanceModel).filter(AttendanceModel.attendance_id == attendance_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return record

# POST /attendance/ - создание новой записи
@router.post("/", response_model=Attendance, status_code=201)
def create_attendance(record: AttendanceCreate, db: Session = Depends(get_db)):
    #проверка что студент существует и имеет роль ученика
    student = db.query(User).filter(User.user_id == record.student_id, User.role_id == 3).first()
    if not student:
        raise HTTPException(status_code=400, detail="Студент не найден")
    #проверка что занятие существует
    lesson = db.get(Lesson, record.lesson_id)
    if not lesson:
        raise HTTPException(status_code=400, detail="Занятие не найдено")
    #проверкакорректного статуса
    valid_statuses = {"присутствовал", "отсутствовал", "опоздал", "уважительная причина"}
    if record.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Неверный статус. Допустимые: {valid_statuses}")
    #проверка дубликата
    existing = db.query(AttendanceModel).filter(
        AttendanceModel.student_id == record.student_id,
        AttendanceModel.lesson_id == record.lesson_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Запись о посещаемости уже существует")
    db_record = AttendanceModel(**record.model_dump())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

# PUT /attendance/{id} - изменение записи
@router.put("/{attendance_id}", response_model=Attendance)
def update_attendance(attendance_id: int, record: AttendanceUpdate, db: Session = Depends(get_db)):
    db_record = db.query(AttendanceModel).filter(AttendanceModel.attendance_id == attendance_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    for field, value in record.model_dump(exclude_unset=True).items():
        setattr(db_record, field, value)
    db.commit()
    db.refresh(db_record)
    return db_record

# DELETE /attendance/{id} - удаление записи
@router.delete("/{attendance_id}", status_code=204)
def delete_attendance(attendance_id: int, db: Session = Depends(get_db)):
    db_record = db.query(AttendanceModel).filter(AttendanceModel.attendance_id == attendance_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    db.delete(db_record)
    db.commit()
    return