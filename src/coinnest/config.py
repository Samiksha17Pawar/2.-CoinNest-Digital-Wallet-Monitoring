from pathlib import Path
import os
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")
DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH", ROOT_DIR / "data" / "coinnest.db")
)
if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = ROOT_DIR / DATABASE_PATH
FRANKFURTER_BASE_URL = os.getenv(
    "FRANKFURTER_BASE_URL", "https://api.frankfurter.app"
)
FRANKFURTER_TIMEOUT = int(os.getenv("FRANKFURTER_TIMEOUT", "10"))
