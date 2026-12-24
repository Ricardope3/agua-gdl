"""Dónde está cada cosa. En CASA los pasos se van dejando lo que calculan (matrices grandes, fuera del repositorio); WEB es la página."""
import os
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]; WEB = REPO / 'web'; MAPA = Path.home() / 'Movies/agua-gdl/ciudad-3d'
CASA = Path(os.environ.get('DESNIVEL', MAPA / 'niveles')); CASA.mkdir(parents=True, exist_ok=True); S = str(CASA) + '/'; OSM = MAPA / 'osm-trafico'
