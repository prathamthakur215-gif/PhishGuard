from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func

import pandas as pd
import joblib

from backend.feature_extractor import extract_url_features
from backend.database import Scan, SessionLocal


app = FastAPI(
    title="PhishGuard API",
    description="ML-powered phishing URL detection API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


MODEL_PATH = "ml/models/phishing_url_model_v2.joblib"

model = joblib.load(MODEL_PATH)


FEATURES = [
    "DomainLength",
    "IsDomainIP",
    "TLDLength",
    "NoOfSubDomain",
    "HasObfuscation",
    "NoOfObfuscatedChar",
    "ObfuscationRatio",
    "NoOfDegitsInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL",
    "IsHTTPS"
]


class URLRequest(BaseModel):
    url: str


@app.get("/")
def home():

    return {
        "project": "PhishGuard",
        "status": "running",
        "model": "Random Forest V2",
        "dataset_size": 235795,
        "accuracy": 94.91,
        "phishing_recall": 91.75,
        "roc_auc": 97.66
    }


@app.post("/scan")
def scan_url(
    request: URLRequest,
    db: Session = Depends(get_db)
):

    try:
        extracted = extract_url_features(request.url)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


    model_features = {
        feature: extracted[feature]
        for feature in FEATURES
    }


    input_data = pd.DataFrame(
        [model_features],
        columns=FEATURES
    )


    prediction = model.predict(input_data)[0]

    probability = model.predict_proba(
        input_data
    )[0][1]


    phishing_probability = round(
        float(probability) * 100,
        2
    )


    result = (
        "PHISHING"
        if prediction == 1
        else "LEGITIMATE"
    )


    if phishing_probability >= 70:
        risk_level = "HIGH"

    elif phishing_probability >= 30:
        risk_level = "MEDIUM"

    else:
        risk_level = "LOW"


    reasons = []


    if model_features["IsHTTPS"] == 0:
        reasons.append(
            "The URL does not use HTTPS"
        )


    if model_features["IsDomainIP"] == 1:
        reasons.append(
            "The URL uses an IP address instead of a standard domain"
        )


    if model_features["NoOfSubDomain"] >= 3:
        reasons.append(
            "The URL contains multiple subdomains"
        )


    if model_features["NoOfDegitsInURL"] >= 5:
        reasons.append(
            "The URL contains a high number of digits"
        )


    if model_features["HasObfuscation"] == 1:
        reasons.append(
            "The URL contains encoded or obfuscated characters"
        )


    if model_features["DomainLength"] >= 30:
        reasons.append(
            "The domain name is unusually long"
        )


    if model_features["NoOfQMarkInURL"] > 1:
        reasons.append(
            "The URL contains an unusual query structure"
        )


    if result == "PHISHING":

        recommendation = (
            "Avoid opening this link or entering passwords, "
            "payment information, or personal details. "
            "Verify the website through an official source."
        )

    else:

        recommendation = (
            "No strong phishing pattern was detected. "
            "Always verify the domain before entering "
            "sensitive information."
        )


    scan = Scan(
        url=request.url,
        result=result,
        phishing_probability=phishing_probability,
        risk_level=risk_level
    )


    db.add(scan)
    db.commit()
    db.refresh(scan)


    return {
        "id": scan.id,
        "url": request.url,
        "result": result,
        "phishing_probability": phishing_probability,
        "risk_level": risk_level,
        "reasons": reasons,
        "recommendation": recommendation,
        "features": model_features,
        "scanned_at": scan.scanned_at
    }


@app.get("/history")
def get_history(
    db: Session = Depends(get_db)
):

    scans = (
        db.query(Scan)
        .order_by(Scan.id.desc())
        .limit(20)
        .all()
    )


    return [
        {
            "id": scan.id,
            "url": scan.url,
            "result": scan.result,
            "phishing_probability":
                scan.phishing_probability,
            "risk_level": scan.risk_level,
            "scanned_at": scan.scanned_at
        }
        for scan in scans
    ]


@app.get("/stats")
def get_stats(
    db: Session = Depends(get_db)
):

    total = db.query(Scan).count()


    threats = (
        db.query(Scan)
        .filter(Scan.result == "PHISHING")
        .count()
    )


    safe = (
        db.query(Scan)
        .filter(Scan.result == "LEGITIMATE")
        .count()
    )


    average = (
        db.query(
            func.avg(
                Scan.phishing_probability
            )
        )
        .scalar()
    )


    return {
        "total_scans": total,
        "phishing_detected": threats,
        "legitimate_urls": safe,
        "average_risk":
            round(float(average or 0), 2)
    }


@app.delete("/history")
def clear_history(
    db: Session = Depends(get_db)
):

    deleted = (
        db.query(Scan)
        .delete()
    )

    db.commit()


    return {
        "message": "Scan history cleared",
        "deleted_records": deleted
    }