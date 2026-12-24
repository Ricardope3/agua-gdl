"""Lo que la página siembra en la Plaza Cihualpilli (rejas y matas de los arriates), de tonala.py a web/hitos/tonala-matas.json, en centímetros de la plaza.
  blender -b --factory-startup -P siembra.py      (antes de publica.py, que calcula la versión de web/hitos/)"""
import json, os, sys
from pathlib import Path
K = Path(__file__).resolve().parent; sys.path.insert(0, str(K)); import kit, tonala
tonala.arriates(kit.Hito()); q = {k: [round(c * 100) for p in v for c in p] for k, v in tonala.SIEMBRA.items()}
s = K.parents[2] / 'web/hitos/tonala-matas.json'; s.write_text(json.dumps(q, separators=(',', ':'))); print({k: len(v) // (6 if k == 'reja' else 4) for k, v in q.items()}, s.stat().st_size, 'bytes', flush=True); os._exit(0)
