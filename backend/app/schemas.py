from pydantic import BaseModel
from typing import Optional


class TemplateCreate(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    html: str
    css: Optional[str] = None


class TemplateUpdate(BaseModel):
    name: Optional[str]
    description: Optional[str]
    html: Optional[str]
    css: Optional[str]


class TemplateOut(BaseModel):
    id: str
    name: str
    description: Optional[str] = None

    class Config:
        orm_mode = True


class ResumeCreate(BaseModel):
    id: str
    template_id: str


class ResumeOut(BaseModel):
    id: str
    original_filename: str
    template_id: Optional[str]

    class Config:
        orm_mode = True
