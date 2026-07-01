# tasks.py
from datetime import date as dt_date, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Lesson, Schedule, LessonGenLog

def generate_weekly_lessons():
    db: Session = SessionLocal()
    try:
        today = dt_date.today()
        monday = today - timedelta(days=today.weekday())

        week_start = monday.strftime("%Y-%m-%d")
        week_end = (monday + timedelta(days=6)).strftime("%Y-%m-%d")

        lesson_exists = db.query(Lesson).filter(
            Lesson.date >= week_start,
            Lesson.date <= week_end
        ).first()

        if lesson_exists:
            print("Уроки на текущую неделю уже есть — генерация пропущена.")
            return

        schedules = db.query(Schedule).filter(Schedule.active == "активно").all()
        if not schedules:
            print("ℹНет активных записей в расписании.")
            return

        created = False
        groups_handled = set()

        for schedule in schedules:
            lesson_date = monday + timedelta(days=schedule.day_of_week - 1)
            date_str = lesson_date.strftime("%Y-%m-%d")

            existing = db.query(Lesson).filter(
                Lesson.schedule_id == schedule.schedule_id,
                Lesson.date == date_str
            ).first()
            if existing:
                continue

            new_lesson = Lesson(
                date=date_str,
                time=schedule.start_time,
                status="Запланировано",
                teacher_id=schedule.teacher_id,
                schedule_id=schedule.schedule_id
            )
            db.add(new_lesson)
            created = True
            groups_handled.add(schedule.group_id)

        if created:
            for group_id in groups_handled:
                log_entry = LessonGenLog(
                    group_id=group_id,
                    generated_by="система",
                    week_starting=monday
                )
                db.add(log_entry)
            db.commit()
            print(f"Занятия сгенерированы на неделю {monday}")
        else:
            db.rollback()

    except Exception as e:
        db.rollback()
        print(f"Ошибка в generate_weekly_lessons: {e}")
    finally:
        db.close()