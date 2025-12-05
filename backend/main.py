from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from . import models, schemas, crud
from .database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mini CRM Distributor")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/operators/", response_model=schemas.OperatorRead)
def create_operator(op: schemas.OperatorCreate, db: Session = Depends(get_db)):
    return crud.create_operator(db, op)


@app.get("/operators/", response_model=List[schemas.OperatorRead])
def list_operators(db: Session = Depends(get_db)):
    return crud.list_operators(db)


@app.patch("/operators/{operator_id}", response_model=schemas.OperatorRead)
def update_operator(operator_id: int, op: schemas.OperatorCreate, db: Session = Depends(get_db)):
    model = crud.get_operator(db, operator_id)
    if not model:
        raise HTTPException(status_code=404, detail="operator not found")

    model.name = op.name
    model.active = op.active
    model.capacity = op.capacity

    db.add(model)
    db.commit()
    db.refresh(model)
    return model


@app.post("/sources/", response_model=schemas.SourceRead)
def create_source(src: schemas.SourceCreate, db: Session = Depends(get_db)):
    return crud.create_source(db, src)


@app.post("/sources/{source_id}/assigns")
def assign_operators(source_id: int, assigns: List[schemas.OperatorSourceAssign], db: Session = Depends(get_db)):
    source = crud.assign_operators_to_source(db, source_id, assigns)
    if not source:
        raise HTTPException(status_code=404, detail="source not found")
    return {"ok": True}


@app.post("/contacts/", response_model=schemas.ContactRead)
def register_contact(data: schemas.ContactCreate, db: Session = Depends(get_db)):
    src = crud.get_source(db, data.source_id)
    if not src:
        raise HTTPException(status_code=404, detail="source not found")

    try:
        contact = crud.create_contact(
            db, data.external_id, data.source_id, payload=(data.payload or {}))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    db.refresh(contact)
    return contact


@app.get("/leads/", response_model=List[schemas.LeadRead])
def get_leads(db: Session = Depends(get_db)):
    return crud.list_leads(db)


@app.get("/contacts/")
def get_contacts(db: Session = Depends(get_db)):
    return crud.list_contacts(db)


@app.get("/distribution/summary")
def distribution_summary(db: Session = Depends(get_db)):
    from sqlalchemy import func
    q = (
        db.query(
            models.Source.name.label("source"),
            models.Operator.name.label("operator"),
            func.count(models.Contact.id).label("cnt")
        )
        .join(models.Contact, models.Source.id == models.Contact.source_id)
        .outerjoin(models.Operator, models.Operator.id == models.Contact.operator_id)
        .group_by(models.Source.id, models.Operator.id)
    )

    return [
        {"source": r.source, "operator": r.operator, "count": r.cnt}
        for r in q.all()
    ]
