from data_manager import DataManager
from map_generator import MapGenerator

class App:
    """
    Orchestre le chargement des données depuis l'API et la génération de la carte.
    """
    def __init__(self, api_url="http://localhost:8000"):
        self.api_url = api_url
        self.FRANCE_CENTER_COORDS = [46.6, 1.9]
        self.INITIAL_ZOOM = 6
        
        self.REGION_COORDS = {
            'Ile De France': [48.85, 2.35],
            'Centre Val De Loire': [47.90, 1.90],
            'Bourgogne Franche Comte': [47.32, 5.04],
            'Normandie': [49.18, -0.37],
            'Hauts De France': [50.63, 3.06],
            'Grand Est': [48.57, 7.75],
            'Pays De La Loire': [47.47, -0.55],
            'Bretagne': [48.11, -1.67],
            'Nouvelle Aquitaine': [44.83, -0.57],
            'Occitanie': [43.60, 1.44],
            'Auvergne Rhone Alpes': [45.76, 4.83],
            "Provence Alpes Cote D'Azur": [43.29, 5.37],
            'Corse': [42.15, 9.08]
        }
    
    def run(self):
        """Lance toutes les étapes du processus."""
        print("=" * 60)
        print("🚀 DÉMARRAGE DE L'APPLICATION")
        print("=" * 60)
        print(f"📡 API URL: {self.api_url}\n")
        
        # Initialisation du gestionnaire de données
        data_manager = DataManager(self.api_url)
        
        # Chargement des données de couverture vaccinale
        if not data_manager.load_data():
            print("\n❌ ÉCHEC : Impossible de charger les données.")
            print("   💡 Vérifiez que l'API est démarrée avec : uvicorn app:app --reload")
            return
        
        vaccination_data = data_manager.get_all_data()
        
        if vaccination_data.empty:
            print("❌ Aucune donnée à afficher.")
            return
        
        # Affichage des statistiques
        print("\n" + "=" * 60)
        print("📊 STATISTIQUES DE COUVERTURE VACCINALE")
        print("=" * 60)
        stats = data_manager.get_statistics()
        if stats:
            print(f"   📍 Nombre de régions : {stats['count']}")
            print(f"   📈 Moyenne          : {stats['mean']:.1f}%")
            print(f"   📊 Médiane          : {stats['median']:.1f}%")
            print(f"   ⬇️  Minimum          : {stats['min']:.1f}%")
            print(f"   ⬆️  Maximum          : {stats['max']:.1f}%")
            print(f"   📉 Écart-type       : {stats['std']:.1f}%")
        
        # Catégorisation des régions
        categories = data_manager.get_regions_by_category()
        if categories:
            print(f"\n   🟢 Excellent (≥65%) : {len(categories['excellent'])} régions")
            print(f"   🟡 Moyen (50-65%)   : {len(categories['moyen'])} régions")
            print(f"   🔴 Faible (<50%)    : {len(categories['faible'])} régions")
        
        # Génération de la carte
        print("\n" + "=" * 60)
        print("🗺️  GÉNÉRATION DE LA CARTE INTERACTIVE")
        print("=" * 60)
        
        map_generator = MapGenerator(
            location=self.FRANCE_CENTER_COORDS, 
            zoom_start=self.INITIAL_ZOOM
        )
        
        map_generator.add_coverage_circles(vaccination_data, self.REGION_COORDS)
        map_generator.save_to_html()
        
        print("\n" + "=" * 60)
        print("🎉 PROCESSUS TERMINÉ AVEC SUCCÈS !")
        print("=" * 60)
        print("📄 Fichier généré : 'carte_couverture_vaccinale.html'")
        print("💡 Ouvrez-le dans votre navigateur pour visualiser la carte")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    app = App(api_url="http://localhost:8000")
    app.run()