from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.orm import Session as DBSession
from datetime import date
from typing import Optional
import os

from models import SessionLocal, Donor, BloodStock, BloodRequest, DonationRecord
from analysis import generate_all_charts, get_dataset_stats, predict_donation

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def seed_blood_stock(db):
    if db.query(BloodStock).first() is None:
        blood_types = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        for bt in blood_types:
            db.add(BloodStock(blood_type=bt, units_available=0))
        db.commit()

@app.on_event("startup")
def startup():
    db = SessionLocal()
    seed_blood_stock(db)
    db.close()
    os.makedirs("../frontend/charts", exist_ok=True)

app.mount("/charts", StaticFiles(directory="../frontend/charts"), name="charts")

class DonorInput(BaseModel):
    name: str
    age: int
    gender: str
    blood_type: str
    phone: str
    email: Optional[str] = None
    city: str

class RequestInput(BaseModel):
    patient_name: str
    hospital_name: str
    blood_type: str
    units_needed: int
    urgency: Optional[str] = "normal"
    contact: str

class DonationInput(BaseModel):
    donor_id: int
    volume_ml: Optional[int] = 450
    camp_location: Optional[str] = None

class PredictInput(BaseModel):
    recency: int
    frequency: int
    volume: int
    time: int

@app.post("/donors")
def add_donor(data: DonorInput, db: DBSession = Depends(get_db)):
    donor = Donor(
        name=data.name, age=data.age, gender=data.gender,
        blood_type=data.blood_type, phone=data.phone,
        email=data.email, city=data.city, registered_date=date.today()
    )
    db.add(donor)
    db.commit()
    db.refresh(donor)
    return donor

@app.get("/donors")
def get_donors(db: DBSession = Depends(get_db)):
    return db.query(Donor).all()

@app.get("/donors/{donor_id}")
def get_donor(donor_id: int, db: DBSession = Depends(get_db)):
    donor = db.query(Donor).filter(Donor.id == donor_id).first()
    if not donor:
        raise HTTPException(status_code=404, detail="Donor not found")
    return donor

@app.get("/donors/search/{blood_type}")
def search_donors_by_blood(blood_type: str, db: DBSession = Depends(get_db)):
    donors = db.query(Donor).filter(
        Donor.blood_type == blood_type, Donor.is_eligible == True
    ).all()
    return donors

@app.delete("/donors/{donor_id}")
def delete_donor(donor_id: int, db: DBSession = Depends(get_db)):
    donor = db.query(Donor).filter(Donor.id == donor_id).first()
    if not donor:
        raise HTTPException(status_code=404, detail="Donor not found")
    db.delete(donor)
    db.commit()
    return {"message": "Donor deleted"}

@app.post("/donate")
def record_donation(data: DonationInput, db: DBSession = Depends(get_db)):
    donor = db.query(Donor).filter(Donor.id == data.donor_id).first()
    if not donor:
        raise HTTPException(status_code=404, detail="Donor not found")
    record = DonationRecord(
        donor_id=data.donor_id, blood_type=donor.blood_type,
        volume_ml=data.volume_ml, donation_date=date.today(),
        camp_location=data.camp_location
    )
    db.add(record)
    donor.total_donations += 1
    donor.total_volume_ml += data.volume_ml
    donor.last_donation_date = date.today()
    if not donor.first_donation_date:
        donor.first_donation_date = date.today()
    stock = db.query(BloodStock).filter(BloodStock.blood_type == donor.blood_type).first()
    if stock:
        stock.units_available += 1
        stock.last_updated = date.today()
    db.commit()
    return {"message": f"Donation recorded! Blood stock updated for {donor.blood_type}"}

@app.get("/stock")
def get_stock(db: DBSession = Depends(get_db)):
    return db.query(BloodStock).all()

@app.post("/requests")
def create_request(data: RequestInput, db: DBSession = Depends(get_db)):
    request = BloodRequest(
        patient_name=data.patient_name, hospital_name=data.hospital_name,
        blood_type=data.blood_type, units_needed=data.units_needed,
        urgency=data.urgency, contact=data.contact, request_date=date.today()
    )
    db.add(request)
    db.commit()
    db.refresh(request)
    return request

@app.get("/requests")
def get_requests(db: DBSession = Depends(get_db)):
    return db.query(BloodRequest).order_by(BloodRequest.request_date.desc()).all()

@app.put("/requests/{request_id}/fulfill")
def fulfill_request(request_id: int, db: DBSession = Depends(get_db)):
    req = db.query(BloodRequest).filter(BloodRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    stock = db.query(BloodStock).filter(BloodStock.blood_type == req.blood_type).first()
    if not stock or stock.units_available < req.units_needed:
        raise HTTPException(status_code=400, detail="Insufficient blood stock")
    stock.units_available -= req.units_needed
    req.status = "fulfilled"
    req.fulfilled_date = date.today()
    db.commit()
    return {"message": "Request fulfilled!"}

@app.put("/requests/{request_id}/reject")
def reject_request(request_id: int, db: DBSession = Depends(get_db)):
    req = db.query(BloodRequest).filter(BloodRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    req.status = "rejected"
    db.commit()
    return {"message": "Request rejected"}

@app.get("/compatibility/{blood_type}")
def get_compatible_donors(blood_type: str, db: DBSession = Depends(get_db)):
    compatibility = {
        "A+":  ["A+", "A-", "O+", "O-"],
        "A-":  ["A-", "O-"],
        "B+":  ["B+", "B-", "O+", "O-"],
        "B-":  ["B-", "O-"],
        "AB+": ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
        "AB-": ["A-", "B-", "AB-", "O-"],
        "O+":  ["O+", "O-"],
        "O-":  ["O-"]
    }
    compatible = compatibility.get(blood_type, [])
    donors = db.query(Donor).filter(
        Donor.blood_type.in_(compatible), Donor.is_eligible == True
    ).all()
    return {"compatible_types": compatible, "donors": donors}

@app.get("/dashboard")
def get_dashboard(db: DBSession = Depends(get_db)):
    total_donors = db.query(Donor).count()
    total_donations = db.query(DonationRecord).count()
    pending_requests = db.query(BloodRequest).filter(BloodRequest.status == "pending").count()
    urgent_requests = db.query(BloodRequest).filter(
        BloodRequest.status == "pending", BloodRequest.urgency == "urgent"
    ).count()
    stock = db.query(BloodStock).all()
    return {
        "total_donors": total_donors,
        "total_donations": total_donations,
        "pending_requests": pending_requests,
        "urgent_requests": urgent_requests,
        "stock": [{"blood_type": s.blood_type, "units": s.units_available} for s in stock]
    }

@app.get("/analysis/stats")
def analysis_stats():
    return get_dataset_stats()

@app.get("/analysis/charts")
def analysis_charts():
    return generate_all_charts()

@app.post("/analysis/predict")
def analysis_predict(data: PredictInput):
    return predict_donation(data.recency, data.frequency, data.volume, data.time)

@app.get("/")
def serve_index():
    return FileResponse("../frontend/index.html")

@app.get("/donors-page")
def serve_donors():
    return FileResponse("../frontend/donors.html")

@app.get("/requests-page")
def serve_requests():
    return FileResponse("../frontend/requests.html")

@app.get("/analysis-page")
def serve_analysis():
    return FileResponse("../frontend/analysis.html")

@app.get("/analysis/karnataka")
def analysis_karnataka():
    from analysis import get_karnataka_stats
    return get_karnataka_stats()

class EligibilityInput(BaseModel):
    age: int
    weight: float
    gender: str
    last_donation_months: int
    has_disease: bool
    recent_surgery: bool
    is_pregnant: bool
    on_medication: bool
    recent_tattoo: bool

@app.post("/analysis/eligibility")
def check_eligibility_route(data: EligibilityInput):
    from analysis import check_eligibility
    return check_eligibility(
        data.age, data.weight, data.gender,
        data.last_donation_months, data.has_disease,
        data.recent_surgery, data.is_pregnant,
        data.on_medication, data.recent_tattoo
    )