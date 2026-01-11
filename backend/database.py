# backend/database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from urllib.parse import quote_plus
import os

# Load environment variables from .env file
load_dotenv()

# Try to use individual variables first, then fallback to DB_URL
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME", "radar_db")
DB_PORT = int(os.getenv("DB_PORT", "3306"))

if DB_HOST and DB_USER and DB_PASSWORD is not None:
    # Use individual variables - encode password for URL (important for special characters like # and @)
    encoded_password = quote_plus(DB_PASSWORD)
    DB_URL = f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
else:
    # Fallback to DB_URL
    DB_URL = os.getenv("DB_URL")
    if not DB_URL:
        raise RuntimeError("DB_HOST, DB_USER, DB_PASSWORD or DB_URL variables not found in .env file")

engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
from sqlalchemy.orm import Session

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
