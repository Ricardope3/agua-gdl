"""Imprime quién se sienta en las mesas de un módulo (hoy, El Parián), para pegarlo en la página: x, y (en centímetros desde el centro), alto del piso y hacia dónde mira, en grados contra el reloj desde el oriente.
Se corre con el Python de Blender, sin abrirlo, como matas.py:  python comensales.py parian"""
import importlib, sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit
m = importlib.import_module(sys.argv[1]); h = kit.Hito(); m.modela(h)
print(' '.join(f'{x * 100:.0f},{y * 100:.0f},{z * 100:.0f},{(g - 90) % 360:.0f}' for x, y, z, g in h.sentados))
