from sqlalchemy import Column, String, Text
from sqlalchemy.types import JSON
from .db import Base


class Template(Base):
    __tablename__ = 'templates'
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    html = Column(Text, nullable=False)
    css = Column(Text, nullable=True)


class Resume(Base):
    __tablename__ = 'resumes'
    id = Column(String, primary_key=True, index=True)
    original_filename = Column(String, nullable=False)
    extracted_text = Column(Text, nullable=True)
    rewritten_text = Column(Text, nullable=True)
    storage_path = Column(String, nullable=True)
    template_id = Column(String, nullable=True)
    embedding = Column(JSON, nullable=True)
