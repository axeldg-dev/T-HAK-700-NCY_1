import pandas as pd
from prophet import Prophet

def load_and_train(region, classe_age):
    # Charger les données
    df = pd.read_csv("./data/grippe-passages-urgences-et-actes-sos-medecin_reg.csv")
    df['1er jour de la semaine'] = pd.to_datetime(df['1er jour de la semaine'], dayfirst=True)

    # Filtrer la région, la classe d'âge et les années récentes
    df = df[(df['Région'] == region) & (df["Classe d'âge"] == classe_age)]
    df = df[df['1er jour de la semaine'].dt.year >= 2022]

    # Créer une colonne de taux sur 100 000 habitants (converti en %)
    df['Taux'] = df['Taux d\'hospitalisations après passages aux urgences pour grippe'] / 100000 * 100

    # Agréger par mois (moyenne des taux)
    df_monthly = (
        df.resample('M', on='1er jour de la semaine')
        .mean(numeric_only=True)
        .reset_index()
        .rename(columns={'1er jour de la semaine': 'ds', 'Taux': 'y'})
    ).dropna()

    # Initialiser et entraîner le modèle Prophet
    model = Prophet(weekly_seasonality=False, yearly_seasonality=True)
    model.fit(df_monthly)

    # Générer 12 mois de prévisions à partir du dernier mois connu
    future = model.make_future_dataframe(periods=12, freq='M')
    forecast = model.predict(future)

    # Construire le résultat final
    result = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
    result['Région'] = region
    result["Classe d'âge"] = classe_age
    result['Source'] = [
        'Historique' if d <= df_monthly['ds'].max() else 'Prévision'
        for d in result['ds']
    ]

    return result
