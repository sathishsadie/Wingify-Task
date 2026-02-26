from sqlalchemy import Column, String, Text, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid

# If you are using MySQL, ensure your connection string starts with mysql+pymysql://
DATABASE_URL = "mysql+pymysql://user:password@localhost:3306/financial_db"

Base = declarative_base()

class AnalysisResult(Base):
    __tablename__ = "analysis_results"
    
    # MySQL requires a length for VARCHAR primary keys
    id = Column(String(100), primary_key=True) 
    filename = Column(String(255))
    query = Column(String(500))
    result = Column(Text) # Text does not require a length
    status = Column(String(50), default="COMPLETED")
    created_at = Column(DateTime, default=datetime.utcnow)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)