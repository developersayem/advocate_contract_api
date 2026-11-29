from fastapi import APIRouter, UploadFile, File, HTTPException
from bson import ObjectId
from PyPDF2 import PdfReader
import os
import uuid
from config import ALLOWED_EXTENSION, MAX_FILE_SIZE_MB, UPLOAD_DIR
from services.document_parser import extract_text
from models import Contact
from database import contract_collection


router = APIRouter(
    prefix="/contracts",
    tags=["contracts"]
)

@router.post("/upload")
async def upload_contract(
file: UploadFile = File(...)
):
    if file.filename is None:
        raise HTTPException(status_code=400, detail="Uploaded file must have a filename")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext.lstrip(".") not in ALLOWED_EXTENSION:
        raise HTTPException(status_code=400, detail="File type must be pdf or txt format.")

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

    page_count = len(PdfReader(file_path).pages) if ext == ".pdf" else 0

    contract_data = Contact(
        contract_id=uuid.uuid4().hex,
        file_name=unique_name,
        original_name=file.filename,
        text_content=parsed,
        page_count=page_count,
        word_count=len(parsed.split()),
    )

    doc = contract_data.model_dump()
    result = contract_collection.insert_one(doc)
    contract_data.id = str(result.inserted_id)

    return{
        "message": "File uploaded and processed successfully",
        "contract": contract_data.model_dump(),
        "id": contract_data.id
    }


@router.get("/")
async def list_contracts():

    contracts = []
    for doc in contract_collection.find({},{"text_content":0}):
        contract = Contact(**doc)
        contract.id = str(doc["_id"])
        contracts.append(contract.model_dump())

    return{"contracts": contracts}


@router.get("/{contract_id}")
async def get_contract(contract_id: str):

    from bson import ObjectId
    doc = contract_collection.find_one({"_id": ObjectId(contract_id)})
    
    if doc is None and ObjectId.is_valid(contract_id):
        doc = contract_collection.find_one({"_id": ObjectId(contract_id)})

    if not doc:
        raise HTTPException(status_code=404, detail="Contract not found")

    contract = Contact(**doc)
    contract.id = str(doc["_id"])

    return {"contract": contract.model_dump()}