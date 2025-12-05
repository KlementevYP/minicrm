from pydantic import BaseModel
from typing import Optional, List


class OperatorBase(BaseModel):
    name: str
    active: Optional[bool] = True
    capacity: Optional[int] = 5


class OperatorCreate(OperatorBase):
    pass


class OperatorRead(OperatorBase):
    id: int

    class Config:
        orm_mode = True


class SourceBase(BaseModel):
    name: str


class SourceCreate(SourceBase):
    pass


class SourceRead(SourceBase):
    id: int

    class Config:
        orm_mode = True


class LeadCreate(BaseModel):
    external_id: str


class LeadRead(BaseModel):
    id: int
    external_id: str

    class Config:
        orm_mode = True


class ContactCreate(BaseModel):
    external_id: str
    source_id: int
    payload: Optional[dict] = None


class ContactRead(BaseModel):
    id: int
    lead: LeadRead
    source: SourceRead
    operator: Optional[OperatorRead] = None
    status: str

    class Config:
        orm_mode = True


class OperatorSourceAssign(BaseModel):
    operator_id: int
    weight: int
