from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from authorization import authenticate_manager, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES, get_db, get_current_manager
from models import User as UserModel

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/token")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(),db: Session = Depends(get_db)):
    user = authenticate_manager(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.user_id)}
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/auth-test")
def auth_test(current_manager: UserModel = Depends(get_current_manager)):
    return {"message": "ok"}