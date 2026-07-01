#URL-адреса и логика работы с вязей пользователей и групп через API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models import UserGroup as UserGroupModel, Group, User
from schemas import UserGroup, UserGroupCreate, UserGroupUpdate
from authorization import get_current_manager

router = APIRouter(prefix="/user-groups", tags=["UserGroup"])

#получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /user-groups/ - получить все связи пользователь-группа
@router.get("/", response_model=list[UserGroup])
def read_user_groups(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    user_groups = db.query(UserGroupModel).offset(skip).limit(limit).all()
    return user_groups

# GET /user-groups/{user_group_id} - получить конкретную запись по ID таблицы
@router.get("/{user_group_id}", response_model=UserGroup)
def read_user_group(user_group_id: int, db: Session = Depends(get_db)):
    user_group = db.query(UserGroupModel).filter(UserGroupModel.user_group_id == user_group_id).first()
    if not user_group:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return user_group

# GET /user-groups/by-user/{user_id} - получить все группы пользователя
@router.get("/by-user/{user_id}", response_model=list[UserGroup])
def read_user_courses(user_id: int, db: Session = Depends(get_db)):
    courses = db.query(UserGroupModel).filter(UserGroupModel.user_id == user_id).all()
    if not courses:
        raise HTTPException(status_code=404, detail="Курсы не найдены")
    return courses

# POST /user-groups/ - добавить пользователя в группу
@router.post("/", response_model=UserGroup, status_code=201)
def create_user_group(user_group: UserGroupCreate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_user = db.get(User, user_group.user_id)
    db_group = db.get(Group, user_group.group_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    if not db_group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    #проверка на то есть ли этот пользователь в этой группе
    existing = db.query(UserGroupModel).filter(UserGroupModel.user_id == user_group.user_id, UserGroupModel.group_id == user_group.group_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Пользователь уже состоит в группе")
    db_user_group = UserGroupModel(**user_group.model_dump())
    db.add(db_user_group)
    db.commit()
    db.refresh(db_user_group)
    return db_user_group

#PUT /user-groups/{user_group_id} - обновить запись
@router.put("/{user_group_id}", response_model=UserGroup)
def update_user_group(user_group_id: int, user_group: UserGroupUpdate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_user_group = db.query(UserGroupModel).filter(UserGroupModel.user_group_id == user_group_id).first()
    if not db_user_group:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    #проверка изменился ли group_id
    new_group_id = user_group.group_id
    if new_group_id is not None and new_group_id != db_user_group.group_id:
        db_group = db.query(Group).filter(Group.group_id == new_group_id).first()
        if not db_group:
            raise HTTPException(status_code=404, detail="Группа не найдена")
        #подсчет студентов в новой группе
        current_student_count = db.query(UserGroupModel).filter(UserGroupModel.group_id == new_group_id,UserGroupModel.user_id != db_user_group.user_id).count()
        #проверка на превышение количества студентов
        if current_student_count >= db_group.max_students:
            raise HTTPException(status_code=400,detail=f"Невозможно добавить пользователя: группа заполнена (максимум {db_group.max_students} человек)")
    #обновляются только переданные поля
    for field, value in user_group.model_dump(exclude_unset=True).items():
        setattr(db_user_group, field, value)
    db.commit()
    db.refresh(db_user_group)
    return db_user_group

# DELETE /user-groups/{user_group_id} - удалить запись
@router.delete("/{user_group_id}", status_code=204)
def delete_user_group(user_group_id: int, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_user_group = db.query(UserGroupModel).filter(UserGroupModel.user_group_id == user_group_id).first()
    if not db_user_group:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    db.delete(db_user_group)
    db.commit()
    return

