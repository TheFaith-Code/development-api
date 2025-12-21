from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, ConfigDict
from typing import List, Annotated

from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from sqlalchemy.exc import IntegrityError

SQLALCHEMY_DATABASE_URL = "sqlite:///./contacts.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

DBSession = Annotated[Session, Depends(get_db)]

class ContactDB(Base):
    __tablename__ = "contacts"

    # We use primary_key=True and let the DB handle ID generation (auto-increment)
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String)

Base.metadata.create_all(bind=engine)

class ContactCreate(BaseModel):
    name: str
    email: str
    phone: str

class Contact(ContactCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

app = FastAPI(title="Contact Book API")

@app.post("/contacts", response_model=Contact)
def create_contact(contact: ContactCreate, db: DBSession):
    db_contact = ContactDB(**contact.model_dump())
    try:
        db.add(db_contact)
        db.commit()
        db.refresh(db_contact)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="A Contact with this e-mail already exists")
    return db_contact

@app.get("/contacts", response_model=List[Contact])
def get_contacts(db: DBSession):
    return db.query(ContactDB).all()

@app.get("/contacts/{contact_id}", response_model=Contact)
def get_contact(contact_id: int, db: DBSession):
    contact = db.query(ContactDB).filter(ContactDB.id == contact_id).first()
    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    return contact
    
@app.put("/contacts/{contact_id}", response_model=Contact)
def update_contact(contact_id: int, updated_contact: ContactCreate, db: DBSession):
    db_contact = db.query(ContactDB).filter(ContactDB.id == contact_id).first()
    if db_contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    for k, v in updated_contact.model_dump(exclude_unset=True).items():
        setattr(db_contact, k, v)
    try:
        db.commit()
        db.refresh(db_contact)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Update failed: Email already exists")
    return db_contact

@app.delete("/contacts/{contact_id}", status_code=204)
def delete_contact(contact_id: int, db: DBSession):
    db_contact = db.query(ContactDB).filter(ContactDB.id == contact_id).first()
    if db_contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    db.delete(db_contact)
    db.commit()
    return
