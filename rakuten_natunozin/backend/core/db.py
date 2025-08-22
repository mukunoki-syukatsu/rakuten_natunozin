# core/db.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# WE USE LOCAL THIS TIME
# "postgresql://<username>:<pw>@<localhost>:<port>/<databasename>"
DATABASE_URL = "postgresql://team8-api:team8@localhost:1145/disaster4B_demo"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()