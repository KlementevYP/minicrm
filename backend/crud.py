from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, schemas
import random
from typing import List, Optional


def get_or_create_lead(db: Session, external_id: str):
    lead = db.query(models.Lead).filter(
        models.Lead.external_id == external_id).first()
    if lead:
        return lead, False
    lead = models.Lead(external_id=external_id)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead, True


def create_operator(db: Session, op: schemas.OperatorCreate):
    model = models.Operator(
        name=op.name, active=op.active, capacity=op.capacity)
    db.add(model)
    db.commit()
    db.refresh(model)
    return model


def list_operators(db: Session):
    return db.query(models.Operator).all()


def get_operator(db: Session, operator_id: int):
    return db.query(models.Operator).filter(models.Operator.id == operator_id).first()


def create_source(db: Session, src: schemas.SourceCreate):
    model = models.Source(name=src.name)
    db.add(model)
    db.commit()
    db.refresh(model)
    return model


def get_source(db: Session, source_id: int):
    return db.query(models.Source).filter(models.Source.id == source_id).first()


def assign_operators_to_source(db: Session, source_id: int, assigns: List[schemas.OperatorSourceAssign]):
    source = get_source(db, source_id)
    if not source:
        return None

    db.query(models.OperatorSource).filter(
        models.OperatorSource.source_id == source_id).delete()
    db.commit()
    for a in assigns:
        os = models.OperatorSource(
            operator_id=a.operator_id, source_id=source_id, weight=a.weight)
        db.add(os)
    db.commit()
    return source


def operator_active_count(db: Session, operator_id: int) -> int:
    cnt = db.query(func.count(models.Contact.id)).filter(
        models.Contact.operator_id == operator_id, models.Contact.status == 'open').scalar()
    return cnt or 0


def select_operator_for_source(db: Session, source_id: int) -> Optional[models.Operator]:
    assignments = db.query(models.OperatorSource).filter(
        models.OperatorSource.source_id == source_id).all()
    if not assignments:
        return None
    avail = []
    for a in assignments:
        op = db.query(models.Operator).filter(
            models.Operator.id == a.operator_id).first()
        if not op:
            continue
        if not op.active:
            continue
        active_count = operator_active_count(db, op.id)
        if active_count >= op.capacity:
            continue
        avail.append((op, a.weight))

    if not avail:
        return None
    total = sum(w for (_, w) in avail)
    r = random.uniform(0, total)
    upto = 0
    for op, w in avail:
        upto += w
        if r <= upto:
            return op
    return avail[-1][0]


def create_contact(db: Session, external_id: str, source_id: int, payload: dict = None):
    lead, created = get_or_create_lead(db, external_id)
    source = get_source(db, source_id)
    if not source:
        raise ValueError('source not found')
    operator = select_operator_for_source(db, source_id)
    contact = models.Contact(lead_id=lead.id, source_id=source_id, operator_id=(
        operator.id if operator else None), status='open')
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


def list_leads(db: Session):
    return db.query(models.Lead).all()


def list_contacts(db: Session):
    return db.query(models.Contact).all()
