#URL-адреса и логика работы с курсами через API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Course as CourseModel, User
from schemas import Course, CourseCreate, CourseUpdate
from authorization import get_current_manager

router = APIRouter(prefix="/courses", tags=["Courses"])

#получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /courses/ - получить список всех курсов
@router.get("/", response_model=list[Course])
def read_courses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    courses = db.query(CourseModel).offset(skip).limit(limit).all()
    return courses

# GET /courses/{course_id} - получить один курс по ID
@router.get("/{course_id}", response_model=Course)
def read_course(course_id: int, db: Session = Depends(get_db)):
    course = db.query(CourseModel).filter(CourseModel.course_id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Курс не найден")
    return course

# POST /courses/ - создать новый курс
@router.post("/", response_model=Course, status_code=201)
def create_course(course: CourseCreate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_course = CourseModel(**course.model_dump())
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course

# PUT /courses/{course_id} - обновить курс
@router.put("/{course_id}", response_model=CourseUpdate)
def update_course(course_id: int, course: CourseUpdate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_course = db.query(CourseModel).filter(CourseModel.course_id == course_id).first()
    if not db_course:
        raise HTTPException(status_code=404, detail="Курс не найден")
    #обновляются только переданные поля
    for field, value in course.model_dump(exclude_unset=True).items():
        setattr(db_course, field, value)
    db.commit()
    db.refresh(db_course)
    return db_course

# DELETE /courses/{course_id} - удалить курс
@router.delete("/{course_id}", status_code=204)
def delete_course(course_id: int, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    course = db.query(CourseModel).filter(CourseModel.course_id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Курс не найден")
    db.delete(course)
    db.commit()
    return