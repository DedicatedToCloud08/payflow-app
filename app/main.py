import os
import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="payflow-payments")

# In-memory store for now; Postgres replaces this in a later phase
PAYMENTS: dict[str, dict] = {}


class PaymentRequest(BaseModel):
    amount_cents: int = Field(gt=0)                      # money as integer cents, never float
    currency: str = Field(min_length=3, max_length=3)    # ISO 4217, e.g. EUR


@app.get("/healthz")
def healthz():
    return {"status": "healthy"}


@app.get("/readyz")
def readyz():
    return {"status": "ready"}


@app.get("/version")
def version():
    return {"version": os.getenv("APP_VERSION", "dev")}


@app.post("/payments", status_code=201)
def create_payment(req: PaymentRequest):
    payment_id = str(uuid.uuid4())
    payment = {"id": payment_id, **req.model_dump(), "status": "PENDING"}
    PAYMENTS[payment_id] = payment
    return payment


@app.get("/payments/{payment_id}")
def get_payment(payment_id: str):
    if payment_id not in PAYMENTS:
        raise HTTPException(status_code=404, detail="payment not found")
    return PAYMENTS[payment_id]
