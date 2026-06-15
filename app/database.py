from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()

class Invoice(Base):
    __tablename__ = "invoices"
    
    id = Column(Integer, primary_key=True, index=True)
    vendor_name = Column(String)
    invoice_number = Column(String)
    invoice_date = Column(String)
    due_date = Column(String)
    subtotal = Column(Float)
    tax = Column(Float)
    total = Column(Float)
    is_valid = Column(String)  # "valid", "invalid", "warning"
    confidence_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

engine = create_engine("sqlite:///invoices.db")
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(bind=engine)