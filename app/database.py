from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

DB_URI = os.getenv('DB_URI', 'mysql+pymysql://chatbot_user:ChangeMe123!@localhost:3306/business_chatbot')

engine = create_engine(
    DB_URI,
    pool_pre_ping=True,
    pool_recycle=300,
    echo=False
)

SessionLocal = sessionmaker(bind=engine)

def get_session():
    return SessionLocal()