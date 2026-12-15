from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session as DBSession
from datetime import date
from typing import Optional
import os
print("imports ok")
from models import SessionLocal, Donor, BloodStock, BloodRequest, DonationRecord
print("models ok")
from analysis import generate_all_charts, get_dataset_stats, predict_donation
print("analysis ok")
app = FastAPI()
print("app ok")