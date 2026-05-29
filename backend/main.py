import os
import uuid
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from fastapi import FastAPI, UploadFile, File as FastAPIFile, Depends, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from prometheus_fastapi_instrumentator import Instrumentator

from database import get_db, engine, Base, SessionLocal
import models

# Ensure tables exist (for MVP, normally use Alembic)
models.Base.metadata.create_all(bind=engine)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def cleanup_expired_files():
    while True:
        try:
            db = SessionLocal()
            now = datetime.utcnow()
            expired_files = db.query(models.File).filter(models.File.expiry_time < now).all()
            for file_record in expired_files:
                file_path = os.path.join(UPLOAD_DIR, file_record.stored_name)
                if os.path.exists(file_path):
                    os.remove(file_path)
                db.delete(file_record)
            db.commit()
            db.close()
        except Exception as e:
            print(f"Error in cleanup task: {e}")
        
        await asyncio.sleep(3600)  # Check every hour

@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(cleanup_expired_files())
    yield
    task.cancel()

app = FastAPI(title="File Sharing API", lifespan=lifespan)

# Setup metrics
Instrumentator().instrument(app).expose(app)

# Setup static and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/upload")
async def upload_file(file: UploadFile = FastAPIFile(...), db: Session = Depends(get_db)):
    try:
        # Generate UUID for storage
        file_id = uuid.uuid4()
        stored_name = f"{file_id}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, stored_name)

        # Save file to disk
        with open(file_path, "wb") as buffer:
            while content := file.file.read(1024 * 1024):  # Read in 1MB chunks
                buffer.write(content)

        # Create DB record
        now = datetime.utcnow()
        expiry = now + timedelta(hours=24) # Default 24 hours
        
        db_file = models.File(
            id=file_id,
            original_name=file.filename,
            stored_name=stored_name,
            upload_time=now,
            expiry_time=expiry
        )
        db.add(db_file)
        db.commit()
        db.refresh(db_file)

        return {"id": str(db_file.id), "original_name": db_file.original_name, "expiry": db_file.expiry_time}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/file/{file_id}")
async def download_file(file_id: str, db: Session = Depends(get_db)):
    try:
        file_uuid = uuid.UUID(file_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid File ID format")

    db_file = db.query(models.File).filter(models.File.id == file_uuid).first()
    if not db_file:
        raise HTTPException(status_code=404, detail="File not found")

    if datetime.utcnow() > db_file.expiry_time:
        raise HTTPException(status_code=410, detail="File has expired")

    file_path = os.path.join(UPLOAD_DIR, db_file.stored_name)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File on disk not found")

    # Increment download count
    db_file.download_count += 1
    db.commit()

    return FileResponse(path=file_path, filename=db_file.original_name)
