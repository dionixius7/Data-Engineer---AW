"""
app/models/base.py
==================
Shared declarative base for all SQLAlchemy ORM models.
Import Base from here; never create a new one in individual model files.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
