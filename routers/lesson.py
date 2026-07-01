#URL-адреса и логика работы с уроками через API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Lesson as LessonModel, User as UserModel, Schedule as ScheduleModel, LessonGenLog
from schemas import Lesson, LessonCreate, LessonUpdate
from authorization import get_current_manager
from datetime import date as dt_date, timedelta

router = APIRouter(prefix="/lessons", tags=["Lessons"])

#получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#GET /lesson/ - получить список всех уроков
@router.get("/", response_model=list[Lesson])
def read_lessons(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(LessonModel).offset(skip).limit(limit).all()

#GET /lesson/{lesson_id} - получить один урок по ID
@router.get("/{lesson_id}", response_model=Lesson)
def read_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = db.query(LessonModel).filter(LessonModel.lesson_id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Занятие не найдено")
    return lesson

#GET /lesson/by-schedule/{schedule_id} - получить урок по schedule_id
@router.get("/by-schedule/{schedule_id}", response_model=Lesson)
def read_lesson_by_schedule(schedule_id: int, db: Session = Depends(get_db)):
    lesson = db.query(LessonModel).filter(LessonModel.schedule_id == schedule_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Занятие не найдено")
    return lesson

#POST /lesson/ - создать новый урок
@router.post("/", response_model=Lesson, status_code=201)
def create_lesson(lesson: LessonCreate, db: Session = Depends(get_db)):
    #проверка преподавателя
    teacher = db.query(UserModel).get(lesson.teacher_id)
    if not teacher:
        raise HTTPException(status_code=400, detail="Преподаватель не найден")
    #проверка расписания
    schedule = db.query(ScheduleModel).get(lesson.schedule_id)
    if not schedule:
        raise HTTPException(status_code=400, detail="Расписание не найдено")
    db_lesson = LessonModel(**lesson.model_dump())
    db.add(db_lesson)
    db.commit()
    db.refresh(db_lesson)
    return db_lesson

#PUT /lesson/{lesson_id} - обновить урок
@router.put("/{lesson_id}", response_model=LessonUpdate)
def update_lesson(lesson_id: int, lesson: LessonUpdate, db: Session = Depends(get_db)):
    db_lesson = db.query(LessonModel).filter(LessonModel.lesson_id == lesson_id).first()
    if not db_lesson:
        raise HTTPException(status_code=404, detail="Занятие не найдено")
    #проверка нового teacher_id на наличие
    if lesson.teacher_id:
        teacher = db.get(UserModel, lesson.teacher_id)
        if not teacher:
            raise HTTPException(status_code=400, detail="Преподаватель не найден")
        db_lesson.teacher_id = lesson.teacher_id

    #проверка нового schedule_id на наличие
    if lesson.schedule_id:
        schedule = db.get(ScheduleModel, lesson.schedule_id)
        if not schedule:
            raise HTTPException(status_code=400, detail="Расписание не найдено")
        db_lesson.schedule_id = lesson.schedule_id

    # Проверка изменения даты
    if lesson.date is not None:
        try:
            new_date = dt_date.fromisoformat(lesson.date)
        except ValueError:
            raise HTTPException(status_code=400, detail="Неверный формат даты. Используйте YYYY-MM-DD.")
        target_monday = new_date - timedelta(days=new_date.weekday())

        # Получаем group_id из текущего расписания урока
        current_schedule = db.get(ScheduleModel, db_lesson.schedule_id)
        if not current_schedule:
            raise HTTPException(status_code=400, detail="Расписание урока не получено")

        group_id = current_schedule.group_id

        # Проверка есть ли запись в LessonGenLog для этой группы и недели
        log_entry = db.query(LessonGenLog).filter(
            LessonGenLog.group_id == group_id,
            LessonGenLog.week_starting == target_monday
        ).first()

        if not log_entry:
            raise HTTPException(
                status_code=400,
                detail="Перенос занятия возможен только на недели, где уже сгенерированы занятия (автоматически или вручную)."
            )
        db_lesson.date = lesson.date

    for field, value in lesson.model_dump(exclude_unset=True).items():
        if field not in ("teacher_id", "schedule_id"):
            setattr(db_lesson, field, value)
    db.commit()
    db.refresh(db_lesson)
    return db_lesson

#DELETE /lesson/{lesson_id} - удалить урок
@router.delete("/{lesson_id}", status_code=204)
def delete_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = db.query(LessonModel).filter(LessonModel.lesson_id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Занятие не найдено")
    db.delete(lesson)
    db.commit()
    return


