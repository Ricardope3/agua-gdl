"""Pasa los edificios, calles, parques y agua de Overture a formas.bin, en UTM 13N, para ciudad_malla.c.
Uso: python3 ciudad_formas.py CARPETA base|0..3   (0..3: un cuarto de los edificios; se corren a la vez y luego se juntan)"""
import struct, sys, zlib
from pathlib import Path
import duckdb, numpy as np
D = Path(sys.argv[1]); parte = sys.argv[2]
c = duckdb.connect(); c.execute(f"set home_directory='{D}'"); c.execute("install spatial; load spatial; set threads=3; set memory_limit='1500MB'")
UTM = "st_aswkb(st_transform(g,'EPSG:4326','EPSG:32613',always_xy:=true))"
def partes(b):
    """WKB a listas de anillos (áreas) o líneas."""
    b = bytes(b); t = struct.unpack_from('<I', b, 1)[0]; i = 5
    if t == 2: n = struct.unpack_from('<I', b, 5)[0]; return [[np.frombuffer(b, '<f8', 2 * n, 9)]], 2
    if t == 3:
        n = struct.unpack_from('<I', b, 5)[0]; i = 9; an = []
        for _ in range(n): m = struct.unpack_from('<I', b, i)[0]; an.append(np.frombuffer(b, '<f8', 2 * m, i + 4)); i += 4 + 16 * m
        return [an], 3
    if t in (5, 6):
        n = struct.unpack_from('<I', b, 5)[0]; i = 9; sal = []; k = 0
        for _ in range(n):
            if t == 5: m = struct.unpack_from('<I', b, i + 5)[0]; largo = 9 + 16 * m
            else:
                q = struct.unpack_from('<I', b, i + 5)[0]; j = i + 9
                for _ in range(q): j += 4 + 16 * struct.unpack_from('<I', b, j)[0]
                largo = j - i
            p, k = partes(b[i:i + largo]); sal += p; i += largo
        return sal, k
    return [], 0
def escribe(f, tipo, valor, dato, sem, b):
    ps, k = partes(b)
    if (k == 2) != (tipo == 2): return 0
    for an in ps:
        fin = np.cumsum([len(a) // 2 for a in an]).astype('<i4')
        f.write(struct.pack('<BBxxfIII', tipo, valor, dato, sem, len(an), int(fin[-1]))); f.write(fin.tobytes())
        for a in an: f.write(a.tobytes())
    return len(ps)
AVENIDA, CALLE, VERDE, AGUA = 1, 2, 3, 5; n = 0
with open(D / f'formas_{parte}.bin', 'wb', 1 << 22) as f:
    if parte == 'base':
        for b, in c.execute(f"select {UTM} from '{D}/uso.parquet' where class in ('park','grass','garden','golf_course','fairway','rough','green','cemetery','recreation_ground','village_green','meadow','pitch','plant_nursery') order by st_area(g) desc").fetchall(): n += escribe(f, 1, VERDE, 0, 0, b)
        for b, in c.execute(f"select {UTM} from '{D}/agua.parquet' where class in ('water','lake','pond','reservoir','basin','wastewater','river') and st_dimension(g)=2").fetchall(): n += escribe(f, 1, AGUA, 0, 0, b)
        ANCHO = {'residential': 7, 'living_street': 6, 'unclassified': 7, 'tertiary': 11, 'secondary': 16, 'primary': 20, 'trunk': 24, 'motorway': 26}
        for k, a in ANCHO.items():
            for b, in c.execute(f"select {UTM} from '{D}/calles.parquet' where subtype='road' and class=?", [k]).fetchall(): n += escribe(f, 2, AVENIDA if a >= 16 else CALLE, a, 0, b)
    else:
        # la altura de OSM (metros, o pisos × 3.2) se usa si está; si no, ciudad_malla.c la toma de Google. Se descarta la de una nave
        # enorme sin pisos anotados (una bodega «de 122 m») y la de las casas de menos de 200 m² con 5 pisos o más (174 «de 6 pisos», planta
        # típica de 78 m², que el satélite ve de 4 m): son errores de captura
        q = c.execute(f"select id,case when height>25 and num_floors is null and st_area(g)*1.1534e10>3000 then 0 when class='house' and num_floors>=5 and height is null and st_area(g)*1.1534e10<200 then 0 else coalesce(height,num_floors*3.2,0) end,{UTM} from '{D}/edif.parquet' where hash(id)%4={int(parte)}")
        while (r := q.fetchmany(50000)):
            for i, h, b in r: n += escribe(f, 3, 0, h, zlib.crc32(i.encode()), b)
print(parte, n, 'formas')
