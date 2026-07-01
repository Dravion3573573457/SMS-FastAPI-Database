#URL-адреса и логика работы с балансом через API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import StudentBalance as StudentBalanceModel, User as UserModel, Course as CourseModel
from schemas import StudentBalance, StudentBalanceCreate, StudentBalanceUpdate
from authorization import get_current_manager

router = APIRouter(prefix="/studentbalance", tags=["StudentBalance"])

#получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /studentbalance/ - получить список всех балансов
@router.get("/", response_model=list[StudentBalance])
def read_student_balances(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(StudentBalanceModel).offset(skip).limit(limit).all()

# GET /studentbalance/{balance_id} - получить один баланс по ID
@router.get("/{balance_id}", response_model=StudentBalance)
def read_student_balance(balance_id: int, db: Session = Depends(get_db)):
    balance = db.query(StudentBalanceModel).filter(StudentBalanceModel.balance_id == balance_id).first()
    if not balance:
        raise HTTPException(status_code=404, detail="Баланс не найден")
    return balance

# GET /studentbalance/by-user/{user_id} - получить все курсы пользователя | Обновление от vtra9
@router.get("/by-user/{user_id}", response_model=list[StudentBalance])
def read_user_courses(user_id: int, db: Session = Depends(get_db)):
    courses = db.query(StudentBalanceModel).filter(StudentBalanceModel.user_id == user_id).all()
    if not courses:
        raise HTTPException(status_code=404, detail="Курсы не найдены")
    return courses

# POST /studentbalance/ - создать новый баланс
@router.post("/", response_model=StudentBalance, status_code=201)
def create_student_balance(balance: StudentBalanceCreate, db: Session = Depends(get_db), current_manager: UserModel = Depends(get_current_manager)):
    #проверка существует ли пользователь
    user = db.get(UserModel, balance.user_id)
    if not user:
        raise HTTPException(status_code=400, detail="Пользователь не найден")
    #проверка существует ли курс
    course = db.get(CourseModel, balance.course_id)
    if not course:
        raise HTTPException(status_code=400, detail="Курс не найден")
    db_balance = StudentBalanceModel(**balance.model_dump())
    db.add(db_balance)
    db.commit()
    db.refresh(db_balance)
    return db_balance

# PUT /studentbalance/{balance_id} - обновить баланс по ID
@router.put("/{balance_id}", response_model=StudentBalanceUpdate)
def update_student_balance(balance_id: int, balance: StudentBalanceUpdate, db: Session = Depends(get_db)):
    db_balance = db.query(StudentBalanceModel).filter(StudentBalanceModel.balance_id == balance_id).first()
    if not db_balance:
        raise HTTPException(status_code=404, detail="Баланс не найден")
    #проверка нового user_id
    if balance.user_id:
        user = db.get(UserModel, balance.user_id)
        if not user:
            raise HTTPException(status_code=400, detail="Пользователь не найден")
        db_balance.user_id = balance.user_id
    #проверка нового course_id
    if balance.course_id:
        course = db.get(CourseModel, balance.course_id)
        if not course:
            raise HTTPException(status_code=400, detail="Курс не найден")
        db_balance.course_id = balance.course_id
    for field, value in balance.model_dump(exclude_unset=True).items():
        if field not in ("user_id", "course_id"):
            setattr(db_balance, field, value)
    db.commit()
    db.refresh(db_balance)
    return db_balance

# DELETE /studentbalance/{balance_id} - удалить баланс
@router.delete("/{balance_id}", status_code=204)
def delete_student_balance(balance_id: int, db: Session = Depends(get_db), current_manager: UserModel = Depends(get_current_manager)):
    balance = db.query(StudentBalanceModel).filter(StudentBalanceModel.balance_id == balance_id).first()
    if not balance:
        raise HTTPException(status_code=404, detail="Баланс не найден")
    db.delete(balance)
    db.commit()
    return