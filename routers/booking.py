#URL-адреса и логика работы с бронированием через API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Booking as BookingModel, User as UserModel, Lesson as LessonModel
from schemas import Booking, BookingCreate, BookingUpdate

router = APIRouter(prefix="/bookings", tags=["Bookings"])

#получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /booking/ - получить список всех бронирований
@router.get("/", response_model=list[Booking])
def read_bookings(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(BookingModel).offset(skip).limit(limit).all()

# GET /booking/{booking_id} - получить одно бронирование занятия по ID
@router.get("/{booking_id}", response_model=Booking)
def read_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(BookingModel).filter(BookingModel.booking_id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return booking

# GET /by-user/{user_id} - получить бронирование занятия по user ID | Обновление от vtra9
@router.get("/by-user/{user_id}", response_model=list[Booking])
def read_booking(user_id: int, db: Session = Depends(get_db)):
    booking = db.query(BookingModel).filter(BookingModel.user_id == user_id).all()
    if not booking:
        raise HTTPException(status_code=404, detail="Пользователь не записан ни на одно занятие")
    return booking

# POST /lesson/ - создать новое бронирование
@router.post("/", response_model=Booking, status_code=201)
def create_booking(booking: BookingCreate, db: Session = Depends(get_db)):
    #проверка существует ли пользователь
    user = db.get(UserModel, booking.user_id)
    if not user:
        raise HTTPException(status_code=400, detail="Пользователь не найден")
    #проверка существует ли занятие
    lesson = db.get(LessonModel, booking.lesson_id)
    if not lesson:
        raise HTTPException(status_code=400, detail="Занятие не найдено")
    db_booking = BookingModel(**booking.model_dump())
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking

# PUT /lesson/{lesson_id} - обновить бронирование по ID
@router.put("/{booking_id}", response_model=BookingUpdate)
def update_booking(booking_id: int, booking: BookingUpdate, db: Session = Depends(get_db)):
    db_booking = db.query(BookingModel).filter(BookingModel.booking_id == booking_id).first()
    if not db_booking:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    #проверка нового user_id
    if booking.user_id:
        user = db.get(UserModel, booking.user_id)
        if not user:
            raise HTTPException(status_code=400, detail="Пользователь не найден")
        db_booking.user_id = booking.user_id
    #проверка нового lesson_id
    if booking.lesson_id:
        lesson = db.get(LessonModel, booking.lesson_id)
        if not lesson:
            raise HTTPException(status_code=400, detail="Занятие не найдено")
        db_booking.lesson_id = booking.lesson_id
    for field, value in booking.model_dump(exclude_unset=True).items():
        if field not in ("user_id", "lesson_id"):
            setattr(db_booking, field, value)
    db.commit()
    db.refresh(db_booking)
    return db_booking

# DELETE /lesson/{booking_id} - удалить бронирование
@router.delete("/{booking_id}", status_code=204)
def delete_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(BookingModel).filter(BookingModel.booking_id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    db.delete(booking)
    db.commit()
    return