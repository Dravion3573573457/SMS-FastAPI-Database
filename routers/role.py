#URL-адреса и логика работы с ролями через API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Role as RoleModel, User
from schemas import Role, RoleCreate, RoleUpdate
from authorization import get_current_manager

router = APIRouter(prefix="/role", tags=["Role"])

#получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /role/ - получить список всех ролей
@router.get("/", response_model=list[Role])
def read_roles(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(RoleModel).offset(skip).limit(limit).all()

# GET /role/{role_id} - получить одну роль по ID
@router.get("/{role_id}", response_model=Role)
def read_role(role_id: int, db: Session = Depends(get_db)):
    role = db.query(RoleModel).filter(RoleModel.role_id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Роль не найдена")
    return role

# POST /role/ - создать новую роль
@router.post("/", response_model=Role, status_code=201)
def create_role(role: RoleCreate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    #проверка существует ли уже такая роль
    db_role = db.query(RoleModel).filter(RoleModel.name == role.name).first()
    if db_role:
        raise HTTPException(status_code=400, detail="Роль с таким именем уже существует")
    db_role = RoleModel(**role.model_dump())
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role

# PUT /role/{role_id} - обновить роль по ID
@router.put("/{role_id}", response_model=RoleUpdate)
def update_role(role_id: int, role: RoleUpdate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_role = db.query(RoleModel).filter(RoleModel.role_id == role_id).first()
    if not db_role:
        raise HTTPException(status_code=404, detail="Роль не найдена")
    if role.name:
        #прроверка не занято ли это имя другой ролью
        existing_role = db.query(RoleModel).filter(RoleModel.name == role.name).first()
        if existing_role and existing_role.role_id != role_id:
            raise HTTPException(status_code=400, detail="Роль с таким именем уже существует")
        db_role.name = role.name
    db.commit()
    db.refresh(db_role)
    return db_role

# DELETE /role/{role_id} - удалить роль
@router.delete("/{role_id}", status_code=204)
def delete_role(role_id: int, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    role = db.query(RoleModel).filter(RoleModel.role_id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Роль не найдена")
    #прроверка есть ли пользователи с этой ролью
    if role.users:
        raise HTTPException(
            status_code=400,
            detail="Невозможно удалить роль: существуют пользователи, связанные с этой ролью"
        )
    db.delete(role)
    db.commit()
    return