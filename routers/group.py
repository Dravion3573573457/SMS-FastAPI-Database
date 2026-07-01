#URL-адреса и логика работы с группами через API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Group as GroupModel, Course as CourseModel, User
from schemas import Group, GroupCreate, GroupUpdate
from authorization import get_current_manager

router = APIRouter(prefix="/groups", tags=["Groups"])

#получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /group/ - получить список всех групп
@router.get("/", response_model=list[Group])
def read_groups(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    groups = db.query(GroupModel).offset(skip).limit(limit).all()
    return groups

# GET /group/{group_id} - получить одну группу по ID
@router.get("/{group_id}", response_model=Group)
def read_group(group_id: int, db: Session = Depends(get_db)):
    group = db.query(GroupModel).filter(GroupModel.group_id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    return group

# POST /group/ - создать новую группу
@router.post("/", response_model=Group, status_code=201)
def create_group(group: GroupCreate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_group = GroupModel(**group.model_dump())
    db.add(db_group)
    db.commit()
    db.refresh(db_group)
    return db_group

# PUT /group/{group_id} - обновить группу
@router.put("/{group_id}", response_model=GroupUpdate)
def update_group(group_id: int, group: GroupUpdate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_group = db.query(GroupModel).filter(GroupModel.group_id == group_id).first()
    if not db_group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    #если обновляется course_id то проверяем его наличие
    if group.course_id:
        course = db.get(CourseModel, group.course_id)
        if not course:
            raise HTTPException(status_code=400, detail="Курс не найден")
        db_group.course_id = group.course_id
    for field, value in group.model_dump(exclude_unset=True).items():
        if field != "course_id":
            setattr(db_group, field, value)
    db.commit()
    db.refresh(db_group)
    return db_group

# DELETE /group/{group_id} - удалить группу
@router.delete("/{group_id}", status_code=204)
def delete_group(group_id: int, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    group = db.query(GroupModel).filter(GroupModel.group_id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    db.delete(group)
    db.commit()
    return