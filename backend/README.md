Backend for Resume AI - FastAPI

Setup (Python 3.10+)

1. Create virtualenv and activate

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run development server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Environment variables
- `OPENAI_API_KEY` - (optional) API key for OpenAI
- `OLLAMA_URL` - (optional) URL for local Ollama server
- `DATABASE_URL` - Database connection string; defaults to `sqlite:///./dev.db` when not set

Database initialization

```bash
# create tables and load example template
python -m app.create_tables
```

Alembic migrations

1. Initialize and run migrations (after installing alembic):

```bash
alembic -c alembic.ini upgrade head
```

2. To create an autogenerate migration after model changes:

```bash
alembic -c alembic.ini revision --autogenerate -m "describe change"
alembic -c alembic.ini upgrade head
```


Template CRUD examples

- Create template:

```bash
curl -X POST http://localhost:8000/templates -H "Content-Type: application/json" -d '{"id":"simple-1","name":"Simple","description":"Simple template","html":"<html><body>{{ content }}</body></html>","css":""}'
```

- Get template list:

```bash
curl http://localhost:8000/templates
```

Resume processing (end-to-end)

- Upload and process a resume (returns `resume_id`):

```bash
curl -F "file=@/path/to/resume.pdf" "http://localhost:8000/resumes?template_id=classic-1"
```

- Download processed resume (requires same `template_id` used when creating):

```bash
curl "http://localhost:8000/resumes/<resume_id>/download?template_id=classic-1" -o out.pdf
```



Docker

```bash
docker build -t resume-ai-backend .
docker run -p 8000:8000 -e OPENAI_API_KEY=your_key resume-ai-backend
```
