import os
from pathlib import Path

def load_dotenv():
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return False

    with env_path.open("r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")

            if key and key not in os.environ:
                os.environ[key] = value

    return True

# Load environment variables from .env file
load_dotenv()

# Project root folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Folder paths
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "db"

# Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Model names
EMBEDDING_MODEL = "models/gemini-embedding-001"
GENERATION_MODEL = "gemini-2.5-flash"
# Chunk settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Retrieval setting
TOP_K = 5

# Chroma collection name
COLLECTION_NAME = "bookexpert_documents"


def validate_config():
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing. Please add it in the .env file.")

    if not DATA_DIR.exists():
        raise FileNotFoundError("data folder not found.")

    if not DB_DIR.exists():
        DB_DIR.mkdir(parents=True, exist_ok=True)

    return True