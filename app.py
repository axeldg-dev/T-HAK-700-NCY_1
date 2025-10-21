from fastapi import FastAPI
from model import load_and_train

app = FastAPI(title="API Prédiction Grippe", version="1.0")

@app.get("/")
def home():
    return {"message": "Bienvenue sur l’API de prévision grippe !"}

@app.get("/hospitalisations/")
def predict_hospitalisations(region: str = "Grand Est", classe_age: str = "65 ans ou plus"):
    file = "grippe-passages-urgences-et-actes-sos-medecin_reg.xlsx"
    column = "Taux d'hospitalisations après passages aux urgences pour grippe"
    data = load_and_train(region, classe_age, file, column)
    return data.to_dict(orient="records")

@app.get("/urgences/")
def predict_urgences(region: str = "Grand Est", classe_age: str = "65 ans ou plus"):
    file = "grippe-passages-urgences-et-actes-sos-medecin_reg.xlsx"
    column = "Taux de passages aux urgences pour grippe"
    data = load_and_train(region, classe_age, file, column)
    return data.to_dict(orient="records")

@app.get("/sos-medecin/")
def predict_sos_medecin(region: str = "Grand Est", classe_age: str = "65 ans ou plus"):
    file = "grippe-passages-urgences-et-actes-sos-medecin_reg.xlsx"
    column = "Taux d'actes médicaux SOS médecins pour grippe"
    data = load_and_train(region, classe_age, file, column)
    return data.to_dict(orient="records")