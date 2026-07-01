#URL-адреса и логика работы с заданяими менеджера через API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Task as TaskModel, User
from schemas import Task, TaskCreate, TaskUpdate
from authorization import get_current_manager

router = APIRouter(prefix="/task", tags=["Task"])

#получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /tasks - получить все задачи
@router.get("/", response_model=list[Task])
def read_tasks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    tasks = db.query(TaskModel).offset(skip).limit(limit).all()
    return tasks

# GET /tasks/{task_id} - получить задачу по ID
@router.get("/{task_id}", response_model=Task)
def read_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(TaskModel).filter(TaskModel.task_id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return db_task

# POST /tasks - создать новую задачу
@router.post("/", response_model=Task, status_code=201)
def create_task(task: TaskCreate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_task = TaskModel(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

# PUT /tasks/{task_id} - обновить задачу
@router.put("/{task_id}", response_model=TaskUpdate)
def update_task(task_id: int, task: TaskUpdate, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_task = db.query(TaskModel).filter(TaskModel.task_id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    for field, value in task.model_dump(exclude_unset=True).items():
        setattr(db_task, field, value)
    db.commit()
    db.refresh(db_task)
    return db_task

# DELETE /tasks/{task_id} - удалить задачу
@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), current_manager: User = Depends(get_current_manager)):
    db_task = db.query(TaskModel).filter(TaskModel.task_id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    db.delete(db_task)
    db.commit()
    return