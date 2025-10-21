# Fichier: map_generator.py

import folium
from folium import plugins
import pandas as pd

class MapGenerator:
    # ... (le début de la classe ne change pas) ...
    def __init__(self, location, zoom_start):
        self.map = folium.Map(
            location=location, 
            zoom_start=zoom_start,
            tiles='CartoDB positron',
            prefer_canvas=True,
            control_scale=True
        )
        self.excellent_group = folium.FeatureGroup(name='≥ 65% (Excellent)', show=True)
        self.good_group = folium.FeatureGroup(name='50-65% (Moyen)', show=True)
        self.poor_group = folium.FeatureGroup(name='< 50% (Faible)', show=True)
        self._add_compact_legend()

    def _add_compact_legend(self):
        """Ajoute une légende compacte et discrète en bas à gauche."""
        
        # === LA CORRECTION EST ICI : on change 'bottom' ===
        legend_html = f'''
        <div style="position: fixed; 
                    bottom: 80px; left: 20px; width: 180px; 
                    background-color: rgba(255, 255, 255, 0.9); 
                    border: 1px solid #ccc; z-index: 9999; 
                    font-size: 14px; padding: 10px; border-radius: 8px;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.2);">
            
            <p style="margin: 0 0 8px 0; font-weight: bold; color: #333;">Légende</p>
            <div style="margin-bottom: 5px;">
                <span style="background-color: #22c55e; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 8px;"></span>
                <span>≥ 65% (Bon)</span>
            </div>
            <div style="margin-bottom: 5px;">
                <span style="background-color: #f59e0b; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 8px;"></span>
                <span>50-65% (Moyen)</span>
            </div>
            <div>
                <span style="background-color: #ef4444; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 8px;"></span>
                <span>&lt; 50% (Faible)</span>
            </div>
        </div>
        '''
        self.map.get_root().html.add_child(folium.Element(legend_html))

    # ... (le reste de la classe ne change pas) ...
    def _get_color_size_category(self, coverage):
        if coverage >= 65:
            return '#22c55e', 20, 'Excellent', self.excellent_group
        elif coverage >= 50:
            return '#f59e0b', 16, 'Moyen', self.good_group
        else:
            return '#ef4444', 24, 'Faible', self.poor_group

    def add_coverage_circles(self, data_df, coords_dict):
        print("📊 Génération des marqueurs de couverture vaccinale...")
        markers_added = 0
        for index, row in data_df.iterrows():
            dept_name = row['departement']
            coverage = row['couverture_vaccinale']
            if dept_name in coords_dict:
                color, size, status, group = self._get_color_size_category(coverage)
                health_score = "🟢🟢🟢" if coverage >= 65 else "🟡🟡" if coverage >= 50 else "🔴"
                popup_html = f"""
                <div style="font-family: 'Segoe UI', Arial, sans-serif; min-width: 280px; padding: 5px;">
                    <div style="background: linear-gradient(135deg, {color}22 0%, {color}11 100%); 
                                 padding: 15px; border-radius: 10px; margin: -8px -8px 12px -8px;">
                        <h3 style="margin: 0; color: #1f2937; font-size: 20px; font-weight: 700;">
                            📍 {dept_name}
                        </h3>
                    </div>
                    <div style="background: #f9fafb; padding: 15px; border-radius: 8px; margin-bottom: 10px;">
                        <div style="text-align: center; margin-bottom: 10px;">
                            <div style="font-size: 42px; font-weight: 800; color: {color}; line-height: 1;">
                                {coverage:.1f}%
                            </div>
                            <div style="font-size: 13px; color: #6b7280; margin-top: 5px;">
                                Taux de couverture vaccinale
                            </div>
                        </div>
                        <div style="background: white; padding: 12px; border-radius: 6px; border-left: 4px solid {color};">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span style="font-weight: 600; color: #374151;">Statut:</span>
                                <span style="color: {color}; font-weight: 700; font-size: 16px;">
                                    {status}
                                </span>
                            </div>
                            <div style="margin-top: 8px; font-size: 24px; text-align: center;">
                                {health_score}
                            </div>
                        </div>
                    </div>
                    <div style="font-size: 11px; color: #9ca3af; text-align: center; padding-top: 8px; border-top: 1px solid #e5e7eb;">
                        Population ciblée: 65 ans et plus<br>
                        Données pour 10 000 habitants
                    </div>
                </div>
                """
                tooltip_text = f"""
                <div style="font-family: Arial; padding: 5px;">
                    <strong style="font-size: 14px;">{dept_name}</strong><br>
                    <span style="color: {color}; font-size: 16px; font-weight: bold;">{coverage:.1f}%</span>
                    <span style="font-size: 12px; color: #666;"> - {status}</span>
                </div>
                """
                circle = folium.CircleMarker(
                    location=coords_dict[dept_name],
                    radius=size,
                    popup=folium.Popup(popup_html, max_width=320),
                    tooltip=tooltip_text,
                    color=color,
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.6,
                    weight=3,
                    opacity=0.9
                )
                circle.add_to(group)
                if coverage < 50:
                    label = folium.Marker(
                        location=coords_dict[dept_name],
                        icon=folium.DivIcon(html=f"""
                            <div style="font-size: 11px; font-weight: 900; 
                                         color: #ef4444; 
                                         background: rgba(255,255,255,0.95);
                                         padding: 4px 8px;
                                         border-radius: 12px;
                                         border: 2px solid #ef4444;
                                         box-shadow: 0 2px 8px rgba(0,0,0,0.2);
                                         white-space: nowrap;">
                                ⚠️ {coverage:.0f}%
                            </div>
                        """)
                    )
                    label.add_to(group)
                markers_added += 1
        self.excellent_group.add_to(self.map)
        self.good_group.add_to(self.map)
        self.poor_group.add_to(self.map)
        folium.LayerControl(position='topleft', collapsed=False).add_to(self.map)
        print(f"✅ {markers_added} marqueurs ajoutés avec succès!")

    def save_to_html(self, filename="carte_couverture_vaccinale.html"):
        css_style = """
        <style>
            .leaflet-popup-content-wrapper {
                border-radius: 12px;
                box-shadow: 0 8px 24px rgba(0,0,0,0.15);
            }
            .leaflet-popup-content {
                margin: 8px;
            }
            .leaflet-control-layers {
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            }
        </style>
        """
        self.map.get_root().html.add_child(folium.Element(css_style))
        self.map.save(filename)
        print(f"🗺️  Carte interactive sauvegardée : '{filename}'")
        print(f"💡 Fonctionnalités disponibles :")
        print(f"   • Cliquez sur les cercles pour voir les détails")
        print(f"   • Utilisez les filtres de couches (en haut à gauche)")
        print(f"   • Zoomez pour une vue détaillée")