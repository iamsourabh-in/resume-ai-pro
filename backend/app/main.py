from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, FileResponse
import os
from . import llm, pdf_utils
from jinja2 import Template as JinjaTemplate
from .db import get_db
from . import models
from . import schemas
from fastapi import Depends
from sqlalchemy.orm import Session
from . import storage
from uuid import uuid4

app = FastAPI(title="Resume AI Backend")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/templates")
async def list_templates():
    # simple list using DB
    db = next(get_db())
    rows = db.query(models.Template).all()
    return [schemas.TemplateOut.from_orm(r) for r in rows]


@app.post("/upload")
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(lambda: next(get_db()))):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")
    contents = await file.read()
    text = pdf_utils.extract_text_from_pdf_bytes(contents)
    resume_id = str(uuid4())
    r = models.Resume(
        id=resume_id,
        original_filename=file.filename,
        extracted_text=text,
        rewritten_text=None,
        storage_path=None,
        template_id=None
    )
    db.add(r)
    db.commit()
    return {
        "resume_id": resume_id,
        "filename": file.filename,
        "extracted_text_preview": text[:1000]
    }


@app.post("/rewrite")
async def rewrite_resume(
    resume_id: str,
    style: str = "professional",
    db: Session = Depends(lambda: next(get_db()))
):
    r = db.query(models.Resume).filter(models.Resume.id == resume_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="resume not found")

    # Generate embedding
    embedding = llm.generate_embedding(r.extracted_text)

    # Rewrite with LLM using style
    prompt = f"Rewrite this resume in a {style} style:\n\n{r.extracted_text}"
    rewritten = llm.rewrite_text(prompt)

    # Store rewritten and embedding
    r.rewritten_text = rewritten
    r.embedding = embedding
    db.add(r)
    db.commit()

    return {"resume_id": resume_id, "rewritten": rewritten, "embedding": embedding}


@app.post("/generate_pdf")
async def generate_pdf_from_html(html: str):
    out_path = pdf_utils.html_to_pdf_bytes(html)
    return FileResponse(out_path, media_type='application/pdf', filename='resume.pdf')


@app.get('/templates/{template_id}')
async def get_template(template_id: str, db: Session = Depends(lambda: next(get_db()))):
    t = db.query(models.Template).filter(models.Template.id == template_id).first()
    if not t:
        raise HTTPException(status_code=404, detail='template not found')
    return schemas.TemplateOut.from_orm(t)


@app.post('/render')
async def render_resume_to_html(template_id: str, name: str = '', contact: str = '', content: str = ''):
    db = next(get_db())
    t = db.query(models.Template).filter(models.Template.id == template_id).first()
    if not t:
        raise HTTPException(status_code=404, detail='template not found')
    tpl = JinjaTemplate(t.html)
    rendered = tpl.render(name=name, contact=contact, content=content)
    if t.css:
        rendered = f"<style>{t.css}</style>\n" + rendered
    return JSONResponse({"html": rendered})



# Resume processing: upload -> extract -> rewrite -> render -> generate -> store
@app.post('/resumes')
async def process_resume(file: UploadFile = File(...), template_id: str = '', db: Session = Depends(lambda: next(get_db()))):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail='only pdf accepted')
    contents = await file.read()
    extracted = pdf_utils.extract_text_from_pdf_bytes(contents)
    rewritten = llm.rewrite_text(extracted)
    # render
    t = db.query(models.Template).filter(models.Template.id == template_id).first()
    if not t:
        raise HTTPException(status_code=404, detail='template not found')
    tpl = JinjaTemplate(t.html)
    rendered = tpl.render(name=file.filename, contact='', content=rewritten)
    if t.css:
        rendered = f"<style>{t.css}</style>\n" + rendered
    pdf_path = pdf_utils.html_to_pdf_bytes(rendered)
    stored_path = storage.save_pdf_bytes(open(pdf_path, 'rb').read(), filename=file.filename)
    resume_id = str(uuid4())
    r = models.Resume(id=resume_id, original_filename=file.filename, extracted_text=extracted, rewritten_text=rewritten, storage_path=stored_path, template_id=template_id)
    db.add(r)
    db.commit()
    return {"resume_id": resume_id}


@app.get('/resumes/{resume_id}/download')
async def download_resume(resume_id: str, template_id: str, db: Session = Depends(lambda: next(get_db()))):
    r = db.query(models.Resume).filter(models.Resume.id == resume_id).first()
    if not r:
        raise HTTPException(status_code=404, detail='resume not found')
    if r.template_id != template_id:
        raise HTTPException(status_code=400, detail='template_id mismatch')
    return FileResponse(r.storage_path, media_type='application/pdf', filename=f"{r.id}.pdf")



# Template CRUD endpoints
@app.post('/templates')
async def create_template(payload: schemas.TemplateCreate, db: Session = Depends(lambda: next(get_db()))):
    exists = db.query(models.Template).filter(models.Template.id == payload.id).first()
    if exists:
        raise HTTPException(status_code=400, detail='template id already exists')
    t = models.Template(id=payload.id, name=payload.name, description=payload.description, html=payload.html, css=payload.css)
    db.add(t)
    db.commit()
    return {"id": t.id}


@app.put('/templates/{template_id}')
async def update_template(template_id: str, payload: schemas.TemplateUpdate, db: Session = Depends(lambda: next(get_db()))):
    t = db.query(models.Template).filter(models.Template.id == template_id).first()
    if not t:
        raise HTTPException(status_code=404, detail='template not found')
    for field, value in payload.dict(exclude_unset=True).items():
        setattr(t, field, value)
    db.add(t)
    db.commit()
    return {"id": t.id}


@app.delete('/templates/{template_id}')
async def delete_template(template_id: str, db: Session = Depends(lambda: next(get_db()))):
    t = db.query(models.Template).filter(models.Template.id == template_id).first()
    if not t:
        raise HTTPException(status_code=404, detail='template not found')
    db.delete(t)
    db.commit()
    return {"deleted": template_id}
