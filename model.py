import pandas as pd
from prophet import Prophet

def load_and_train(region: str, classe_age: str, file: str, column: str):
    """
    Entraîne un modèle Prophet pour prédire un indicateur de grippe
    (hospitalisations, passages, etc.) à partir d'un fichier Excel
    filtré par région et classe d'âge.

    Args:
        region (str): Nom de la région (ex: "Grand Est")
        classe_age (str): Classe d'âge (ex: "65 ans ou plus")
        file (str): Nom du fichier Excel (dans ./data/)
        column (str): Nom de la colonne contenant le taux à modéliser

    Returns:
        pd.DataFrame: Prévisions Prophet avec bornes et métadonnées
    """

    # Charger les données
    df = pd.read_excel(f"./data/{file}")
    df['1er jour de la semaine'] = pd.to_datetime(
        df['1er jour de la semaine'], dayfirst=True, errors='coerce'
    )

    # Filtrer la région et la classe d'âge
    df = df[(df['Région'] == region) & (df["Classe d'âge"] == classe_age)]
    df = df[df['1er jour de la semaine'].dt.year >= 2022]

    if df.empty:
        raise ValueError(
            f"Aucune donnée trouvée pour la région '{region}' et la classe d'âge '{classe_age}'."
        )

    # Vérifier la colonne
    if column not in df.columns:
        raise ValueError(f"La colonne '{column}' n'existe pas dans le fichier {file}.")

    # Nettoyage de la colonne
    df[column] = (
        df[column]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .str.replace(" ", "", regex=False)
    )
    df[column] = pd.to_numeric(df[column], errors="coerce")

    # Supprimer les valeurs aberrantes et négatives
    df.loc[df[column] < 0, column] = 0
    df.loc[df[column] > 500, column] = None  # couper les outliers > 500

    # Créer la colonne Taux
    df['Taux'] = df[column]

    # Agréger par mois (moyenne des taux)
    df_monthly = (
        df.resample('M', on='1er jour de la semaine')
        .mean(numeric_only=True)
        .reset_index()
        .rename(columns={'1er jour de la semaine': 'ds', 'Taux': 'y'})
    ).dropna()

    if df_monthly.empty:
        raise ValueError("Aucune donnée mensuelle disponible après agrégation.")

    # S'assurer qu'aucune valeur négative ne reste
    df_monthly.loc[df_monthly['y'] < 0, 'y'] = 0

    # Lisser légèrement la série pour éviter les pics violents
    df_monthly['y'] = df_monthly['y'].rolling(window=2, min_periods=1).mean()

    # Initialiser et entraîner Prophet
    model = Prophet(weekly_seasonality=False, yearly_seasonality=True)
    model.fit(df_monthly)

    # Générer 12 mois de prévisions
    future = model.make_future_dataframe(periods=12, freq='M')
    forecast = model.predict(future)

    # Supprimer toute valeur négative dans les prédictions
    forecast[['yhat', 'yhat_lower', 'yhat_upper']] = forecast[
        ['yhat', 'yhat_lower', 'yhat_upper']
    ].clip(lower=0, upper=500)  # borne supérieure pour éviter les excès

    # Construire le DataFrame final
    result = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
    result['Région'] = region
    result["Classe d'âge"] = classe_age
    result['Source'] = [
        'Historique' if d <= df_monthly['ds'].max() else 'Prévision'
        for d in result['ds']
    ]

    return result
