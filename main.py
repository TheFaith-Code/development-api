from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Contact Book API")

class Contact(BaseModel):
    id: int
    name: str
    email: str
    phone: str



# In-memory storage
contacts: List[Contact] = []

@app.post("/contacts", response_model=Contact)
def create_contact(contact: Contact):
    if any(c.id == contact.id for c in contacts):
        raise HTTPException(status_code=400, detail="Contact with this ID already exists")
    contacts.append(contact)
    return contact

@app.get("/contacts", response_model=List[Contact])
def get_contacts():
    return contacts

@app.get("/contacts/{contact_id}", response_model=Contact)
def get_contact(contact_id: int):
    for contact in contacts:
        if contact.id == contact_id:
            return contact
    raise HTTPException(status_code=404, detail="Contact not found")

@app.put("/contacts/{contact_id}", response_model=Contact)
def update_contact(contact_id: int, updated: Contact):
    for i, contact in enumerate(contacts):
        if contact.id == contact_id:
            contacts[i] = updated
            return updated
    raise HTTPException(status_code=404, detail="Contact not found")

@app.delete("/contacts/{contact_id}")
def delete_contact(contact_id: int):
    for i, contact in enumerate(contacts):
        if contact.id == contact_id:
            contacts.pop(i)
            return {"message": "Contact deleted"}
    raise HTTPException(status_code=404, detail="Contact not found")