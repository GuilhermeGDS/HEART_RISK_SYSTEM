from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import numpy as np
import os, sys, json, traceback

LOGFILE = "heart_risk_log.txt"

def log(msg: str):
    try:
        with open(LOGFILE, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception:
        pass

def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)

MODEL_REL_PATH = os.path.join("models", "model.json")
MODEL_PATH = resource_path(MODEL_REL_PATH)

app = FastAPI(title="Heart Risk Prediction API", version="1.0.0")

class PatientData(BaseModel):
    age: float
    sex: float
    cp: float
    trestbps: float
    chol: float
    fbs: float
    restecg: float
    thalach: float
    exang: float
    oldpeak: float
    slope: float
    ca: float
    thal: float

model = None

def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

def load_model():
    log("[MODEL] Carregando model.json")
    log(f"[MODEL] MODEL_PATH = {MODEL_PATH}")
    log(f"[MODEL] Existe? {os.path.exists(MODEL_PATH)}")

    if not os.path.exists(MODEL_PATH):
        return None
    try:
        with open(MODEL_PATH, "r", encoding="utf-8") as f:
            m = json.load(f)
        log("[MODEL] OK")
        return m
    except Exception:
        log("[MODEL] ERRO:")
        log(traceback.format_exc())
        return None

@app.get("/")
def home():
    return {
        "message": "API OK",
        "model_loaded": model is not None,
        "model_path": MODEL_PATH,
        "model_exists": os.path.exists(MODEL_PATH),
    }

@app.post("/predict")
def predict(data: PatientData):
    global model
    log("[PREDICT] /predict")
    log(f"[PREDICT] Payload: {data.model_dump()}")

    if model is None:
        model = load_model()
    if model is None:
        raise HTTPException(status_code=500, detail=f"Modelo não encontrado em: {MODEL_PATH}")

    features = model["features"]
    mu = np.array(model["mu"], dtype=float)
    sigma = np.array(model["sigma"], dtype=float)
    w = np.array(model["w"], dtype=float)
    b = float(model["b"])
    thr = float(model.get("threshold", 0.5))

    x = np.array([[
        data.age, data.sex, data.cp, data.trestbps, data.chol,
        data.fbs, data.restecg, data.thalach, data.exang,
        data.oldpeak, data.slope, data.ca, data.thal
    ]], dtype=float)

    # padroniza
    x_s = (x - mu) / sigma

    prob = float(sigmoid(x_s @ w + b)[0])
    pred = int(prob >= thr)

    log(f"[PREDICT] OK pred={pred} prob={prob}")
    return {"prediction": pred, "probability": prob}
