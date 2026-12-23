"""Lugares para rotular el mapa: (x, y) en UTM 13N sobre el sitio, y de dónde sale cada uno. De aquí los toman cuadros.py y vuelo.py: ninguna vista escribe un punto suyo.
Todos salen de OpenStreetMap (consultado el 21 dic 2026) salvo donde se diga; ninguno se cotejó con una lista oficial de coordenadas.
«Lugar, vista NOMBRE» es otro punto del mismo lugar, para que el nombre quepa en esa vista.
python3 lugares.py [CARPETA] revisa que cada lago, presa, río y canal caiga sobre el agua pintada (CARPETA: la de preparar.sh). Corre también al pintar un cuadro."""
import sys
from pathlib import Path
LUGARES = {
 # agua que se ve: un punto dentro
 'Lago de Chapala': (688000, 2241500), 'Lago de Chapala, vista acueducto': (682000, 2244000), 'Laguna de Cajititlán': (674825, 2258828),
 'Presa El Ahogado': (681120, 2270541), 'Presa El Ahogado, vista sur': (680700, 2270300), 'Presa de las Pintas': (674498, 2276563), 'Presa El Cajón': (685092, 2275834),
 'Presa Copalita': (661259, 2300755), 'El Deán': (672190, 2282962), 'Presa La Calera': (682327, 2263823),
 # ríos y canales: un punto sobre el cauce. La presa Corona atraviesa el Santiago: el punto es donde empieza el canal
 'Presa Corona': (699361, 2256865), 'Río Santiago': (679097, 2292161), 'Río Santiago, aguas arriba': (688688, 2262891),
 'Río Atemajac': (671484, 2291496), 'Río Atemajac, vista ciudad': (668210, 2290959), 'Río Atemajac, vista colomos': (665904, 2290839), 'Río Atemajac, vista barranca': (670322, 2291240),
 'San Juan de Dios': (673175, 2289565), 'San Juan de Dios, vista barranca': (673348, 2291373),
 'Río Blanco': (663236, 2298953), 'Arroyo de Osorio': (680351, 2285440), 'Arroyo Seco': (669760, 2275524), 'Canal Las Pintas': (677718, 2268268), 'Canal Las Pintas, donde termina': (673938, 2276490),
 # plantas. Potabilizadoras: SIAPA las numera 1 Miravalle, 2 Las Huertas, 3 San Gaspar (CEDHJ, Recomendación 10/2022; plan del agua, DC-03).
 # La 4, Toluquilla («PP4» en el plan del agua, AN-0005), no tiene nombre en OpenStreetMap: el directorio de INEGI (DENUE, nov 2026) la pone en
 # andador La Luna y andador Primavera, Santa María Tequepexpan. El punto es esa esquina, junto a la subestación «Siapa Toluquilla» de OSM.
 'Potabilizadora 1, Miravalle': (672662, 2280721), 'Potabilizadora 2, Las Huertas': (676840, 2279810), 'Potabilizadora 3, San Gaspar': (683268, 2288758),
 'Potabilizadora 4, Toluquilla': (667030, 2277970),
 'Tratadora El Ahogado': (681487, 2268494), 'Tratadora Agua Prieta': (673338, 2297732), 'Tratadora Río Blanco': (663268, 2297890),
 'Bombeo del acueducto Chapala': (693588, 2247611),
 # el último punto del acueducto nuevo, según su estudio (acueducto.csv)
 'Cerro del Cuatro': (670802, 2276907),
 # referencias de la ciudad
 'Guadalajara': (672000, 2286500), 'Guadalajara, vista canal': (673500, 2280400), 'Zapopan': (662000, 2292000), 'Tlaquepaque': (677500, 2281500), 'Tonalá': (684000, 2281500), 'Andares': (664500, 2289000),
 'Los Colomos': (667524, 2290345), 'Los Colomos, vista colomos': (667250, 2290150),
}
AGUA = ('Lago', 'Laguna', 'Presa', 'El Deán', 'Río', 'San Juan de Dios', 'Arroyo', 'Canal')
def secos(d, lugares=LUGARES):
    """Los nombres de agua cuyo punto no cae en agua pintada ni junto a un cauce pintado (unos 10 m, según lo ancho del trazo)."""
    import numpy as np
    d = Path(d); capa = lambda f, t, h, w: np.memmap(d / f, t, 'r', shape=(h, w)); mal = []
    vaso, suelo, rio = capa('agua.u8', np.uint8, 3800, 2800), capa('ciudad/suelo.u8', np.uint8, 19200, 19600), capa('ciudad/rios_d.f32', np.float32, 7600, 5600)
    for n, (x, y) in lugares.items():
        if not n.startswith(AGUA): continue
        r, c = int((2326000 - y) // 15), int((x - 636000) // 15); en_ciudad = 645000 <= x < 694000 and 2255000 < y <= 2303000
        if not (vaso[int((2326000 - y) // 30), int((x - 636000) // 30)] or en_ciudad and suelo[int((2303000 - y) // 2.5), int((x - 645000) // 2.5)] == 5 or rio[r - 1:r + 2, c - 1:c + 2].min() < 25): mal.append(n)
    return mal
if __name__ == '__main__':
    mal = secos(Path(sys.argv[1] if len(sys.argv) > 1 else '~/Movies/agua-gdl/mapa-pintado').expanduser()); n = sum(k.startswith(AGUA) for k in LUGARES)
    print(f'{n - len(mal)} de {n} nombres de agua caen en el agua'); [print('  FUERA DEL AGUA:', k) for k in mal]; sys.exit(bool(mal))
