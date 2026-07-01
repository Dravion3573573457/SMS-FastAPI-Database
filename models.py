#модели классов в бд, связь с PostgreSQL
from sqlalchemy import func, Column, Integer, String, BigInteger, ForeignKey, Date, DateTime, Text
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

#пользователи
class User(Base):
    __tablename__ = "User"
    user_id = Column(Integer, primary_key=True)
    first_name = Column(String(255), nullable=False)
    second_name = Column(String(255), nullable=False)
    last_name = Column(String(255), nullable=False)
    email = Column(String(255))
    phone_number = Column(BigInteger)
    telegram_user_id = Column(BigInteger)
    telegram_username = Column(String(255))
    role_id = Column(Integer)
    is_active = Column(String(10), default = "активен")

#связь ученика и родителя
class StudentParent(Base):
    __tablename__ = "StudentParent"
    student_parent_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("User.user_id", ondelete="CASCADE"), nullable=False)
    parent_id = Column(Integer, ForeignKey("User.user_id", ondelete="CASCADE"), nullable=False)
    relationship_type = Column(String(50), default="родитель")
    is_active = Column(String, default=True)
    #связи
    student = relationship("User", foreign_keys=[student_id], backref="parents")
    parent = relationship("User", foreign_keys=[parent_id], backref="children")

#связь группы и пользователя
class UserGroup(Base):
    __tablename__ = "user_group"
    user_group_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("User.user_id"), nullable=False)
    group_id = Column(Integer, ForeignKey("Group.group_id"), nullable=False)
    #связи
    user = relationship("User", foreign_keys=[user_id])
    group = relationship("Group", foreign_keys=[group_id])

#роли
class Role(Base):
    __tablename__ = "Role"
    role_id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)

#задание менеджера
class Task(Base):
    __tablename__ = "Task"
    task_id = Column(Integer, primary_key=True)
    task_type = Column(String(255), nullable=False)
    status =Column(String(50), nullable=False)
    telegram_message_id =Column(Integer, nullable=False)
    related_entity_id =Column(Integer, nullable=False)
    manager_id = Column(Integer, ForeignKey("User.user_id"), nullable=True)

#курсы
class Course(Base):
    __tablename__ = "Course"
    course_id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    status = Column(String(20), nullable=False)
    description = Column(String(255))
    duration = Column(String(50))
    price = Column(Integer, default=0)
    lessons_per_week = Column(Integer, default=1)
    #связи
    groups = relationship("Group", back_populates="course")

#группа
class Group(Base):
    __tablename__ = "Group"
    group_id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    max_students = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False)
    course_id = Column(Integer, ForeignKey("Course.course_id"), nullable=False)
    #связи
    course = relationship("Course", back_populates="groups")

#связь преподавателя и групп
class TeacherGroup(Base):
    __tablename__ = "TeacherGroup"
    teacher_group_id = Column(Integer, primary_key=True, index=True)
    teacher_id = Column(Integer, ForeignKey("User.user_id", ondelete="CASCADE"), nullable=False)
    group_id = Column(Integer, ForeignKey("Group.group_id", ondelete="CASCADE"), nullable=False)
    is_active = Column(String(50), default="активен")
    #связи
    teacher = relationship("User", foreign_keys=[teacher_id])
    group = relationship("Group", foreign_keys=[group_id])

#урок
class Lesson(Base):
    __tablename__ = "Lesson"
    lesson_id = Column(Integer, primary_key=True)
    date = Column(String(255), nullable=False)
    status = Column(String(20), nullable=False)
    teacher_id = Column(Integer, ForeignKey("User.user_id"), nullable=False)
    schedule_id = Column(Integer, ForeignKey("Schedule.schedule_id"), nullable=False)
    time = Column(String(255), nullable=False)
    #связи
    teacher = relationship("User", foreign_keys=[teacher_id])
    schedule = relationship("Schedule", foreign_keys=[schedule_id])

#бронирование
class Booking(Base):
    __tablename__ = "Booking"
    booking_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("User.user_id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("Lesson.lesson_id"), nullable=False)
    status = Column(String(255), nullable=False)
    #связи
    user = relationship("User", foreign_keys=[user_id])
    lesson = relationship("Lesson", foreign_keys=[lesson_id])

#пруф-документ
class ProofDocument(Base):
    __tablename__ = "ProofDocument"
    document_id = Column(Integer, primary_key=True)
    file_url = Column(String(255), nullable=False)
    status = Column(String(20), nullable=False)
    booking_id = Column(Integer, ForeignKey("Booking.booking_id"), nullable=False)
    #связь
    booking = relationship("Booking", foreign_keys=[booking_id])

#баланс ученика
class StudentBalance(Base):
    __tablename__ = "StudentBalance"
    balance_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("User.user_id"), nullable=False)
    course_id = Column(Integer, ForeignKey("Course.course_id"), nullable=False)
    lessons_count = Column(Integer, nullable=False)
    paid_until = Column(Date)
    #связи
    user = relationship("User", foreign_keys=[user_id])
    course = relationship("Course", foreign_keys=[course_id])

#расписание
class Schedule(Base):
    __tablename__ = "Schedule"
    schedule_id = Column(Integer, primary_key=True)
    day_of_week = Column(Integer, nullable=False)
    lesson_type = Column(String(20), nullable=False)
    teacher_id = Column(Integer, ForeignKey("User.user_id"), nullable=False)
    group_id = Column(Integer, ForeignKey("Group.group_id"), nullable=False)
    start_time = Column(String(255), nullable=False)
    active = Column(String(20), default="активно", nullable=False)
    lesson_topic = Column(String(255), nullable=True)
    dependence = Column(Integer, nullable=True)
    #связи
    teacher = relationship("User", foreign_keys=[teacher_id])
    group = relationship("Group", foreign_keys=[group_id])

#посещаемость
class Attendance(Base):
    __tablename__ = "Attendance"
    attendance_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("User.user_id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("Lesson.lesson_id"), nullable=False)
    status = Column(String(20), nullable=False)
    comment = Column(String(100))
    #связи
    student = relationship("User", foreign_keys=[student_id])
    lesson = relationship("Lesson", foreign_keys=[lesson_id])

#учетные данные менеджера
class ManagerCredential(Base):
    __tablename__ = "ManagerCredential"
    credential_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("User.user_id", ondelete="CASCADE"), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    #связи
    user = relationship("User", backref="credential")

#логирование бонусных занятий
class BonusLog(Base):
    __tablename__ = "bonuslog"
    bonuslog_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("User.user_id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("Course.course_id", ondelete="CASCADE"), nullable=False)
    added_bonus = Column(Integer, nullable=False)
    total_bonus = Column(Integer, nullable=False)
    added_at = Column(DateTime, default=func.now())
    reason = Column(String(100), default="Еженедельное начисление")
    #связи
    user = relationship("User", foreign_keys=[user_id])
    course = relationship("Course", foreign_keys=[course_id])

#логирование создания занятий
class LessonGenLog(Base):
    __tablename__ = "LessonGenLog"
    log_id = Column(Integer, primary_key=True)
    group_id = Column(Integer, ForeignKey("Group.group_id"), nullable=False)
    generated_at = Column(DateTime, default=func.now())
    generated_by = Column(String(20), nullable=False)  # система или менеджер
    week_starting = Column(Date, nullable=False)