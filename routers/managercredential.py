from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from passlib.context import CryptContext

from database import SessionLocal
from models import ManagerCredential as ManagerCredentialModel, User
from schemas import ManagerCredential, ManagerCredentialCreate, ManagerCredentialUpdate
from authorization import get_current_manager

#настройка хеширования
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

router = APIRouter(prefix="/managercredential", tags=["ManagerCredential"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# GET /managercredential/ - вывод всех учеток (без паролей)
@router.get("/", response_model=List[ManagerCredential])
def read_manager_credentials(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    return db.query(ManagerCredentialModel).offset(skip).limit(limit).all()

# GET /managercredential/{id} - вывод учетки по ID
@router.get("/{credential_id}", response_model=ManagerCredential)
def read_manager_credential(credential_id: int, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    cred = db.query(ManagerCredentialModel).filter(ManagerCredentialModel.credential_id == credential_id).first()
    if not cred:
        raise HTTPException(status_code=404, detail="Учетные данные не найдены")
    return cred

# POST /managercredential/ - создать учетку
@router.post("/", response_model=ManagerCredential, status_code=201)
def create_manager_credential(cred: ManagerCredentialCreate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    #проверка что пользователь существует и является менеджером (role_id=1)
    user = db.query(User).filter(User.user_id == cred.user_id, User.role_id == 1).first()
    if not user:
        raise HTTPException(status_code=400, detail="Пользователь не найден или не является менеджером")
    #проверка что учетка уже существует
    existing = db.query(ManagerCredentialModel).filter(ManagerCredentialModel.user_id == cred.user_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Учетные данные для этого менеджера уже существуют")
    #хеширование пароля
    hashed_password = get_password_hash(cred.password)
    db_cred = ManagerCredentialModel(
        user_id=cred.user_id,
        password_hash=hashed_password
    )
    db.add(db_cred)
    db.commit()
    db.refresh(db_cred)
    return db_cred

# PUT /managercredential/{id} - обновить пароль
@router.put("/{credential_id}", response_model=ManagerCredential)
def update_manager_credential(credential_id: int, cred: ManagerCredentialUpdate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_cred = db.query(ManagerCredentialModel).filter(ManagerCredentialModel.credential_id == credential_id).first()
    if not db_cred:
        raise HTTPException(status_code=404, detail="Учетные данные не найдены")
    #обновление хэша пароля
    db_cred.password_hash = get_password_hash(cred.password)
    db.commit()
    db.refresh(db_cred)
    return db_cred

# POST /verify-password сравнение пароля, отправленного с бота, с хешем на сервере
@router.post("/verify-password")
def verify_manager_password(user_id: int, password: str, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    cred = db.query(ManagerCredentialModel).filter(ManagerCredentialModel.user_id == user_id).first()
    if not cred:
        raise HTTPException(status_code=404, detail="Учетные данные не найдены")
    if verify_password(password, cred.password_hash):
        return {"valid": True, "message": "Пароль верный"}
    else:
        return {"valid": False, "message": "Неверный пароль"}

# DELETE /managercredential/{id} - удаление учетки
@router.delete("/{credential_id}", status_code=204)
def delete_manager_credential(credential_id: int, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_cred = db.query(ManagerCredentialModel).filter(ManagerCredentialModel.credential_id == credential_id).first()
    if not db_cred:
        raise HTTPException(status_code=404, detail="Учетные данные не найдены")
    db.delete(db_cred)
    db.commit()
    return