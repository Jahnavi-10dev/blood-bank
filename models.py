from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import date

DATABASE_URL = "sqlite:///./bloodbank.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Donor(Base):
    __tablename__ = "donors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    age = Column(Integer)
    gender = Column(String)
    blood_type = Column(String)
    phone = Column(String)
    email = Column(String, nullable=True)
    city = Column(String)
    total_donations = Column(Integer, default=0)
    last_donation_date = Column(Date, nullable=True)
    first_donation_date = Column(Date, nullable=True)
    total_volume_ml = Column(Integer, default=0)
    is_eligible = Column(Boolean, default=True)
    registered_date = Column(Date, default=date.today)

class BloodStock(Base):
    __tablename__ = "blood_stock"
    id = Column(Integer, primary_key=True, index=True)
    blood_type = Column(String, unique=True)
    units_available = Column(Integer, default=0)
    last_updated = Column(Date, default=date.today)

class BloodRequest(Base):
    __tablename__ = "blood_requests"
    id = Column(Integer, primary_key=True, index=True)
    patient_name = Column(String)
    hospital_name = Column(String)
    blood_type = Column(String)
    units_needed = Column(Integer)
    urgency = Column(String, default="normal")
    status = Column(String, default="pending")
    request_date = Column(Date, default=date.today)
    fulfilled_date = Column(Date, nullable=True)
    contact = Column(String)

class DonationRecord(Base):
    __tablename__ = "donation_records"
    id = Column(Integer, primary_key=True, index=True)
    donor_id = Column(Integer)
    blood_type = Column(String)
    volume_ml = Column(Integer, default=450)
    donation_date = Column(Date, default=date.today)
    camp_location = Column(String, nullable=True)

Base.metadata.create_all(bind=engine)