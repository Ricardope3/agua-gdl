"""Los nombres de lugares de /guadalajara-3d: parques, escuelas, hospitales, museos, mercados, templos, monumentos y colonias.
python3 lugares.py [CARPETA] [SALIDA]     CARPETA: ~/Movies/agua-gdl/ciudad-3d/osm-lugares (consultas en lugares_baja.sh); SALIDA: web/capas-3d. No baja nada. --ve los imprime.

lugares.json: v, version; tipos; n = [nombre, tipo, rango, x, y, x, y…]. Metros del visor. Rango 1 se lee desde toda la ciudad y 4 sólo de cerca (LIM en web/guadalajara-3d-lugares.js).
Los puntos que siguen al primero caen dentro de la orilla del lugar: si el centro queda fuera de la pantalla, el nombre se pone en el más cercano a donde se mira.
Los nombres son los de OpenStreetMap, corregidos (nombres.py) y, los más buscados, dichos como los dice la gente (FIJO). Lo que no es un lugar público conocido se queda fuera."""
import collections, hashlib, json, math, re, sys, unicodedata
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent; REPO = AQUI.parents[1]; sys.path[:0] = [str(AQUI), str(REPO / 'experiments/animacion/terreno-pintado')]
from calles import utm
from nombres import limpia
a = [q for q in sys.argv[1:] if q != '--ve']; ORI = Path(a[0] if a else '~/Movies/agua-gdl/ciudad-3d/osm-lugares').expanduser(); SAL = Path(a[1]) if len(a) > 1 else REPO / 'web/capas-3d'
O = np.array(json.load(open(REPO / 'web/ciudad/indice.json'))['origen'])
osm = lambda n: json.load(open(ORI / f'{n}.json'))['elements']
pts = lambda lon, lat: np.asarray(utm(np.asarray(lat, float), np.asarray(lon, float))) - O
llano = lambda s: re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).strip()

# verde, agua, deporte, cultura, hospital, escuela, compras, templo, gobierno, monumento, diversión, panteón, transporte, colonia
TIPOS = ['parque', 'agua', 'deporte', 'cultura', 'hospital', 'escuela', 'compras', 'templo', 'gobierno', 'monumento', 'diversion', 'panteon', 'transporte', 'colonia', 'cerro']

# lo que todos buscan: nombre en OSM (sin acentos): (cómo se lee, tipo, rango)
FIJO = {llano(k): v for k, v in {
    'Área de Protección de Flora y Fauna La Primavera': ('Bosque La Primavera', 'parque', 1), 'Bosque Los Colomos': ('Bosque Los Colomos', 'parque', 1), 'Parque Metropolitano': ('Parque Metropolitano', 'parque', 1),
    'Parque General Luis Quintanar': ('Parque General Luis Quintanar', 'parque', 1), 'Bosque Centinela, Área De Preservación Ecológica': ('Bosque El Centinela', 'parque', 1),
    'Área de Protección Hidrológica Municipal Bosque el Nixticuil - San Estebán - el Diente': ('Bosque El Nixticuil', 'parque', 1), 'Zona de Recuperación Ambiental Cerro El Tajo': ('Cerro El Tajo', 'cerro', 1),
    'Zoológico Guadalajara': ('Zoológico Guadalajara', 'diversion', 1), 'Aeropuerto Internacional de Guadalajara Don Miguel Hidalgo y Costilla': ('Aeropuerto de Guadalajara', 'transporte', 1),
    'Nueva Central Camionera de Guadalajara': ('Central Nueva de autobuses', 'transporte', 1), 'Parque Agua Azul': ('Parque Agua Azul', 'parque', 1), 'Guadalajara Country Club': ('Guadalajara Country Club', 'deporte', 1),
    'Bosque Pedagógico del Agua': ('Bosque Pedagógico del Agua, Colomos III', 'parque', 2), 'Parque de la Solidaridad': ('Parque de la Solidaridad', 'parque', 1), 'Parque Mirador Independencia': ('Parque Mirador Independencia', 'parque', 2),
    'Parque Alcalde': ('Parque Alcalde', 'parque', 2), 'Parque Ávila Camacho': ('Parque Ávila Camacho', 'parque', 2), 'Parque Morelos': ('Parque Morelos', 'parque', 2), 'Parque González Gallo': ('Parque González Gallo', 'parque', 2), 'Parque Liberación': ('Parque Liberación', 'parque', 2),
    'Parque Lineal Rio Atemajac': ('Parque Lineal Río Atemajac', 'parque', 2), 'Bosque Urbano Eça Do Queirós': ('Bosque Urbano Eça de Queirós', 'parque', 2), 'Bosque Urbano Tlaquepaque': ('Bosque Urbano Tlaquepaque', 'parque', 2), 'Parque Ecológico Cerro de la Reina': ('Cerro de la Reina', 'parque', 2),
    'Parque Mirador Dr. Atl': ('Parque Mirador Dr. Atl', 'parque', 2), 'Glorieta Chapalita': ('Glorieta Chapalita', 'parque', 2), 'Plaza de Armas': ('Plaza de Armas', 'monumento', 3), 'Plaza de la Liberacion': ('Plaza de la Liberación', 'monumento', 2), 'Plaza Fundadores': ('Plaza Fundadores', 'monumento', 3),
    'Plaza de las Américas (Juan Pablo II)': ('Plaza de las Américas', 'monumento', 2), 'Plaza de La Bandera': ('Plaza de la Bandera', 'monumento', 2), 'Plaza de las 9 esquinas': ('Las Nueve Esquinas', 'monumento', 2), 'Jardin Hidalgo': ('Jardín Hidalgo', 'monumento', 2), 'Plaza Bicentenario': ('Plaza Bicentenario', 'parque', 3),
    'Plaza Rotonda de los Jalisciences Ilustres': ('Rotonda de los Jaliscienses Ilustres', 'monumento', 2), 'Glorieta de los Niños Héroes': ('Glorieta de los Niños Héroes', 'monumento', 2), 'Glorieta Colón': ('Glorieta Colón', 'monumento', 3), 'Monumento a la Madre': ('Monumento a la Madre', 'monumento', 3),
    'Monumento a La Bandera': ('Monumento a la Bandera', 'monumento', 3), 'Plaza de los Mariachis': ('Plaza de los Mariachis', 'monumento', 2), 'Plaza de la República': ('Plaza de la República', 'monumento', 3), 'Parque de la Revolución': ('Parque Revolución (Parque Rojo)', 'parque', 2), 'Glorieta del Charro': ('Glorieta del Charro', 'monumento', 3),
    'Los Cubos': ('Los Cubos', 'monumento', 3), 'La Estampida': ('La Estampida', 'monumento', 2), 'Escultura La Estampida': ('La Estampida', 'monumento', 2), 'Complejo Arqueologico El Ixtepete': ('Zona arqueológica El Ixtépete', 'monumento', 2), 'Fuente de la Inmolación Quetzalcóatl': ('Inmolación de Quetzalcóatl', 'monumento', 3), 'El Friso de los Fundadores': ('Friso de los Fundadores', 'monumento', 3),
    'Acueducto Gabriel Castaños': ('Acueducto Gabriel Castaños', 'agua', 3), 'Monumento Aguas de Guadalajara 1903': ('Monumento Aguas de Guadalajara, 1903', 'agua', 3), 'Caja De Agua': ('Caja de agua', 'agua', 4), 'Los Tinacos': ('Los Tinacos', 'agua', 3), 'Puente de las Damas': ('Puente de las Damas', 'monumento', 3), 'Memorial a las Mujeres víctimas de feminicidio': ('Memorial a las mujeres víctimas de feminicidio', 'monumento', 3),
    'Locomotora 3027': ('Locomotora 3027', 'monumento', 3), 'Ex Convento del Carmen': ('Exconvento del Carmen', 'cultura', 2), 'CINE VARIEDADES-LARVA (1940) ART DÉCO.': ('LARVA, antiguo Cine Variedades', 'cultura', 3),
    'Palacio de Gobierno': ('Palacio de Gobierno', 'gobierno', 2), 'Ayuntamiento de Guadalajara': ('Ayuntamiento de Guadalajara', 'gobierno', 2), 'Palacio Municipal de Zapopan': ('Palacio Municipal de Zapopan', 'gobierno', 2), 'Congreso del Estado Libre y Soberano de Jalisco': ('Congreso de Jalisco', 'gobierno', 2),
    'Casa Jalisco - Vivienda del gobernador del estado en turno': ('Casa Jalisco', 'gobierno', 2), 'Palacio Federal': ('Palacio Federal', 'gobierno', 2), 'Palacio de Justicia del Estado de Jalisco': ('Palacio de Justicia', 'gobierno', 2), 'Ciudad Judicial': ('Ciudad Judicial', 'gobierno', 2), 'Penal de Puente Grande': ('Penal de Puente Grande', 'gobierno', 2),
    'Consulado General de los Estados Unidos de América en Guadalajara': ('Consulado de Estados Unidos', 'gobierno', 3),
    'Expo Guadalajara': ('Expo Guadalajara', 'cultura', 1), 'Expo Ganadera - Unión Ganadera Regional de Jalisco': ('Expo Ganadera', 'cultura', 2), 'Auditorio Telmex': ('Auditorio Telmex', 'cultura', 2), 'Conjunto Santander de Artes Escénicas': ('Conjunto Santander de Artes Escénicas', 'cultura', 2), 'Teatro Diana': ('Teatro Diana', 'cultura', 2),
    'Auditorio Benito Juárez': ('Auditorio Benito Juárez', 'cultura', 2), 'Fiestas de Octubre Guadalajara': ('Fiestas de Octubre', 'diversion', 2), 'Biblioteca Pública del Estado de Jalisco Juan José Arreola': ('Biblioteca Juan José Arreola', 'cultura', 2), 'Biblioteca Iberoamericana Octavio Paz': ('Biblioteca Octavio Paz', 'cultura', 3), 'Museo de Ciencias Ambientales': ('Museo de Ciencias Ambientales', 'cultura', 2),
    'Museo Regional de Guadalajara': ('Museo Regional', 'cultura', 2), 'Museo de Arte de Zapopan': ('MAZ, Museo de Arte de Zapopan', 'cultura', 2), 'Museo de la Ciudad': ('Museo de la Ciudad', 'cultura', 3), 'Museo de Paleontología de Guadalajara': ('Museo de Paleontología', 'cultura', 3), 'Teatro Experimental de Jalisco': ('Teatro Experimental', 'cultura', 3),
    'Museo del Ejercito y Fuerza Aerea Méxicana (Cuartel Colorado)': ('Museo del Ejército, Cuartel Colorado', 'cultura', 3), 'Casa Taller José Clemente Orozco': ('Casa Taller José Clemente Orozco', 'cultura', 3), 'Museo de Arqueología de Occidente "Parres Arias"': ('Museo de Arqueología de Occidente', 'cultura', 3), 'JAPI Jalisco Paseo Interactivo': ('JAPI, Jalisco Paseo Interactivo', 'cultura', 2),
    'Planetario y Centro Interactivo de Jalisco LUNARIA': ('Planetario Lunaria', 'cultura', 2), 'Museo Panteón de Belén': ('Panteón de Belén', 'panteon', 2), 'Panteón de Belén': ('Panteón de Belén', 'panteon', 2), 'Palacio de la Cultura y la Comunicación (PALCCO)': ('PALCCO', 'cultura', 2), 'Museo de Ripley´s Aunque usted no lo crea!': ('Museo Ripley', 'cultura', 4), 'Museo de Cera Guadalajara': ('Museo de Cera', 'cultura', 3),
    'Teatro Guadalajara del IMSS': ('Teatro Guadalajara del IMSS', 'cultura', 3), 'Foro de Arte y Cultura': ('Foro de Arte y Cultura', 'cultura', 3), 'Teatro Alarife Martín Casillas': ('Teatro Alarife Martín Casillas', 'cultura', 3), 'Concha Acústica Agua Azul': ('Concha Acústica', 'cultura', 3), 'Museo de las Artes Populares de Jalisco': ('Museo de las Artes Populares', 'cultura', 3), 'Museo Etnografico Huichol Wixárika': ('Museo Huichol Wixárika', 'cultura', 3),
    'Museo Regional de la Cerámica': ('Museo Regional de la Cerámica', 'cultura', 3), 'Museo Naciona de la Ceramica': ('Museo Nacional de la Cerámica', 'cultura', 3), 'Museo del Periodismo y Artes Gráficas': ('Museo del Periodismo', 'cultura', 3), 'Instituto de la Artesanía Jalisciense': ('Instituto de la Artesanía Jalisciense', 'cultura', 3), 'Centro Cultural Constitución': ('Centro Cultural Constitución', 'cultura', 3),
    'Acuario Michin': ('Acuario Michin', 'diversion', 2), 'Zoologico Villa Fantasía': ('Villa Fantasía', 'diversion', 2), 'Kartódromo Checo Pérez': ('Kartódromo Checo Pérez', 'deporte', 3),
    'Estadio 3 de Marzo': ('Estadio 3 de Marzo', 'deporte', 2), 'Estadio Panamericano': ('Estadio Panamericano', 'deporte', 2), 'Estadio Tlaquepaque': ('Estadio Tlaquepaque', 'deporte', 3), 'Coliseo olímpico': ('Coliseo Olímpico', 'deporte', 3), 'Arena Guadalajara': ('Arena Guadalajara', 'deporte', 2), 'Arena Coliseo': ('Arena Coliseo', 'deporte', 2), 'Plaza de Toros Nuevo Progreso': ('Plaza de Toros Nuevo Progreso', 'deporte', 2),
    'Lienzo Charro Ignacio Zermeño Padilla': ('Lienzo Charro Ignacio Zermeño', 'deporte', 3), 'Unidad Deportiva CODE Revolución': ('CODE Revolución', 'deporte', 2), 'CODE Paradero': ('CODE Paradero', 'deporte', 2), 'CODE Metropolitano': ('CODE Metropolitano', 'deporte', 2), 'Unidad Deportiva López Mateos': ('Unidad Deportiva López Mateos', 'deporte', 2),
    'Hospital Civil Fray Antonio Alcalde': ('Hospital Civil Fray Antonio Alcalde', 'hospital', 2), 'HOSPITAL CIVIL NUEVO Dr. Juan I. Menchaca': ('Hospital Civil Juan I. Menchaca', 'hospital', 2), 'Hospital Civil de Oriente': ('Hospital Civil de Oriente', 'hospital', 2), 'Centro Médico de Occidente IMSS': ('Centro Médico de Occidente, IMSS', 'hospital', 1), 'Hospital General De Occidente': ('Hospital General de Occidente (Zoquipan)', 'hospital', 2),
    'Hospital General de Zapopan (Civil) (Hospitalito)': ('Hospital General de Zapopan, «Hospitalito»', 'hospital', 2), 'Hospital Regional ISSSTE': ('Hospital Regional del ISSSTE', 'hospital', 2), 'CAISAME': ('CAISAME, salud mental', 'hospital', 3), 'Hospital Regional General 180': ('Hospital General Regional 180, IMSS', 'hospital', 2), 'Hospital General Regional Clinica #46': ('Hospital General Regional 46, IMSS', 'hospital', 2), 'Hospital Militar': ('Hospital Militar', 'hospital', 2),
    'Hospital Dermatologico': ('Instituto Dermatológico', 'hospital', 3), 'Cruz Roja Mexicana Delegacion Estatal Jalisco': ('Cruz Roja', 'hospital', 2), 'México Americano': ('Hospital México Americano', 'hospital', 3), 'Centro Medico Puerta de Hierro': ('Centro Médico Puerta de Hierro', 'hospital', 3), 'IMSS Unidad Medica Familiar 1': ('Clínica 1, IMSS', 'hospital', 3),
    'Centro Universitario de Ciencias Biológicas y Agropecuarias (CUCBA)': ('CUCBA, Universidad de Guadalajara', 'escuela', 2), 'Centro Universitario de Ciencias Económico Administrativas - CUCEA': ('CUCEA, Universidad de Guadalajara', 'escuela', 2), 'Centro Univesitario de Ciencias Exactas e Ingenierías': ('CUCEI, Universidad de Guadalajara', 'escuela', 2), 'Centro Universitario de Tonalá': ('CUTonalá, Universidad de Guadalajara', 'escuela', 2),
    'Centro Universitario de Tlaquepaque': ('CUTlaquepaque, Universidad de Guadalajara', 'escuela', 2), 'Centro Universitario de Guadalajara': ('CUGuadalajara, Universidad de Guadalajara', 'escuela', 2), 'Centro Universitario de Ciencias Sociales y Humanidades - CUCSH': ('CUCSH, Universidad de Guadalajara', 'escuela', 2), 'Centro Universitario de Ciencias de la Salud - CUCS;Facultad de Odontologia UDG': ('CUCS, Universidad de Guadalajara', 'escuela', 2), 'Centro Universitario de Arte, Arquitectura y Diseño - CUAAD': ('CUAAD, Universidad de Guadalajara', 'escuela', 2),
    'Centro Cultural Universitario': ('Centro Cultural Universitario', 'cultura', 2), 'Universidad Autonoma de Guadalajara': ('Universidad Autónoma de Guadalajara', 'escuela', 2), 'Tec de Monterrey campus Guadalajara': ('Tec de Monterrey', 'escuela', 2), 'ITESO': ('ITESO', 'escuela', 2), 'Universidad del Valle de Atemajac': ('UNIVA', 'escuela', 2), 'Universidad Panamericana Campus Guadalajara': ('Universidad Panamericana', 'escuela', 2), 'Universidad Tecnológica de Jalisco': ('Universidad Tecnológica de Jalisco', 'escuela', 2),
    'Benemérita y Centenaria Escuela Normal de Jalisco': ('Escuela Normal de Jalisco', 'escuela', 2), 'Centro de Enseñanza Tecnica Industrial Plantel Colomos': ('CETI Colomos', 'escuela', 2), 'Centro de Enseñanza Tecnica Industrial': ('CETI', 'escuela', 3), 'Escuela Politécnica Ing. Jorge Matute Remus': ('Politécnica Jorge Matute Remus', 'escuela', 3), 'Escuela Preparatoria Vocacional': ('Preparatoria Vocacional', 'escuela', 3), 'Preparatoria De Jalisco': ('Preparatoria de Jalisco', 'escuela', 3),
    'Instituto de Astronomía y Meteorología': ('Instituto de Astronomía y Meteorología', 'escuela', 3), 'Antiguo Colegio del  Aire': ('Antiguo Colegio del Aire', 'escuela', 3), 'Escuela Superior de Educación Física del Estado de Jalisco (ESEF JAL)': ('Escuela Superior de Educación Física', 'escuela', 3),
    'Mercado Corona': ('Mercado Corona', 'compras', 2), 'Mercado Alcalde': ('Mercado Alcalde', 'compras', 2), 'Mercado Santa Teresita': ('Mercado de Santa Tere', 'compras', 2), 'Mercado del Mar Zapopan': ('Mercado del Mar', 'compras', 2), 'Mercado IV Centenario': ('Mercado IV Centenario', 'compras', 3), 'Tianguis del Sol': ('Tianguis del Sol', 'compras', 3), 'Mercado Felipe Angeles': ('Mercado Felipe Ángeles', 'compras', 3),
    'Plaza del Sol': ('Plaza del Sol', 'compras', 2), 'Galerías Guadalajara': ('Galerías Guadalajara', 'compras', 2), 'Forum Tlaquepaque': ('Forum Tlaquepaque', 'compras', 2), 'Centro Comercial Andares': ('Andares', 'compras', 1), 'Mercado de Abastos de Guadalajara': ('Mercado de Abastos', 'compras', 2), 'La Gran Plaza': ('La Gran Plaza', 'compras', 2), 'Plaza Patria': ('Plaza Patria', 'compras', 2), 'Plaza México': ('Plaza México', 'compras', 2), 'Midtown Jalisco': ('Midtown Jalisco', 'compras', 2), 'Centro Magno': ('Centro Magno', 'compras', 3), 'Centro Sur': ('Centro Sur', 'compras', 2),
    'The Landmark Guadalajara': ('The Landmark', 'compras', 3), 'Centro Comercial Plaza Lomas': ('Plaza Lomas', 'compras', 3), 'Centro Comercial Toluquilla': ('Centro Comercial Toluquilla', 'compras', 3), 'Nueva Central Plaza': ('Nueva Central Plaza', 'compras', 3),
    'Panteón Guadalajara': ('Panteón Guadalajara', 'panteon', 2), 'Panteón Jardín': ('Panteón Jardín', 'panteon', 2), 'Panteón de Mezquitán': ('Panteón de Mezquitán', 'panteon', 2), 'Central Vieja de Guadalajara': ('Central Vieja de autobuses', 'transporte', 2), 'Terminal 1': ('Terminal 1', 'transporte', 4), 'Terminal zapopan': ('Terminal Zapopan', 'transporte', 3),
    'Guadalajara Mexico Temple': ('Templo de Guadalajara, Iglesia de Jesucristo', 'templo', 3), 'Templo Sede Internacional de la Iglesia La Luz del Mundo': ('Templo sede de La Luz del Mundo', 'templo', 2), 'Santuario de Nuestra Señora de Guadalupe': ('Santuario de Guadalupe', 'templo', 2), 'Templo de Nuestra Señora del Carmen': ('Templo del Carmen', 'templo', 3), 'Santuario Mártires de Cristo Rey': ('Santuario de los Mártires', 'templo', 2), 'Sagrario Metropolitano': ('Sagrario Metropolitano', 'templo', 3), 'Parroquia San Pedro Apóstol': ('Parroquia de San Pedro', 'templo', 3),
    'Santuario de Nuestra Señora de la Soledad': ('Santuario de la Soledad', 'templo', 3), 'Iglesia San Juan Bautista': ('Iglesia de San Juan Bautista', 'templo', 3), 'Universidad del Valle de México Campus Zapopan': ('UVM Zapopan', 'escuela', 3), 'Parque y Unidad Deportiva General Lázaro Cárdenas': ('Parque General Lázaro Cárdenas', 'parque', 3), 'Jardín Botánico del Bosque Pedagógico del Agua': ('Jardín Botánico, Colomos III', 'parque', 3),
    'Hospital Materno Infantil de San Martín de Las Flores': ('Hospital Materno Infantil San Martín', 'hospital', 3), 'Colegio de Bachilleres del Estado de Jalisco 1': ('Colegio de Bachilleres 1', 'escuela', 4), 'Escuela de Artes Plásticas, Universidad de Guadalajara': ('Escuela de Artes Plásticas, UdeG', 'escuela', 3), 'Ex-Claustro de San Agustin-Escuela de Música de la UDG': ('Escuela de Música, UdeG', 'escuela', 3),
    'Unidad Deportiva del Sindicato de Trabajadores del Seguro Social': ('Unidad Deportiva del Sindicato del IMSS', 'deporte', 4), 'Templo Tetlan “Purísima Concepción de Tetlan”': ('Templo de la Purísima, Tetlán', 'templo', 4), 'Parroquia de Nuestra Señora de la Medalla Milagrosa': ('Parroquia de la Medalla Milagrosa', 'templo', 4), 'Templo de Nuestra Señora de San Juan de los Lagos': ('Templo de San Juan de los Lagos', 'templo', 4),
    'Templo de San Luis Gonzaga y Santo Toribio Romo': ('Templo de San Luis Gonzaga', 'templo', 4), 'Templo de Talpita (Santuario de Nuestra Señora de Talpa)': ('Templo de Talpita', 'templo', 3), 'Plaza de las Ciudades Hermanas de Tlaquepaque': ('Plaza de las Ciudades Hermanas', 'parque', 4),
    'Plaza Tapatía': ('Plaza Tapatía', 'monumento', 2), 'Centro Cultural "El Refugio"': ('Centro Cultural El Refugio', 'cultura', 2), 'Cerro del Cuatro': ('Cerro del Cuatro', 'cerro', 1), 'Cerro del Tesoro': ('Cerro del Tesoro', 'cerro', 2), 'Cineteca Universidad de Guadalajara': ('Cineteca, Universidad de Guadalajara', 'cultura', 3),
    'Palacio de las Vacas': ('Palacio de las Vacas', 'cultura', 3), 'Plaza Punto São Paulo': ('Punto São Paulo', 'compras', 3), 'Villa Panamericana': ('Villa Panamericana', 'monumento', 3), 'Cola de Caballo': ('Cascada Cola de Caballo', 'agua', 2), 'Tianguis Tonalá': ('Tianguis de Tonalá', 'compras', 2),
    'Prepa | Universidad IEHP': ('Universidad IEHP', 'escuela', 4), 'Parque Central juegos': ('Parque Central', 'parque', 4), 'Area de Juegos Santa Fe - Parque': ('Área de juegos Santa Fe', 'parque', 4),
    'Las Cañadas Golf Club': ('Club de Golf Las Cañadas', 'deporte', 2)}.items()}
# ya los nombra guadalajara-3d.js, sobre su modelo, o son la misma cosa dicha otra vez
YA = {llano(k) for k in ['Plazoleta de las Tres Gracias', 'Las Tres Gracias', 'Palacio de Justicia del Estado de Jalisco', 'Vía RecreActiva', 'Fuente de Sergio Bustamante', 'Sky Zoo', 'Monkey Land', 'Herpetario', 'Selva Tropical', 'Hyatt Regency Andares', 'Hotel Hyatt Regency', 'Biblioteca Juan José Arreola', 'Biblioteca Pública del Estado de Jalisco Juan José Arreola', 'Biblioteca Pública del Estado de Jalisco "Juan José Arreola"', 'Auditorio Telmex', 'Condominio Guadalajara', 'Palacio de Justicia', 'Casa Jalisco - Vivienda del gobernador del estado en turno', 'Casa Jalisco', 'plaza de las 9 esquinas', 'plaza de las nueve esquinas', 'las 9 esquinas', 'las nueve esquinas', 'nueve esquinas', '9 esquinas', 
    'arena coliseo', 'arena coliseo wrestling', 
    'Morelos', 'Animales de concreto', 'Monumento a Morelos', 
    'Parroquia Dulce Nombre de Jesús', 'Dulce Nombre de Jesús', 
    'Nuestra Señora del Rosario', 
    'Museo Regional de la Cerámica', 
    'Centro Cultural "El Refugio"', 'Centro Cultural El Refugio',
    'Templo Sede Internacional de la Iglesia La Luz del Mundo', 'Templo sede de La Luz del Mundo', 'Parroquia San Gaspar', 'Santuario de los Mártires', 'Santuario Mártires de Cristo Rey', 'Templo Martires de Cristo Rey', 'Santuario de la Soledad', 'Santuario de Nuestra Señora de la Soledad', 'Parroquia de San Pedro', 'Parroquia San Pedro Apóstol', 'Teatro Diana', 'Museo Del Periodismo', 'Museo del Periodismo y Artes Gráficas', 'Museo del Periodismo', 'Biblioteca Iberoamericana Octavio Paz', 'La Estampida', 'Escultura La Estampida', 'Glorieta de los Niños Héroes', 'Concha Acústica Agua Azul', 'Teatro Experimental de Jalisco', 'Parque de la Revolución', 'Mercado Corona', 'Museo Panteón de Belén', 'Panteón de Belén', 'Ayuntamiento de Guadalajara', 'Palacio Municipal de Guadalajara', 'Palacio Municipal', 'Museo Regional', 'Museo Regional de Guadalajara', 'Fuente de la Inmolación Quetzalcóatl', 'Mercado Libertad (San Juan de Dios)', 'Templo de Aránzazu', 'Santuario Arquidiocesano de Nuestra Señora de Guadalupe', 'Santuario de Nuestra Señora de Guadalupe', 'Templo de Nuestra Señora del Carmen', 'Templo de San José de Gracia', 'Templo de Santa Mónica', 'Iglesia de San Agustin', 'Templo de San Agustín', 'Templo de Santa María de Gracia', 'Iglesia de La Merced', 'Templo de La Merced', 'Templo de San Felipe Neri', 'Templo de San Juan de Dios', 'Parroquia de San José de Analco', 'Templo de San Sebastián de Analco', 'Templo de Jesús María', 'Templo de Capuchinas', 'F7 Ponteveedra', 'G.u.s.a', 'Capillas Navarro', 'Hospital Regional Dr. Valentín Gómez Farías', 'Templo San José Analco', 'Parque azulejos', 'Teatro Variedades', 'CERRO LAS PLANILLAS',
    'Catedral de la Asunción de María Santísima', 'Basílica de Nuestra Señora de Zapopan', 'Puente Matute Remus', 'Instituto Cultural Cabañas', 'Teatro Degollado', 'Los Arcos', 'La Minerva', 'Glorieta Minerva', 'Estadio Akron', 'Estadio Jalisco', 'Parián', 'Zona turistica Parian de San Pedro Tlaquepaque', 'Arcos de Zapopan', 'Arcos del Milenio',
    'Santuario del Sagrado Corazón de Jesús', 'Palacio Municipal Tonalá', 'Mercado Municipal Tonalá', 'Represa El Ahogado', 'Presa de las Pintas', 'Rotonda de Los Ilustres Jalisiences', 'Zona Restringida', 'Templo Expiatorio', 'Templo Expiatorio del Santísimo Sacramento', 'P. Entrada', 'Paseo de la Fauna Mexicana', 'Área de Protección Ambiental y Protección al Arroyo', 'Foro Expo Guadalajara', 'Teatro al aire libre',
    'Bosque el Nixticuil', 'Cerro de la Reina', 'Glorieta del Cuervo', 'Centro Universitario De Ciencias Biologicas Y Agropecuarias', 'Centro Universitario de Ciencias de la Salud', 'Parque Coto Cristal', 'Cerro El Tajo - Cerro Pelón', 'Jardineras', 'Área verde', 'Parque recreativo', 'Área natural', 'Parque y área de recreación', 'Parque Recreactivo', 'Iglesia Nuestra Señora de Bugambilias', 'Extensión Parque Principa', 'Parque P. Ketosteril', 'Urban Center', 'Mueblería Viu', 'Acord de México', 'FiPa Software', 'Super La Playa', 'Sodimac La Cima', 'Glorieta Principal', 'Glorieta Central', 'Domo deportivo', 'Gimnasio de Usos Múltiples', 'Parque publico', 'Parque Público', 'Templo nuevo parroquia de Zalatitán', 'Jardines', 'Antiguo Pueblo de Arcediano', 'Parque de Juegos - LaBase', 'El Tapatio', 'Hospital General de Occidente Zoquipan', 'Hospital Ángel Leaño', 'Planetario Guadalajara', 'Presa de aguas residuales Agua Prieta', 'Museo Del Periodismo', 'Museo de la ceramica', 'Pueblo Abandonado Las Juntas', 'Museo del pino', 'Tarántulas de México',
    'Área de Protección Estatal Barrancas de los Ríos Santiago y Verde', 'Área Municipal de Protección Hidrológica Barranca del Río Santiago', 'Monumento a Los Niños Héroes', 'Plaza Cihualpilli', 'Museo de las Artes UDG', 'Las Nueve Esquinas', 'Parque Revolución', 'Templo el Calvario', 'Parque Caja de Agua', 'Parque Parques de Tesistán', 'Parque San Felipe 2.0', 'Parroquia San José de Tomás y de Aquino', 'Museo de Paleontología de Guadalajara "Federico A. Solórzano Barreto"']}

# ---- orillas: polígonos en metros, con sus huecos ----
def anillos(q):
    if q['type'] == 'way': return [pts([p['lon'] for p in q['geometry']], [p['lat'] for p in q['geometry']])] if 'geometry' in q else []
    T = [np.round(pts([p['lon'] for p in m['geometry']], [p['lat'] for p in m['geometry']]), 2) for m in q.get('members', []) if m['type'] == 'way' and m.get('geometry')]; R = []
    while T:
        r = T.pop()
        while np.hypot(*(r[0] - r[-1])) > .5:
            i = next((i for i, t in enumerate(T) if min(np.hypot(*(t[0] - r[-1])), np.hypot(*(t[-1] - r[-1]))) < .5), None)
            if i is None: break
            t = T.pop(i); r = np.r_[r, t[1:] if np.hypot(*(t[0] - r[-1])) < .5 else t[::-1][1:]]
        R.append(r)
    return R
area = lambda p: abs(float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))) / 2
def dentro(P, R):
    s = np.zeros(len(P), bool)
    for r in R:
        for (x0, y0), (x1, y1) in zip(r, np.roll(r, -1, 0)):
            if y0 != y1: s ^= ((P[:, 1] < y0) != (P[:, 1] < y1)) & (P[:, 0] < (x1 - x0) * (P[:, 1] - y0) / (y1 - y0) + x0)
    return s
def orilla(P, R):
    d = np.full(len(P), 1e9)
    for r in R:
        A, B = r, np.roll(r, -1, 0); U = B - A; L = np.maximum((U ** 2).sum(1), 1e-9)
        for i in range(0, len(P), 400): Q = P[i:i + 400, None] - A; t = np.clip((Q * U).sum(2) / L, 0, 1); d[i:i + 400] = np.minimum(d[i:i + 400], np.hypot(*(Q - t[..., None] * U).transpose(2, 0, 1)).min(1))
    return d
CAJA = np.array([[-24000, -21000], [16000, 14000]])   # lo que tiene relieve fino: más allá no hacen falta puntos
def puntos(R):
    """El de en medio, sin pegarse a la orilla, y los que hagan falta para que ninguno quede lejos de otro."""
    E = np.concatenate(R); lo, hi = np.maximum(E.min(0), CAJA[0]), np.minimum(E.max(0), CAJA[1])
    if (hi <= lo).any(): return None
    g = max((hi - lo).max() / 45, 6); G = np.stack(np.meshgrid(np.arange(lo[0] + g / 2, hi[0], g), np.arange(lo[1] + g / 2, hi[1], g)), -1).reshape(-1, 2); G = G[dentro(G, R)]
    if not len(G): return None
    d = orilla(G, R); i = int((np.minimum(d, d.max() * .6) - .35 * np.hypot(*(G - G.mean(0)).T)).argmax()); S = [G[i]]; paso = max(170, math.sqrt(len(G)) * g / 5); H = G[d > min(45, d[i] * .45)]; m = np.hypot(*(H - S[0]).T)
    while len(H) and m.max() > paso and len(S) < 34: j = int(m.argmax()); S.append(H[j]); m = np.minimum(m, np.hypot(*(H - H[j]).T))
    return np.array(S)
FORMA = {}
for q in osm('orillas') + osm('orillas2'):
    R = [r for r in anillos(q) if len(r) > 3]
    if R: FORMA[q['type'], q['id']] = R

# ---- qué es y cuánto pesa ----
def clase(q, ha):
    """(tipo, rango) o nada. ha: hectáreas."""
    t, n = q['tags'], q['tags']['name']; de = lambda k: t.get(k, ''); por = lambda *c: next((i + 1 for i, v in enumerate(c) if v and ha >= v), 4); es = lambda r: re.search(r, n, re.I)
    if de('leisure') in ('park', 'garden', 'nature_reserve') or de('boundary') == 'protected_area' or de('landuse') == 'forest' or de('natural') == 'wood': return ('deporte' if es('deportiv') else 'parque', por(0, 10, 1.6)) if es('parque|bosque|jard[ií]n|plaza|plazoleta|unidad|glorieta|rotonda|alameda|cerro|mirador|paseo|arboretum|camell[oó]n|lago|explanada|área') and not es('exclusiv|estacionamiento|privad|coto|cluster|condominio|etapa|comodato|extensi|^plaza vd|camell[oó]n|^terraza|parque b |canino') else None
    if de('natural') == 'peak': return 'cerro', 2
    if de('natural') == 'spring': return 'agua', 3
    if de('natural') == 'water': return ('agua', por(0, 15, 1)) if es('presa|lago|laguna|represa|vaso|estanque|de[aá]n') else None
    if de('landuse') == 'cemetery': return 'panteon', por(0, 15, .3)
    if de('leisure') == 'golf_course': return 'deporte', 2
    if de('leisure') == 'stadium': return 'deporte', 3
    if de('leisure') == 'sports_centre': return ('deporte', por(0, 0, 5)) if es('unidad|deportiv|club|code|canchas|lienzo|gimnasio|alberca') else None
    if de('tourism') == 'zoo' or de('tourism') == 'aquarium': return 'diversion', 3
    if de('tourism') == 'museum': return ('cultura', 3) if es('museo|casa') else None
    if de('amenity') == 'theatre' or de('amenity') == 'arts_centre': return ('cultura', 4) if es('teatro|foro|auditorio|centro cultural') and not es('central$|^auditorio$') else None
    if de('amenity') == 'library': return ('cultura', 4) if es('^biblioteca .{8}|archivo') else None
    if de('amenity') == 'hospital': return ('hospital', por(0, 0, .8)) if es(r'^(hospital|cruz|centro (m[eé]dico|de salud)|cl[ií]nica|imss cl|sanatorio|u\.?m\.?f|unidad (de med|m[eé]d))') and len(n) > 9 else None
    if de('amenity') in ('university', 'college'): return ('escuela', por(0, 9, 1)) if (ha > .3 or not es('^(universidad|centro univ|instituto|une)')) and es(r'^(universidad|centro universitario|instituto tec|uvm|unitec|une\b|escuela (pol|prep|sup)|prep|cecyt|cecati|conalep|colegio de bach)') else None
    if de('amenity') == 'marketplace': return ('compras', 3) if es(r'^(mercado|tianguis) .{3}') and not es('rough|end point') else None
    if de('shop') == 'mall': return ('compras', por(0, 6, 1.5)) if not es('soriana|walmart|bodega') else None
    if de('amenity') == 'place_of_worship': return ('templo', 4) if es('^(templo|parroquia|santuario|capilla|iglesia|bas[ií]lica|catedral|cuasi)') and len(n) > 14 else None
    return None

CONOCIDAS = {llano(k) for k in 'Americana|Arcos Vallarta|Providencia 1a Sección|Chapalita|Analco|Mezquitán|Oblatos|Huentitán El Bajo|Jardines del Bosque|Ciudad Granja|Miravalle|Lomas de Polanco|Las Pintas|Santa Anita|Tesistán|San Juan de Ocotán|Atemajac del Valle|Constitución|Jardines de Tabachines|La Estancia|Las Arboledas|Ciudad del Sol|Puerta de Hierro|Valle Real|Santa Margarita|Santa Cecilia|Del Fresno|Moderna|Ladrón de Guevara|Las Águilas|La Calma|Loma Dorada|Independencia|San Andrés|Tetlán|Seattle|La Tuzanía|Ciudad Bugambilias|Mexicaltzingo|Monraz|El Batán|Nextipac|Coyula|San Martín de Las Flores|Las Juntas|Zapopan Centro|Santa Teresita|El Colli Urbano|Hacienda Santa Fe|Jardines Universidad|Colinas de San Javier|El Retiro|Polanco|Zalatitán|Toluquilla|Jardines Alcalde|Hacienda Santa Fe|Villas de San Juan|El Salto|San Gaspar de Las Flores|Puente Grande|San Sebastián El Grande|Santa Cruz del Valle|San José del Quince|Las Pintitas|San Agustín|Tlajomulco de Zúñiga|Nuevo México|Miramar|Santa Ana Tepetitlán|Colinas de la Normal|La Huerta|Jardines de la Paz|La Perla'.split('|')}
TAMBIEN = {'Parque Agua Azul': [(-87, -1108)]}   # un sitio más para el nombre, donde llega su botón: aquí, la entrada
CENTRO = {'Bosque Los Colomos': (-4565, 3773)}   # su orilla abarca lomas sin árboles: el nombre va sobre el bosque, no a la mitad de la orilla
QUITA_PUNTO = {'Zoológico Guadalajara': (4206, 6830)}   # el punto más cercano a este sobra: cae en el safari, que lleva su propio nombre
AQUI = [(llano('Parroquia de Santiago Apóstol'), (11291, -5023))]   # como YA, pero solo la que está ahí: hay otra parroquia con el mismo nombre
LARGOS = []; V = []   # nombre, tipo, rango, peso, puntos
for f in ('verde', 'turismo', 'historia', 'cultura', 'servicios', 'compras', 'templos', 'sueltos', 'buscados'):
    for q in osm(f):
        n = q['tags']['name'].strip(); k = llano(n)
        if q['type'] == 'node' and 3799000000 < q['id'] < 3803000000: continue   # una carga masiva de escuelas mal ubicadas: de las que también están dibujadas, varias quedan a más de cinco kilómetros
        if k in YA or len(k) < 3 or '\ufffd' in n or n.isupper() and k not in FIJO and f == 'servicios' and len(n) > 30: continue
        n = n.lstrip('. ')
        R = FORMA.get((q['type'], q['id'])); b = q.get('bounds')
        if R: ha = sum(area(r) * (-1 if dentro(r[:1], R[:i] + R[i + 1:])[0] else 1) for i, r in enumerate(R)) / 1e4
        elif b: ha = float(np.prod(np.abs(pts(b['maxlon'], b['maxlat']) - pts(b['minlon'], b['minlat'])))) * .7 / 1e4
        else: ha = 0
        c = FIJO.get(k)
        if c: nombre, tipo, rango = c
        else:
            c = f not in ('sueltos', 'buscados') and clase(q, ha)
            if not c: continue
            nombre, (tipo, rango) = limpia(n), c
        P = puntos(R) if R and ha > .6 else None
        if nombre in TAMBIEN and P is not None: P = np.vstack([P, TAMBIEN[nombre]])
        if nombre in QUITA_PUNTO and P is not None: P = np.delete(P, int(np.hypot(*(P - QUITA_PUNTO[nombre]).T).argmin()), 0)
        if nombre in CENTRO and P is not None: P = P[np.hypot(*(P - CENTRO[nombre]).T).argsort()]
        if P is None:
            o = q.get('center') or (b and {'lat': (b['minlat'] + b['maxlat']) / 2, 'lon': (b['minlon'] + b['maxlon']) / 2}) or q; P = np.array([pts(o['lon'], o['lat'])]).reshape(1, 2)
        if any(k == kq and np.hypot(*(P.mean(0) - q0)) < 90 for kq, q0 in AQUI): continue
        if len(nombre) > 44 and k not in FIJO: LARGOS.append(nombre); continue
        if re.fullmatch(r'(parque|jard[ií]n|plaza|glorieta|mercado|unidad deportiva|parque lineal|hospital|panteon|cementerio|lago|presa)( municipal| infantil)?', llano(nombre)): continue
        V.append([nombre, tipo, rango, ha, P])
for q in osm('barrios'):
    n = limpia(q['tags']['name']); k = llano(q['tags']['name'])
    if k in YA or re.search('coto|condominio|privada|residencial|fracc', k) or len(n) > 32: continue
    V.append([re.sub(r' 1a Sección$', '', n) if k in CONOCIDAS else n, 'colonia', 2 if k in CONOCIDAS else 3, 0, np.array([pts(q['lon'], q['lat'])]).reshape(1, 2)])

# ---- el mismo lugar dibujado dos veces: queda el de más rango y más grande ----
V.sort(key=lambda v: (v[2], -v[3])); vistos = collections.defaultdict(list); S = []
for v in V:
    k = llano(v[0]); otro = next((u for u in vistos[k, v[1] == 'colonia'] if np.hypot(*(u[4][:, None] - v[4][None]).transpose(2, 0, 1)).min() < (2500 if v[2] < 3 or v[1] == 'colonia' else 600)), None)
    if otro: continue
    vistos[k, v[1] == 'colonia'].append(v); S.append(v)
quieren = {llano(v[0]) for v in S}; faltan = sorted({v[0] for v in FIJO.values() if llano(v[0]) not in quieren})
N = [[n, TIPOS.index(t), r, *(int(round(float(c))) for c in P.reshape(-1))] for n, t, r, _, P in S]
J = dict(tipos=TIPOS, n=N); J['version'] = hashlib.sha1(json.dumps(J).encode()).hexdigest()[:10]
(SAL / 'lugares.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')) + '\n')
print('lugares', len(N), 'por rango', dict(sorted(collections.Counter(v[2] for v in S).items())), 'por tipo', dict(collections.Counter(v[1] for v in S).most_common()), 'KB', round((SAL / 'lugares.json').stat().st_size / 1e3))
if faltan: print('no salieron:', faltan)
if LARGOS: print('muy largos, se quedaron fuera (para que salgan, van en FIJO):', len(LARGOS), *(LARGOS if '--ve' in sys.argv else []), sep=' | ')
if '--ve' in sys.argv:
    for r in (1, 2, 3, 4): print('##', r); print(' | '.join(f'{v[0]} [{v[1][:4]} {v[3]:.1f} {len(v[4])}]' for v in S if v[2] == r))
