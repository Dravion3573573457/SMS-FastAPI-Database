#URL-адреса и логика работы с бронированием через API
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import ProofDocument as ProofDocumentModel, Booking as BookingModel
from schemas import ProofDocument, ProofDocumentCreate, ProofDocumentUpdate

router = APIRouter(prefix="/proof-documents", tags=["ProofDocuments"])

#получение сессии бд
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# GET /proofdocument/ - получить список всех документов
@router.get("/", response_model=list[ProofDocument])
def read_proof_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(ProofDocumentModel).offset(skip).limit(limit).all()

# GET /proofdocument/{document_id} - получить один документ по ID
@router.get("/{document_id}", response_model=ProofDocument)
def read_proof_document(document_id: int, db: Session = Depends(get_db)):
    document = db.query(ProofDocumentModel).filter(ProofDocumentModel.document_id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    return document

# POST /proofdocument/ - создать новый документ
@router.post("/", response_model=ProofDocument, status_code=201)
def create_proof_document(document: ProofDocumentCreate, db: Session = Depends(get_db)):
    #проверка существует ли запись
    booking = db.get(BookingModel, document.booking_id)
    if not booking:
        raise HTTPException(status_code=400, detail="Запись не найдена")
    db_document = ProofDocumentModel(**document.model_dump())
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document

# PUT /proofdocument/{document_id} - обновить документ по ID
@router.put("/{document_id}", response_model=ProofDocumentUpdate)
def update_proof_document(document_id: int, document: ProofDocumentUpdate, db: Session = Depends(get_db)):
    db_document = db.query(ProofDocumentModel).filter(ProofDocumentModel.document_id == document_id).first()
    if not db_document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    #проверка нового booking_id если есть
    if document.booking_id:
        booking = db.query(BookingModel).get(document.booking_id)
        if not booking:
            raise HTTPException(status_code=400, detail="Запись не найдена")
        db_document.booking_id = document.booking_id
    for field, value in document.model_dump(exclude_unset=True).items():
        if field != "booking_id":
            setattr(db_document, field, value)
    db.commit()
    db.refresh(db_document)
    return db_document

# DELETE /proofdocument/{document_id} - удалить документ
@router.delete("/{document_id}", status_code=204)
def delete_proof_document(document_id: int, db: Session = Depends(get_db)):
    document = db.query(ProofDocumentModel).filter(ProofDocumentModel.document_id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    db.delete(document)
    db.commit()
    return