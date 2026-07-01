from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.orm import Session
from sqlalchemy import and_
from database import SessionLocal
from models import StudentBalance, Course, BonusLog as BonusLogModel, User, Schedule, Lesson, User, Group
from datetime import date as dt_date, datetime, timedelta

from routers.users import router as users_router
from routers.task import router as task_router
from routers.courses import router as courses_router
from routers.group import router as group_router
from routers.lesson import router as lesson_router
from routers.booking import router as booking_router
from routers.proofdocument import router as proof_document_router
from routers.studentbalance import router as student_balance_router
from routers.role import router as role_router
from routers.schedule import router as schedule_router
from routers.usergroup import router as usergroup_router
from routers.teachergroup import router as teacher_group_router
from routers.studentparent import router as student_parent_router
from routers.attendance import router as attendance_router
from routers.managercredential import router as manager_credential_router
from routers.bonuslog import router as bonus_log_router
from routers.auth import router as auth_router
from tasks import generate_weekly_lessons

scheduler = AsyncIOScheduler()

def weekly_balance_update():
    db: Session = SessionLocal()
    try:
        date_today = dt_date.today()
        balances = (
            db.query(StudentBalance).join(User, StudentBalance.user_id == User.user_id).join(Course, StudentBalance.course_id == Course.course_id).all()
        )
        for balance in balances:
            user = balance.user
            course = balance.course
            # is_active = False - Пропуск юзера, не начисляется баланс еженедельно
            if user.is_active != "активен":
                continue
            # Пропуск если дата оплаты истекла
            if balance.paid_until and balance.paid_until < date_today:
                continue
            if not course:
                continue
            added = course.lessons_per_week or 1
            balance.lessons_count += added
            # Логирование
            log_entry = BonusLogModel(
                user_id=balance.user_id,
                course_id=balance.course_id,
                added_bonus=added,
                total_bonus=balance.lessons_count,
                reason="Еженедельное начисление"
            )
            db.add(log_entry)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Ошибка в weekly_balance_update: {e}")
    finally:
        db.close()

#запуск планировщика
@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.add_job(
        weekly_balance_update,
        CronTrigger(day_of_week='mon', hour=0, minute=0, timezone='Asia/Irkutsk'),
        id='weekly_balance_update',
        replace_existing=True
    )
    scheduler.add_job(
        generate_weekly_lessons,
        CronTrigger(day_of_week='mon', hour=0, minute=0, timezone='Asia/Irkutsk'),
        id='generate_weekly_lessons',
        replace_existing=True
    )
    scheduler.start()
    print("Планировщик запущен.")
    yield
    scheduler.shutdown()
    print("Планировщик остановлен.")


app = FastAPI(lifespan=lifespan, trailing_slash=False)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(users_router)
app.include_router(task_router)
app.include_router(courses_router)
app.include_router(group_router)
app.include_router(lesson_router)
app.include_router(booking_router)
app.include_router(proof_document_router)
app.include_router(student_balance_router)
app.include_router(role_router)
app.include_router(schedule_router)
app.include_router(usergroup_router)
app.include_router(teacher_group_router)
app.include_router(student_parent_router)
app.include_router(attendance_router)
app.include_router(manager_credential_router)
app.include_router(bonus_log_router)
app.include_router(auth_router)

@app.get("/")
def read_root():
    return {"message": "я считаю сереге надо урезать бюджет http://127.0.0.1:8000/docs"}