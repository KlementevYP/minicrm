from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy import Table
from .database import Base


class OperatorSource(Base):
    __tablename__ = 'operator_sources'
    id = Column(Integer, primary_key=True)
    operator_id = Column(Integer, ForeignKey('operators.id'))
    source_id = Column(Integer, ForeignKey('sources.id'))
    weight = Column(Integer, nullable=False, default=0)


class Operator(Base):
    __tablename__ = 'operators'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, index=True)
    active = Column(Boolean, default=True)
    capacity = Column(Integer, default=5)

    sources = relationship(
        'OperatorSource', backref='operator', cascade='all, delete-orphan')
    contacts = relationship('Contact', back_populates='operator')


class Source(Base):
    __tablename__ = 'sources'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, index=True)

    operators = relationship(
        'OperatorSource', backref='source', cascade='all, delete-orphan')
    contacts = relationship('Contact', back_populates='source')


class Lead(Base):
    __tablename__ = 'leads'
    id = Column(Integer, primary_key=True)
    external_id = Column(String, unique=True, index=True)

    contacts = relationship('Contact', back_populates='lead')


class Contact(Base):
    __tablename__ = 'contacts'
    id = Column(Integer, primary_key=True)
    lead_id = Column(Integer, ForeignKey('leads.id'))
    source_id = Column(Integer, ForeignKey('sources.id'))
    operator_id = Column(Integer, ForeignKey('operators.id'), nullable=True)
    status = Column(String, default='open')

    lead = relationship('Lead', back_populates='contacts')
    source = relationship('Source', back_populates='contacts')
    operator = relationship('Operator', back_populates='contacts')
