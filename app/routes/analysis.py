from fastapi import APIRouter, HTTPException
from config import OPENAI_API_KEY
from database import contract_collection, analysis_collection
from bson import ObjectId
from services.analyse_contract import analyse_contract as run_analysis


router = APIRouter(
    prefix="/analysis",
    tags=["analysis"]
)


@router.post("/analyse/{contract_id}")
async def analyse_contract_endpoint(contract_id: str):

    if not OPENAI_API_KEY:
        raise HTTPException(status_code=500, detail="API key is not configured")

    contract = contract_collection.find_one({"_id": ObjectId(contract_id)})

    if not contract:
        raise HTTPException(status_code=404, detail="Contract is not found")

    if not contract.get("text_content"):
        raise HTTPException(status_code=404, detail="Contract has not text content to analyse")

    contract_collection.update_one({"_id":ObjectId(contract_id)},{"$set":{"status":"analyzing"}})

    result = await run_analysis(contract_id, contract["text_content"])

    doc = result.model_dump()
    insert_result = analysis_collection.insert_one(doc)
    result.id = str(insert_result.inserted_id)

    contract_collection.update_one({"_id":ObjectId(contract_id)},{"$set":{"status":"analyzed"}})

    return {
        "message": "Contract analyzed successfully",
        "analysis": result.model_dump (),
        "id": result.id
    }


@router.get("/")
def list_analyses():
    analyses = []

    for doc in analysis_collection.find({}):
        doc["id"] = str(doc.pop("_id"))
        analyses.append(doc)

    return{
        "analyses": analyses
    }


@router.get("/{analysis_id}")
async def get_analysis(analysis_id: str):
    analysis = analysis_collection.find_one({"_id": ObjectId(analysis_id)})

    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    analysis["id"] = str(analysis.pop("_id"))

    return{
        "analysis": analysis
    }

@router.get("/contract/{contract_id}")
def get_all_analysis_for_contract_id(contract_id: str):
    analyses = []
    data = analysis_collection.find({"contract_id": contract_id})

    for doc in data:
        doc["id"] = str(doc.pop("_id"))
        analyses.append(doc)

    return{
        "analyses": analyses
    }