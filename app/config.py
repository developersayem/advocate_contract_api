from dotenv import load_dotenv
import os

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")

ALLOWED_EXTENSION = ["pdf", "txt"]

MAX_FILE_SIZE_MB = 10

UPLOAD_DIR = "uploads"