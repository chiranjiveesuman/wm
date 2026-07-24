from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.core.security import get_current_user
from app.models.user import User
from app.services.file_storage import save_upload

router = APIRouter(prefix="/api/uploads", tags=["Uploads"])


@router.post("/")
def upload_file(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    if not file.filename:
        raise HTTPException(400, "No file provided")
    allowed = {"jpg", "jpeg", "png", "gif", "pdf", "doc", "docx", "xlsx", "csv", "mp3", "mp4", "ogg", "webp", "txt"}
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in allowed:
        raise HTTPException(400, f"File type .{ext} not allowed")
    path = save_upload(file.file, file.filename, subdir=f"user_{current_user.id}")
    return {"url": path, "filename": file.filename}
