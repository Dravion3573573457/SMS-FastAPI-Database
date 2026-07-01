#схемы запросов и ответов для API
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime, date

#Role
class RoleBase(BaseModel):
    name: str

class RoleCreate(RoleBase):
    pass

class RoleUpdate(BaseModel):
    name: Optional[str] = None

class Role(RoleBase):
    role_id: int
    model_config = ConfigDict(from_attributes=True)

#User
class UserBase(BaseModel):
    first_name: str
    second_name: str
    last_name: str
    email: Optional[str] = None
    phone_number: Optional[int] = None
    telegram_user_id: Optional[int] = None
    telegram_username: Optional[str] = None
    role_id: Optional[int] = None
    is_active: Optional[str]= "активен"

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    second_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[int] = None
    telegram_user_id: Optional[int] = None
    telegram_username: Optional[str] = None
    role_id: Optional[int] = None
    is_active: Optional[str] = None

class User(UserBase):
    user_id: int
    role: Optional[Role] = None
    model_config = ConfigDict(from_attributes=True)

#StudentParent
class StudentParentBase(BaseModel):
    student_id: int
    parent_id: int
    relationship_type: Optional[str] = "родитель"
    is_active: Optional[bool] = True

class StudentParentCreate(StudentParentBase):
    pass

class StudentParentUpdate(BaseModel):
    student_id: Optional[int] = None
    parent_id: Optional[int] = None
    relationship_type: Optional[str] = None
    is_active: Optional[str] = None

class StudentParent(StudentParentBase):
    student_parent_id: int
    model_config = ConfigDict(from_attributes=True)

#Task
class TaskBase(BaseModel):
    task_type: str
    status: str
    telegram_message_id: int
    related_entity_id: int
    manager_id: Optional[int] = None

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    task_type: Optional[str] = None
    status: Optional[str] = None
    telegram_message_id: Optional[int] = None
    related_entity_id: Optional[int] = None
    manager_id: Optional[int] = None

class Task(TaskBase):
    task_id: int
    model_config = ConfigDict(from_attributes=True)

#Course
class CourseBase(BaseModel):
    title: str
    status: str
    description: Optional[str] = None
    duration: Optional[str] = None
    price: Optional[int] = 0
    lessons_per_week: Optional[int] = 1

class CourseCreate(CourseBase):
    pass

class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    duration: Optional[str] = None
    status: Optional[str] = None
    price: Optional[int] = None
    lessons_per_week: Optional[int] = None

class Course(CourseBase):
    course_id: int
    model_config = ConfigDict(from_attributes=True)

#Group
class GroupBase(BaseModel):
    title: str
    max_students: int
    status: str = "формируется"
    course_id: int

class GroupCreate(GroupBase):
    pass

class GroupUpdate(BaseModel):
    title: Optional[str] = None
    max_students: Optional[int] = None
    status: Optional[str] = None
    course_id: Optional[int] = None

class Group(GroupBase):
    group_id: int
    model_config = ConfigDict(from_attributes=True)

#TeacherGroup
class TeacherGroupBase(BaseModel):
    teacher_id: int
    group_id: int
    is_active: Optional[str] = "активен"

class TeacherGroupCreate(TeacherGroupBase):
    pass

class TeacherGroupUpdate(BaseModel):
    teacher_id: Optional[int] = None
    group_id: Optional[int] = None
    is_active: Optional[str] = None

class TeacherGroup(TeacherGroupBase):
    teacher_group_id: int
    model_config = ConfigDict(from_attributes=True)

#Lesson
class LessonBase(BaseModel):
    date: str
    status: str
    teacher_id: int
    schedule_id: int
    time: str

class LessonCreate(LessonBase):
    pass

class LessonUpdate(BaseModel):
    date: Optional[str] = None
    status: Optional[str] = None
    teacher_id: Optional[int] = None
    schedule_id: Optional[int] = None
    time: Optional[str] = None

class Lesson(LessonBase):
    lesson_id: int
    model_config = ConfigDict(from_attributes=True)

#Booking
class BookingBase(BaseModel):
    user_id: int
    lesson_id: int
    status: str

class BookingCreate(BookingBase):
    pass

class BookingUpdate(BaseModel):
    user_id: Optional[int] = None
    lesson_id: Optional[int] = None
    status: Optional[str] = None

class Booking(BookingBase):
    booking_id: int
    model_config = ConfigDict(from_attributes=True)

#ProofDocument
class ProofDocumentBase(BaseModel):
    file_url: str
    status: str
    booking_id: int

class ProofDocumentCreate(ProofDocumentBase):
    pass

class ProofDocumentUpdate(BaseModel):
    file_url: Optional[str] = None
    status: Optional[str] = None
    booking_id: Optional[int] = None

class ProofDocument(ProofDocumentBase):
    document_id: int
    model_config = ConfigDict(from_attributes=True)

#StudentBalance
class StudentBalanceBase(BaseModel):
    user_id: int
    course_id: int
    lessons_count: int
    paid_until: Optional[date] = None

class StudentBalanceCreate(StudentBalanceBase):
    pass

class StudentBalanceUpdate(BaseModel):
    user_id: Optional[int] = None
    course_id: Optional[int] = None
    lessons_count: Optional[int] = None
    paid_until: Optional[date] = None

class StudentBalance(StudentBalanceBase):
    balance_id: int
    model_config = ConfigDict(from_attributes=True)
    
#Schedule
class ScheduleBase(BaseModel):
    day_of_week: int
    lesson_type: str
    teacher_id: int
    group_id: int
    start_time: str
    active: Optional[str] = "активно"
    lesson_topic: Optional[str] = None
    dependence: Optional[int] = None

class ScheduleCreate(ScheduleBase):
    pass

class ScheduleUpdate(BaseModel):
    day_of_week: Optional[int] = None
    lesson_type: Optional[str] = None
    teacher_id: Optional[int] = None
    group_id: Optional[int] = None
    start_time: Optional[str] = None
    active: Optional[str] = None
    lesson_topic: Optional[str] = None
    dependence: Optional[int] = None

class Schedule(ScheduleBase):
    schedule_id: int
    model_config = ConfigDict(from_attributes=True)

#user_group
class UserGroupBase(BaseModel):
    user_id: int
    group_id: int

class UserGroupCreate(UserGroupBase):
    pass

class UserGroupUpdate(BaseModel):
    user_id: Optional[int] = None
    group_id: Optional[int] = None

class UserGroup(UserGroupBase):
    user_group_id: int
    model_config = ConfigDict(from_attributes=True)

#Attendance
class AttendanceBase(BaseModel):
    student_id: int
    lesson_id: int
    status: str
    comment: Optional[str] = None

class AttendanceCreate(AttendanceBase):
    pass

class AttendanceUpdate(BaseModel):
    student_id: Optional[int] = None
    lesson_id: Optional[int] = None
    status: Optional[str] = None
    comment: Optional[str] = None

class Attendance(AttendanceBase):
    attendance_id: int
    model_config = ConfigDict(from_attributes=True)

#ManagerCredential
class ManagerCredentialBase(BaseModel):
    user_id: int
    password: str

class ManagerCredentialCreate(ManagerCredentialBase):
    pass

class ManagerCredentialUpdate(BaseModel):
    password: str

class ManagerCredential(BaseModel):
    credential_id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

#BonusLog
class BonusLogBase(BaseModel):
    user_id: int
    course_id: int
    added_bonus: int
    total_bonus: int
    reason: Optional[str] = "Еженедельное начисление"

class BonusLogCreate(BonusLogBase):
    pass

class BonusLog(BonusLogBase):
    bonuslog_id: int
    added_at: datetime
    model_config = ConfigDict(from_attributes=True)