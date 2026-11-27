from pymongo import MongoClient
from config import MONGODB_URI


client = MongoClient(MONGODB_URI)

db = client.get_database() # get the default database form the URI


# Collections

contract_collection = db["contracts"]
analysis_collection = db["analysis"]

# Init db and create collections

def init_db():
    contract_collection.create_index("contract_id", unique=True)
    analysis_collection.create_index("analysis_id", unique=True)