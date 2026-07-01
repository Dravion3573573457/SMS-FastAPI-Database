# URL-адреса и логика работы с распсианием через API
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Schedule as ScheduleModel, User as UserModel, Group as GroupModel, Lesson as LessonModel, Course as CourseModel
from schemas import Schedule, ScheduleCreate, ScheduleUpdate
from authorization import get_current_manager
router = APIRouter(prefix="/schedule", tags=["Schedule"])


# получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# GET /schedule/ - получить список всего расписаня
@router.get("/", response_model=list[Schedule])
def read_schedules(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(ScheduleModel).offset(skip).limit(limit).all()


# GET /schedule/{schedule_id} - получить одну запись в расписании по ID
@router.get("/{schedule_id}", response_model=Schedule)
def read_schedule(schedule_id: int, db: Session = Depends(get_db)):
    schedule = db.query(ScheduleModel).filter(ScheduleModel.schedule_id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Расписание не найдено")
    return schedule


# Вспомогательная функция для преобразования времени "HH:MM" в минуты
def time_to_minutes(time_str: str) -> int:
    try:
        hours, minutes = map(int, time_str.split(':'))
        return hours * 60 + minutes
    except (ValueError, AttributeError):
        return 0


# GET /schedule/current-lesson/{teacher_id} - получить текущее занятие для преподавателя
@router.get("/current-lesson/{teacher_id}", response_model=Schedule)
def get_current_lesson(teacher_id: int, lesson_duration_minutes: int = Query(default=135, description="Длительность занятия в минутах", ge=1, le=480), db: Session = Depends(get_db)):
    now = datetime.now()
    current_day_of_week = now.isoweekday()  # 1-понедельник, 7-воскресенье
    current_time_minutes = now.hour * 60 + now.minute

    teacher = db.query(UserModel).filter(UserModel.user_id == teacher_id).first()
    if not teacher:
        print("Преподаватель не найден")
        raise HTTPException(status_code=404, detail="Преподаватель не найден")

    today_schedules = db.query(ScheduleModel).filter(
        ScheduleModel.teacher_id == teacher_id,
        ScheduleModel.day_of_week == current_day_of_week
    ).order_by(ScheduleModel.start_time).all()

    if not today_schedules:
        print("На сегодня у преподавателя нет занятий")
        raise HTTPException(
            status_code=404,
            detail="На сегодня у преподавателя нет занятий"
        )

    # Используем переданную длительность занятия
    current_lesson = None

    for schedule in today_schedules:
        lesson_start_minutes = time_to_minutes(schedule.start_time)
        lesson_end_minutes = lesson_start_minutes + lesson_duration_minutes

        if lesson_start_minutes <= current_time_minutes <= lesson_end_minutes:
            current_lesson = schedule
            break

    # Если нашли текущее занятие - возвращаем его
    if current_lesson:
        return current_lesson

    # Если текущего занятия нет, ищем ближайшее следующее
    for schedule in today_schedules:
        lesson_start_minutes = time_to_minutes(schedule.start_time)
        if current_time_minutes < lesson_start_minutes:
            current_lesson = schedule
            break

    if current_lesson:
        print(f"В данный момент нет занятий. Ближайшее в {current_lesson.start_time}")
        raise HTTPException(
            status_code=404,
            detail=f"В данный момент у преподавателя нет занятий. Ближайшее занятие в {current_lesson.start_time}"
        )
    else:
        print("На сегодня у преподавателя больше нет занятий")
        raise HTTPException(
            status_code=404,
            detail="На сегодня у преподавателя больше нет занятий"
        )

# POST /schedule/ - создать новую запись в расписании
@router.post("/", response_model=Schedule, status_code=201)
def create_schedule(schedule: ScheduleCreate, db: Session = Depends(get_db), current_manager: UserModel = Depends(get_current_manager)):
    # проверка существует ли преподаватель
    teacher = db.query(UserModel).get(schedule.teacher_id)
    if not teacher:
        raise HTTPException(status_code=400, detail="Преподаватель не найден")
    # Проверка существует ли группа
    group = db.query(GroupModel).get(schedule.group_id)
    if not group:
        raise HTTPException(status_code=400, detail="Группа не найдена")
    db_schedule = ScheduleModel(**schedule.model_dump())
    db.add(db_schedule)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule


# PUT /schedule/{schedule_id} - обновить запись в расписании по ID
@router.put("/{schedule_id}", response_model=ScheduleUpdate)
def update_schedule(schedule_id: int, schedule: ScheduleUpdate, db: Session = Depends(get_db)):
    db_schedule = db.query(ScheduleModel).filter(ScheduleModel.schedule_id == schedule_id).first()
    if not db_schedule:
        raise HTTPException(status_code=404, detail="Расписание не найдено")
    # проверка нового teacher_id
    if schedule.teacher_id:
        teacher = db.query(UserModel).get(schedule.teacher_id)
        if not teacher:
            raise HTTPException(status_code=400, detail="Преподаватель не найден")
        db_schedule.teacher_id = schedule.teacher_id
    # проверка нового group_id
    if schedule.group_id:
        group = db.query(GroupModel).get(schedule.group_id)
        if not group:
            raise HTTPException(status_code=400, detail="Группа не найдена")
        db_schedule.group_id = schedule.group_id
    for field, value in schedule.model_dump(exclude_unset=True).items():
        if field not in ("teacher_id", "group_id"):
            setattr(db_schedule, field, value)
    db.commit()
    db.refresh(db_schedule)
    return db_schedule


# DELETE /schedule/{schedule_id} - удалить запись в расписании
@router.delete("/{schedule_id}", status_code=204)
def delete_schedule(schedule_id: int, db: Session = Depends(get_db), current_manager: UserModel = Depends(get_current_manager)):
    schedule = db.query(ScheduleModel).filter(ScheduleModel.schedule_id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Расписание не найдено")
    db.delete(schedule)
    db.commit()
    return

#from tasks import generate_weekly_lessons
# проверка геенерации еженедельных занятий
#@router.post("/debug/generate-lessons-now")
#def debug_generate_lessons(current_manager: UserModel = Depends(get_current_manager)):
#    generate_weekly_lessons()
#    return {"status": "ok", "message": "Генерация занятий выполнена вручную"}