from fastapi import FastAPI
from model import load_and_train

app = FastAPI(title="API Prédiction Grippe", version="1.0")

@app.get("/")
def home():
    return {"message": "Bienvenue sur l’API de prévision grippe !"}

@app.get("/predict/")
def predict(region: str = "Grand Est", classe_age: str = "65 ans ou plus"):
    data = load_and_train(region, classe_age)
    return data.to_dict(orient="records")
