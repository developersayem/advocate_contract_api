from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import uuid
from config import ALLOWED_EXTENSION, MAX_FILE_SIZE_MB, UPLOAD_DIR
from services.document_parser import extract_text


router = APIRouter(
    prefix="/contracts",
    tags=["contracts"]
)

@router.post("upload")
async def upload_contract(
file: UploadFile = File(...)
):
    if file.filename is None:
        raise HTTPException(status_code=400, detail="Uploaded file must have a filename")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSION:
        raise  HTTPException(status_code=400, detail="File type must be pdf or txt formate.")

    content = await file.read()

    size_mb = len(content) / (1024* 1024)

    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(status_code=400, detail="File size exceeds the maximum file size is 10 mb.")

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    unique_name = f"{uuid.uuid4().hex}{ext}"

    file_path = os.path.join(UPLOAD_DIR, unique_name)

    with open(file_path, "wb") as f :
        f.write(content)

    parsed = extract_text(file_path)