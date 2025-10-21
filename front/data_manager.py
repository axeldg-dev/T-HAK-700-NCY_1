import requests
import pandas as pd

class DataManager:
    """
    Client pour récupérer les données depuis l'API FastAPI.
    Remplace la lecture locale de CSV par des appels API.
    """
    def __init__(self, api_base_url="http://localhost:8000"):
        self.api_base_url = api_base_url
        self.data = None
        self.predictions = None

    def load_data(self):
        """Charge les données de couverture vaccinale depuis l'API."""
        try:
            print(f"🔗 Connexion à l'API : {self.api_base_url}/coverage/")
            response = requests.get(f"{self.api_base_url}/coverage/")
            response.raise_for_status()
            
            data_json = response.json()
            self.data = pd.DataFrame(data_json)
            
            # Normalisation des noms de colonnes pour compatibilité
            if 'region_name' in self.data.columns:
                self.data.rename(columns={'region_name': 'departement'}, inplace=True)
            
            # Normalisation des noms de régions
            self.data['departement'] = self.data['departement'].apply(
                self._normalize_region_name
            )
            
            print(f"✅ Données de couverture chargées : {len(self.data)} régions")
            return True
            
        except requests.exceptions.ConnectionError:
            print(f"❌ ERREUR : Impossible de se connecter à l'API")
            print(f"   Vérifiez que l'API est lancée sur {self.api_base_url}")
            print(f"   Commande : uvicorn app:app --reload")
            return False
            
        except requests.exceptions.RequestException as e:
            print(f"❌ ERREUR API : {e}")
            return False
            
        except Exception as e:
            print(f"❌ Erreur inattendue : {e}")
            import traceback
            print(traceback.format_exc())
            return False

    def _normalize_region_name(self, region_name):
        """
        Normalise les noms de régions pour correspondre au dictionnaire de coordonnées.
        """
        name_mapping = {
            'ILE-DE-FRANCE': 'Ile De France',
            'ILE DE FRANCE': 'Ile De France',
            'CENTRE-VAL-DE-LOIRE': 'Centre Val De Loire',
            'CENTRE VAL DE LOIRE': 'Centre Val De Loire',
            'BOURGOGNE-FRANCHE-COMTE': 'Bourgogne Franche Comte',
            'BOURGOGNE FRANCHE COMTE': 'Bourgogne Franche Comte',
            'NORMANDIE': 'Normandie',
            'HAUTS-DE-FRANCE': 'Hauts De France',
            'HAUTS DE FRANCE': 'Hauts De France',
            'GRAND-EST': 'Grand Est',
            'GRAND EST': 'Grand Est',
            'PAYS-DE-LA-LOIRE': 'Pays De La Loire',
            'PAYS DE LA LOIRE': 'Pays De La Loire',
            'BRETAGNE': 'Bretagne',
            'NOUVELLE-AQUITAINE': 'Nouvelle Aquitaine',
            'NOUVELLE AQUITAINE': 'Nouvelle Aquitaine',
            'OCCITANIE': 'Occitanie',
            'AUVERGNE-RHONE-ALPES': 'Auvergne Rhone Alpes',
            'AUVERGNE RHONE ALPES': 'Auvergne Rhone Alpes',
            "PROVENCE-ALPES-COTE-D'AZUR": "Provence Alpes Cote D'Azur",
            "PROVENCE ALPES COTE D'AZUR": "Provence Alpes Cote D'Azur",
            'CORSE': 'Corse'
        }
        
        region_upper = str(region_name).upper().strip()
        return name_mapping.get(region_upper, region_name)

    def load_predictions(self, region="Grand Est", classe_age="65 ans ou plus"):
        """
        Charge les prédictions d'hospitalisations depuis l'API.
        
        Args:
            region (str): Nom de la région
            classe_age (str): Classe d'âge
        
        Returns:
            bool: True si succès, False sinon
        """
        try:
            print(f"📊 Chargement des prédictions pour {region} ({classe_age})...")
            response = requests.get(
                f"{self.api_base_url}/predict/",
                params={"region": region, "classe_age": classe_age}
            )
            response.raise_for_status()
            
            predictions_json = response.json()
            self.predictions = pd.DataFrame(predictions_json)
            
            print(f"✅ Prédictions chargées : {len(self.predictions)} points de données")
            
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"❌ ERREUR API : {e}")
            return False
            
        except Exception as e:
            print(f"❌ Erreur lors du chargement des prédictions : {e}")
            return False

    def get_all_data(self):
        """Retourne l'ensemble des données de couverture vaccinale chargées."""
        if self.data is None:
            return pd.DataFrame()
        return self.data
    
    def get_predictions_data(self):
        """Retourne les données de prédictions chargées."""
        if self.predictions is None:
            return pd.DataFrame()
        return self.predictions
    
    def get_statistics(self):
        """Retourne un dictionnaire avec les statistiques principales."""
        if self.data is None or self.data.empty:
            return None
        
        return {
            'count': len(self.data),
            'mean': self.data['couverture_vaccinale'].mean(),
            'min': self.data['couverture_vaccinale'].min(),
            'max': self.data['couverture_vaccinale'].max(),
            'median': self.data['couverture_vaccinale'].median(),
            'std': self.data['couverture_vaccinale'].std()
        }
    
    def get_regions_by_category(self):
        """Classe les régions par niveau de couverture."""
        if self.data is None or self.data.empty:
            return None
        
        return {
            'excellent': self.data[self.data['couverture_vaccinale'] >= 65].to_dict('records'),
            'moyen': self.data[
                (self.data['couverture_vaccinale'] >= 50) & 
                (self.data['couverture_vaccinale'] < 65)
            ].to_dict('records'),
            'faible': self.data[self.data['couverture_vaccinale'] < 50].to_dict('records')
        }