"""Los estacionamientos de /guadalajara-3d: contornos, filas de cajones, postes y lo que hay en el del Akron.  python3 estacionamientos.py [ids…] [--ve] [--json SALIDA]
Lee web/ciudad (edificios y calles, como los dibuja la página), ~/Movies/agua-gdl/ciudad-3d/osm-vida/estacionamientos.json y usos.json (OpenStreetMap); escribe web/capas-3d/autos.gz, que lee web/guadalajara-3d-lotes.js. Hay que correrlo otra vez después de cada horneado.
Contornos y pasillos son de OpenStreetMap; los subterráneos, los techados y los de varios pisos no se dibujan. A los dos lados de cada pasillo van cajones de 2.5 × 5 m, y donde el contorno no tiene pasillos, filas de 5 + 6 + 5 m. Un cajón sólo se queda si cabe entero en el contorno, sin tocar un edificio, una calle, un pasillo, un poste ni otro cajón.
Lo que OpenStreetMap no trae del Akron (A_MANO: las filas y los postes de los dos lotes grandes, las palmas, las carpas, el lote chico del sur y la franja de tierra donde se estaciona la gente en día de partido) está medido sobre la imagen de satélite de Esri (World Imagery) y revisado contra dos fotos con su cámara resuelta.
Qué tan lleno está cada lote es inventado: LLENO, por el uso del lugar, y más lleno cerca de la puerta."""
import collections, gzip, json, math, struct, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import simis as S
import campo_akron as CA
import pensiones as PE
from capas import utm
K = Path(__file__).resolve().parent; REPO = K.parents[1]; O = np.array(S.I['origen'], float); PASO = .5
VIDA = Path('~/Movies/agua-gdl/ciudad-3d/osm-vida').expanduser(); OSM = json.loads((VIDA / 'estacionamientos.json').read_text())['elements']
ANCHO, FONDO, MEDIO = 2.5, 5., 3.   # cajón y medio pasillo
AKRON = np.array([-11876.5, 1188.5])

# ---- medido a mano, metros de la escena. quita: donde no hay cajones; cruza: carriles que atraviesan las filas; faros: postes; islas: tierra con su guarnición; espinas: la raya de en medio de una fila doble [x0, y0, x1, y1, lados (1 izquierda, 2 derecha, 3 los dos), ancho del cajón]; oeste: de ahí al poniente sí valen los pasillos de OpenStreetMap; tierra: suelo sin asfalto donde también se estacionan ----
caja4 = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
_X, _Y = (-12368.7, -12334.3, -12300.3, -12266, -12232.5, -12196.7, -12163.3), (1538.6, 1493.3, 1453.2, 1419.7, 1380, 1339.3, 1300, 1256.8, 1218.7, 1183, 1135, 1090)
A_MANO = {
    152164339: dict(faros=[(x, y) for x in _X for y in _Y if (x > -12360 or y > 1140) and not (x < -12310 and y > 1530) and not (x > -12170 and y < 1100)] + [(-12402.3, 1379.7), (-12402.2, 1135.2), (-12402.2, 1100), (-12133.3, 1152.6), (-12165, 1121)],
        espinas=[(x, 1060, x, 1560, 3) for x in (-12385.5, -12368.6, -12351.3, -12334.3, -12317.3, -12300.3, -12283.2, -12266, -12249.2, -12232.5, -12214.6, -12196.7, -12180, -12163.3, -12146.3)] + [(-12402, 1060, -12402, 1560, 2), (-12402, 1313, -12402, 1421, 1), (-12125, 1323.5, -12125, 1535, 1, 3.78), (-12187, 1097.4, -12160, 1124.4, 1)], oeste=-12402, tierra=[caja4(-12411.5, 1311.5, -12402, 1419)],
        islas=[caja4(-12309.9, 1471.3, -12300.1, 1484.7), caja4(-12350.2, 1235.6, -12334.4, 1245.0), caja4(-12412, 1193.5, -12402, 1300), caja4(-12412, 1086, -12402, 1186.5), caja4(-12378.7, 1113.5, -12367.5, 1131), [(-12171, 1147), (-12171.5, 1152), (-12168, 1157), (-12160, 1157), (-12157, 1155), (-12133.5, 1155.3), (-12133.5, 1151.6), (-12157, 1150), (-12159, 1146), (-12155.5, 1130.4), (-12157.7, 1129.2), (-12162.5, 1145), (-12167, 1145.2)]],
        quita=[caja4(-12132.5, 1176, -12111, 1295), caja4(-12138, 1306, -12120, 1322), caja4(-12423, 1190, -12412, 1430), caja4(-12412, 1040, -12180, 1084.3)], cruza=[((-12440, 1425.5), (-12121, 1425.5)), ((-12440, 1309), (-12121, 1309)), ((-12440, 1190), (-12133, 1190))]),
    152164342: dict(faros=[(x, y) for x in (-12082.3, -12047.5, -12012, -11982.7, -11952, -11922.3, -11892.8, -11861.9, -11832.3, -11802.4, -11772.7, -11743.5) for y in (1489, 1456.4)],
        espinas=[(-12140, y, -11640, y, 3) for y in (1489.2, 1472.6, 1456)] + [(-12140, 1436.5, -11640, 1436.5, 1)], cruza=[((x, 1430), (x, 1500)) for x in (-12035.6, -11866, -11750.5)]),
    # Andares: los cuatro lotes, sus filas, sus jardineras y sus árboles se leyeron a ojo en la misma imagen de satélite; el pie de cada palma es donde empieza su sombra
    'andares-norte': dict(p=[(-6616.4, 4687.2), (-6598.6, 4690.4), (-6563, 4687.2), (-6555, 4684.4), (-6497, 4671.2), (-6482, 4665), (-6484.4, 4646), (-6490, 4619), (-6526.6, 4612.1), (-6620.2, 4633.2), (-6620, 4652.6)], uso=0, suelo=0, espinas=[(-6616, 4684, -6619.4, 4650, 1), (-6601.6, 4680, -6607.4, 4645.6, 3), (-6581.6, 4666, -6587.2, 4644, 2), (-6563, 4639, -6517.6, 4628.4, 2), (-6597.6, 4679.6, -6564.8, 4675.6, 3), (-6487.6, 4660, -6491.6, 4623, 2)], quita=[[(-6555.6, 4682.4), (-6495.6, 4670.8), (-6505.2, 4629), (-6562, 4641.4)], [(-6577.6, 4666.4), (-6567.6, 4664), (-6571.6, 4639), (-6582.2, 4640.8)], [(-6602.2, 4669), (-6596.8, 4668.2), (-6598.4, 4658.4), (-6603.6, 4659.8)]]),
    'andares-grava': dict(p=[(-6495.2, 4542), (-6477, 4535.6), (-6485, 4521), (-6459, 4510.4), (-6457.6, 4501), (-6441, 4495.6), (-6448, 4482), (-6462, 4442), (-6467.6, 4422.4), (-6482, 4427.2), (-6505.6, 4439), (-6532.8, 4452.4), (-6520, 4486), (-6502, 4523.6)], uso=0, suelo=2, espinas=[(-6509, 4467.6, -6477, 4453.6, 3), (-6525.6, 4451.6, -6483, 4432, 1), (-6477.6, 4479.6, -6482.8, 4466.4, 3), (-6500, 4510, -6504.8, 4500, 1)], quita=[[(-6457, 4501), (-6441.6, 4495.6), (-6444.4, 4484.4), (-6460, 4490.4)], [(-6477.6, 4447), (-6461.6, 4440), (-6466.8, 4429.4), (-6482.4, 4436.4)]]),
    'andares-palmas': dict(p=[(-6545.6, 4390), (-6533.2, 4398), (-6516, 4391), (-6499.2, 4385), (-6494, 4383.6), (-6495.6, 4360), (-6493, 4350), (-6493, 4331), (-6487.6, 4314), (-6474, 4292), (-6454, 4258), (-6442.4, 4230), (-6441.6, 4208), (-6477.6, 4196), (-6484.8, 4197.6), (-6502.8, 4225.6), (-6493.2, 4247), (-6520.4, 4290.6), (-6560, 4270), (-6570, 4285), (-6577.6, 4292), (-6570.8, 4303), (-6578.4, 4316), (-6567.2, 4340), (-6562, 4345), (-6554.8, 4364)], uso=0, suelo=0, espinas=[(-6532.8, 4397.4, -6519.8, 4391.3, 2), (-6518.2, 4390.3, -6503.4, 4385, 2), (-6539.9, 4383.7, -6508.3, 4370.5, 3), (-6545.2, 4368.7, -6521.2, 4357.7, 1), (-6547.0, 4366.3, -6539.4, 4362.9, 2), (-6523.4, 4341.4, -6510.0, 4351.7, 1), (-6562.3, 4336.8, -6544.9, 4346.4, 3), (-6570.7, 4309.9, -6556.5, 4319.2, 3), (-6560.3, 4299.3, -6548.4, 4305.1, 1), (-6573.6, 4288.9, -6560.3, 4296.3, 1), (-6508, 4303.9, -6494.7, 4281.7, 1), (-6508, 4303.9, -6495.8, 4283.5, 2), (-6488.0, 4272.0, -6476.0, 4251.7, 2), (-6488.0, 4272.0, -6477.7, 4254.6, 1), (-6498.0, 4257.8, -6493.3, 4249.8, 1), (-6489.2, 4306.7, -6478.7, 4287.7, 2), (-6470.5, 4276.3, -6463.2, 4264.0, 2), (-6498.9, 4226.5, -6484.9, 4203.4, 1), (-6483.1, 4230.2, -6470.2, 4208.5, 3), (-6468.7, 4240.4, -6456.8, 4220.4, 3), (-6453.6, 4249.6, -6445.4, 4236.1, 2)], islas=[[(-6476.7, 4253.5), (-6475.7, 4251.7), (-6471.5, 4254.2), (-6472.7, 4256.3)], [(-6489.8, 4272.7), (-6488.8, 4271.2), (-6483.5, 4273.8), (-6484.7, 4275.5)], [(-6493.3, 4281.3), (-6492.3, 4280.2), (-6488.8, 4282.0), (-6489.7, 4283.2)], [(-6474.9, 4242.1), (-6473.9, 4240.7), (-6465.7, 4245.3), (-6466.8, 4247.3)], [(-6489.5, 4232.2), (-6488.4, 4230.7), (-6480.8, 4235.9), (-6481.7, 4237.8)], [(-6499.6, 4227.6), (-6499.1, 4226.6), (-6494.7, 4229.2), (-6495.4, 4230.6)], [(-6493.4, 4245.7), (-6488.1, 4247.1), (-6485.8, 4244.3), (-6486.7, 4240.4), (-6492.7, 4241.8)], [(-6472.1, 4206.2), (-6471.0, 4205.2), (-6463.9, 4209.8), (-6464.8, 4211.7)], [(-6539.1, 4389.1), (-6537.7, 4388.6), (-6542.3, 4380.0), (-6543.7, 4380.6)], [(-6506.9, 4374.9), (-6506.0, 4374.6), (-6509.4, 4366.3), (-6511.7, 4366.9)], [(-6546.1, 4368.4), (-6532.8, 4362.2), (-6533.4, 4360.4), (-6539.7, 4363.9), (-6546.7, 4367.4)], [(-6528.5, 4358.4), (-6524.9, 4353.6), (-6516.3, 4359.4), (-6518.5, 4361.1)], [(-6543.4, 4348.0), (-6539.7, 4350.0), (-6534.6, 4349.4), (-6534.3, 4347.1)], [(-6552.5, 4327.4), (-6546.1, 4332.3), (-6541.8, 4330.8), (-6542.9, 4328.7), (-6550.7, 4324.5)], [(-6569.5, 4329.1), (-6562.6, 4331.4), (-6561.7, 4330.2), (-6563.4, 4328.5), (-6567.8, 4324.8), (-6569.5, 4326.5)], [(-6532.3, 4339.1), (-6530.9, 4339.4), (-6525.4, 4332.0), (-6526.6, 4331.1)], [(-6527.7, 4343.4), (-6526.0, 4343.7), (-6522.3, 4338.6), (-6524.0, 4337.7)], [(-6508.0, 4356.3), (-6506.6, 4356.3), (-6500.3, 4347.4), (-6501.1, 4346.3)], [(-6559.5, 4296.4), (-6559.5, 4299.0), (-6548.1, 4304.8), (-6546.1, 4303.4), (-6556.2, 4297.6), (-6567.2, 4291.2), (-6569.5, 4289.7)], [(-6524.6, 4325.7), (-6517.1, 4330.3), (-6503.4, 4337.7), (-6493.4, 4340.6), (-6493.7, 4330.9), (-6517.1, 4313.7), (-6521.7, 4314.3), (-6524.3, 4318.3)], [(-6500.3, 4354.9), (-6496.0, 4344.0), (-6494.0, 4340.9), (-6494.0, 4349.7), (-6496.6, 4355.4)], [(-6504.6, 4385.7), (-6497.7, 4384.6), (-6497.1, 4376.0), (-6502.9, 4380.0)], [(-6498.9, 4374.9), (-6494.9, 4372.6), (-6495.9, 4360.3), (-6498.9, 4365.1)], [(-6536.3, 4312.0), (-6531.7, 4313.7), (-6527.4, 4308.6), (-6539.4, 4301.1), (-6542.3, 4302.9)]]),
    'andares-naranja': dict(p=[(-6474.4, 4361), (-6462, 4356.4), (-6457.2, 4350), (-6452, 4333.6), (-6455, 4326.8), (-6464, 4320.8), (-6472.8, 4324.8)], uso=0, suelo=0, espinas=[(-6473, 4346.8, -6468.3, 4324.1, 1), (-6456.7, 4345.5, -6454.3, 4328.8, 2), (-6466.2, 4357.6, -6457.4, 4351, 2)]),
    'sur': dict(p=[(-11922.5, 1036.4), (-11907.1, 1033.9), (-11897.1, 1033.9), (-11873.6, 1031.3), (-11873.6, 998.4), (-11874.6, 986.4), (-11918.6, 992.1), (-11935.7, 993.6), (-11932.9, 1000)], uso=0, suelo=1,
        filas=[(-11923.2, 1015.4, -11927.1, 1001.4, -1), (-11907.1, 1013.6, -11907.9, 1005.3, 1), (-11895, 1017.1, -11895, 1000.7, -1), (-11889.8, 1013.9, -11889.8, 1000.4, 1), (-11877.8, 1020, -11878, 998.2, 1), (-11895.7, 1027.9, -11884.9, 1027.9, 1), (-11917, 993.8, -11877.9, 989.5, -1)],
        cordon=[(-11925.6, 1032.1, -11932.7, 1010.7), (-11935.7, 1031.1, -11941.6, 1018.2)]),
    'oriente': dict(p=[(-11626.5, 1158.1), (-11616.6, 1158.1), (-11608.8, 1103.8), (-11610.6, 1076.2), (-11614.3, 1041.5), (-11618.5, 1013.8), (-11629.5, 988.5), (-11644.3, 967.7), (-11662.3, 946.9), (-11672.7, 937.7), (-11706.2, 925), (-11718.2, 923.4), (-11719.1, 949.2), (-11705.7, 972.3), (-11694.2, 992.6), (-11678.9, 1008.8), (-11659.5, 1032.3), (-11646.6, 1055.4), (-11642, 1073.8), (-11639.7, 1092.3), (-11635.1, 1105.7), (-11628.2, 1117.7), (-11627.2, 1138.5)], uso=0, suelo=2,
        pas=[[(-11621.2, 1150), (-11621.2, 1113.1), (-11627.7, 1090), (-11638.8, 1060), (-11654.9, 1027.7), (-11678, 1000), (-11696, 972.3), (-11704.8, 949.2)], [(-11618.5, 1110.8), (-11616, 1094.6), (-11619.5, 1060), (-11631, 1027.7), (-11649, 995.4), (-11667, 960.8), (-11676, 944)]])}

# El Tec de Monterrey: contornos, camellones y filas leídos a ojo en la misma imagen de satélite; las filas del oriente, a la mitad de los rectángulos de OpenStreetMap. El asfalto del poniente y el oriente, y el concreto claro de en medio, como se ven ahí
A_MANO |= {
    'tec-poniente': dict(p=[(-11431, 6938), (-11400, 6943), (-11331.5, 6938), (-11331, 6864), (-11281, 6860.5), (-11262, 6840), (-11241, 6813), (-11234, 6799), (-11231.5, 6778), (-11233, 6765), (-11250, 6764), (-11300, 6776), (-11353, 6789), (-11392, 6800), (-11428, 6806)], uso=0, suelo=0,
        espinas=[(-11413, 6927.5, -11368, 6926.5, 3), (-11417, 6910, -11372, 6907, 3), (-11421, 6891, -11372, 6888.5, 3), (-11425, 6874.5, -11378, 6871, 3), (-11424, 6855.5, -11385, 6853, 3), (-11426, 6837.5, -11391, 6835, 3), (-11428, 6820, -11390, 6817, 3), (-11357, 6925.5, -11341, 6924.2, 3), (-11358, 6907, -11342, 6905.6, 3), (-11359, 6888.4, -11341.5, 6887, 3), (-11359, 6871.4, -11342, 6870.2, 1), (-11331.6, 6883, -11331.6, 6903, 1),
            (-11320, 6848.6, -11283, 6845.2, 3), (-11358, 6833.5, -11274, 6826, 3), (-11358, 6814.6, -11268, 6806.4, 3), (-11345, 6797.6, -11258, 6790, 3), (-11292, 6773, -11256, 6766, 1)],
        islas=[[(-11371.5, 6912), (-11368, 6911), (-11367.5, 6903), (-11371.5, 6901.5)], [(-11371.5, 6893), (-11369.5, 6891), (-11372, 6884)], [(-11390.5, 6839), (-11387.5, 6840), (-11385.4, 6835), (-11387, 6829), (-11390, 6828)], [(-11273.5, 6830), (-11268, 6824), (-11268.5, 6819.5), (-11273.5, 6823)], [(-11267, 6808), (-11261, 6805), (-11257, 6800), (-11264, 6800)], [(-11257, 6795), (-11249.5, 6792), (-11249, 6787), (-11253, 6782), (-11256, 6783)], [(-11320.5, 6850.5), (-11323, 6850.5), (-11323, 6844), (-11320.5, 6844)]]),
    'tec-centro': dict(p=[(-11228, 6801), (-11226, 6766), (-11206, 6757), (-11172, 6754), (-11152, 6768), (-11131, 6772), (-11117, 6788), (-11099, 6799), (-11095, 6830), (-11096, 6846), (-11118, 6851), (-11136, 6850), (-11160, 6828), (-11186, 6804.5)], uso=0, suelo=1,
        espinas=[(-11215, 6771.4, -11158, 6766.4, 3), (-11196, 6788.6, -11139, 6783.6, 3), (-11172, 6804, -11103, 6799, 3), (-11150, 6820.4, -11101, 6817, 3), (-11134, 6837.6, -11098, 6834, 3), (-11181, 6813.4, -11158, 6832, 2)],
        islas=[[(-11217, 6775), (-11214.5, 6770), (-11214, 6765.5), (-11218, 6769)], [(-11155, 6823), (-11151, 6825), (-11149.5, 6821), (-11151, 6816), (-11154.5, 6817)], [(-11100, 6822), (-11097.5, 6820), (-11099, 6812.5), (-11100.8, 6814)]]),
    'tec-oriente': dict(p=[(-11080, 6776), (-11072.5, 6908), (-11070, 6968), (-11062, 7118.5), (-10984, 7112), (-10988, 7018), (-10994, 6970), (-10999.5, 6904), (-11024, 6890), (-11026, 6838), (-11025, 6774), (-11052, 6762), (-11078, 6765)], uso=0, suelo=0,
        espinas=[(-11072.6, 6776.6, -11068.3, 6836.3, 3), (-11054.8, 6773.9, -11051.4, 6834, 3), (-11034.9, 6774.4, -11031.9, 6832.5, 3), (-11067.6, 6843.6, -11065, 6889.8, 3), (-11050.4, 6842.2, -11046.9, 6887.6, 3), (-11031.4, 6840.2, -11029, 6888.6, 1), (-11063.4, 6908.9, -11058.4, 6966.4, 3), (-11044.6, 6906.9, -11040.2, 6964.8, 3), (-11027.1, 6905.9, -11022.2, 6963.9, 3), (-11012, 6905.3, -11006.4, 6962.1, 3),
            (-11057.8, 6973.6, -11054.4, 7012.7, 3), (-11039.5, 6972.7, -11036.4, 7011.7, 3), (-11021.4, 6971.5, -11018.4, 7009.6, 3), (-11006, 6970.8, -11001.3, 7009.7, 3), (-11051.5, 7021.3, -11049, 7053.5, 3), (-11035.2, 7020.3, -11032.6, 7053, 3), (-11017, 7021, -11014.5, 7050.9, 3), (-10999, 7020.4, -10996.6, 7049.9, 3), (-11049.7, 7061.2, -11045.4, 7116.8, 3), (-11031.8, 7060.1, -11027.8, 7115.4, 3), (-11013.9, 7058.8, -11009.4, 7113.1, 3), (-10995.2, 7057.8, -10991.6, 7111.1, 3)])}

# el estacionamiento al oriente de la EIAD: cinco camellones de tierra con guarnición amarilla, cortados por el andador claro y por el carril de en medio; cada uno remata en una isla atravesada
_M = [(-11024.4, 7374, -11027.8, 7332.7), (-11028.5, 7323.5, -11033.6, 7288.5), (-11030.1, 7282.9, -11036.3, 7226.2), (-11006.4, 7372, -11009.7, 7330.9), (-11011, 7321.7, -11013.3, 7288.5), (-11012.4, 7280.6, -11018, 7225), (-10987.1, 7368.6, -10991.3, 7329.5), (-10992.2, 7319.4, -10994.3, 7286.3), (-10994.7, 7279.4, -10999.8, 7223.4), (-10975, 7317, -10976.5, 7289), (-10978.4, 7280.6, -10981.8, 7221.8), (-10950.8, 7316, -10957.7, 7281.7), (-10959.5, 7276, -10964.1, 7214)]
def _camellon(x0, y0, x1, y1):
    l = math.hypot(x1 - x0, y1 - y0); t = ((x1 - x0) / l, (y1 - y0) / l); f = lambda u, v: (round(x0 + t[0] * u - t[1] * v, 2), round(y0 + t[1] * u + t[0] * v, 2))
    return ([(*f(0, 1.2), *f(l, 1.2), 1), (*f(0, -1.2), *f(l, -1.2), 2)], [[f(1.2, .7), f(l - 1.2, .7), f(l - 1.2, -.7), f(1.2, -.7)], *([f(u, 5.4), f(u + 1.4, 5.4), f(u + 1.4, -5.4), f(u, -5.4)] for u in (-.4, l - 1))])
A_MANO['tec-eiad'] = dict(p=[(-11034.7, 7377), (-10984, 7370), (-10976, 7352), (-10975, 7324), (-10947, 7322), (-10944, 7290), (-10953, 7213), (-11048, 7222)], uso=0, suelo=0, espinas=[e for m in _M for e in _camellon(*m)[0]], islas=[i for m in _M for i in _camellon(*m)[1]])

# qué, x, y, rumbo°, largo, ancho, alto, color. Medidos sobre el satélite; los altos, en las dos fotos
PLANTAS = [(-12301.9, 1478.8, 17.7, 'washingtonia', 2.2), (-12304.8, 1473.1, 19.2, 'washingtonia', 2.3), (-12345.5, 1239.7, 9, 'laurel', 6.4), (-12409, 1172.9, 9.5, 'laurel', 7), (-12333, 1096.4, 9, 'laurel', 6.7), (-12406.2, 1242, 5.5, 'laurel', 2.8), (-12406.8, 1253, 9.5, 'laurel', 6), (-12106.1, 1270.4, 6, 'laurel', 3.6), (-12105.3, 1234, 5.5, 'laurel', 3.2)]
ANDARES = [(-6485.0, 4274.5, 9, 'washingtonia', 2.1), (-6488.7, 4272.8, 8.2, 'washingtonia', 2.1), (-6467.1, 4246.4, 8.8, 'washingtonia', 2.1), (-6471.4, 4243.9, 7.6, 'washingtonia', 2.1), (-6484.5, 4235.0, 9.4, 'washingtonia', 2.1), (-6488.3, 4232.5, 8, 'washingtonia', 2.1), (-6461.1, 4203.7, 7.4, 'washingtonia', 2.1), (-6451.5, 4210.1, 9.2, 'washingtonia', 2.1), (-6444.0, 4216.9, 8.6, 'washingtonia', 2.1), (-6542, 4350, 7.8, 'washingtonia', 2.1), (-6534.9, 4347.7, 9, 'washingtonia', 2.1), (-6510.0, 4366.9, 8.4, 'washingtonia', 2.1), (-6496.6, 4369.1, 7.2, 'washingtonia', 2.1), (-6520.0, 4359.7, 8, 'washingtonia', 2.1), (-6530.3, 4337.7, 7.4, 'washingtonia', 2.1), (-6548.6, 4328.6, 8.8, 'washingtonia', 2.1), (-6562.9, 4329.7, 8.2, 'washingtonia', 2.1), (-6521, 4293, 9.2, 'washingtonia', 2.1), (-6515.6, 4291.5, 8.6, 'washingtonia', 2.1), (-6566.6, 4328.2, 5.6, 'laurel', 3.6), (-6552.2, 4326.5, 6, 'laurel', 3.4), (-6544.7, 4329.7, 5, 'laurel', 3), (-6473.0, 4289.0, 7.6, 'laurel', 6), (-6468.0, 4276.3, 5.4, 'laurel', 3.2), (-6464.0, 4269.7, 5.4, 'laurel', 3), (-6491.3, 4243.9, 6.4, 'laurel', 4), (-6449.7, 4249.6, 6.2, 'laurel', 3.8), (-6447.6, 4243.2, 5.4, 'laurel', 3.2), (-6452.5, 4207.3, 5, 'laurel', 3), (-6496.9, 4333.7, 5.5, 'laurel', 3.8), (-6513.7, 4327.4, 5.4, 'laurel', 3.6), (-6508.0, 4329.7, 5, 'laurel', 3.2), (-6470, 4452, 6.4, 'laurel', 4.4), (-6449, 4476, 5.6, 'laurel', 3.8), (-6452, 4470, 5, 'laurel', 3.2), (-6466, 4456, 5.8, 'laurel', 4)]
PLANTAS += ANDARES
# troncos de la ciudad que quedan dentro de los lotes (x, y, radio): ahí no hay cajón
TRONCOS = [(-12388.6, 1249.1, .4), (-12330.7, 1101, .5), (-12328.7, 1101.7, .5), (-12331.6, 1099.5, .5), (-11386.6, 754, .4), (-11371.3, 742, .4), (-11418.7, 654.3, .4)] + [(x, y, .6) for x, y, *_ in ANDARES]
PUESTOS = [('caja', -12132.6, 1315.4, 0, 5.2, 5.2, 7.8, 'rojo'), ('marco', -12134.6, 1274.4, 0, 6, 5, 8.1, 'rojo'), ('caja', -12119.3, 1407, 0, 5, 4, 3.4, 'azul'), ('caja', -12117.3, 1447.4, 0, 4, 3, 2.9, 'azul'), ('caja', -12119, 1435.2, 0, 4, 3, 2.9, 'azul'), ('tarima', -12127.7, 1277.7, 90, 29.2, 6, 3.6, 'blanco'),
    *(('caseta', -12125.9, y, 0, 5.6, 5.6, 2.5, 'negro') for y in (1242.4, 1229.3, 1218, 1206.6)), ('caseta', -12125.9, 1251.3, 0, 3.4, 3.4, 2.4, 'negro'), *(('pico', -12117.3, y, 0, 5.7, 5.7, 2.6, 'blanco') for y in (1260, 1247.5, 1234.9, 1223.7, 1211.9)),
    *(('pico', -12108.3, y, 0, 6.2, 5.6, 2.7, 'blanco') for y in (1282.1, 1276.3)), *(('pico', x, 1205.7, 0, 5.2, 6, 2.7, 'blanco') for x in (-12090.7, -12085.3)), ('lona', -12117.7, 1188.6, 0, 11.6, 17, 3.4, 'amarillo'), ('pico', -12127, 1198, 0, 5.8, 5, 2.6, 'blanco'), ('caja', -12126.7, 1189.4, 90, 11, 5.6, 2.7, 'gris'), ('caja', -12122.2, 1173.3, 90, 14.7, 3.4, 3.3, 'gris'),
    *(('sombrilla', -12131.4 + .9 * (k % 2), 1254 + 2.6 * k, 0, 2.2, 2.2, 2.4, 'rojo') for k in range(4)), ('lona', -11915.2, 1021.5, -16.4, 15.2, 3, 2.9, 'blanco'),
    # estos no salen en el satélite: su lugar se calculó con la cámara de una foto desde un dron (Getty, publicada el 9 de junio de 2026), a unos 3 m
    ('pantalla', -12133, 1411, 0, 3.2, 17, 8.4, 'azul'), ('playera', -12110.6, 1374.8, 0, .7, 4.4, 5, 'rojo'), *(('caseta', -12122, y, 0, 3.4, 3.6, 2.4, 'negro') for y in (1351.5, 1343.5, 1335.5)),
    *(('parasol', -12109 + .5 * (k % 2), 1361 + 4.1 * k, 90, 2.7, 2.7, 2.5, 'blanco') for k in range(8) if k != 3), ('lona', -12078, 1293, -2.8, 5, 59.6, 3.2, 'blanco'), *(('tendedero', -12100.4, y, 0, .6, 2.6, 2.15, 'rojo') for y in (1398, 1366, 1338))]

# por dónde camina la gente del Akron: del pasillo al carril que cruza, por la orilla oriente del lote y a la explanada; del lote del norte, por el cruce de concreto. Las puertas de la reja, donde el satélite deja ver el paso
_E = {1425.5: [(-12118, 1425), (-12104.5, 1412), (-12104, 1326), (-12086, 1304), (-12048, 1282)], 1309: [(-12120, 1309), (-12104, 1302), (-12078, 1294), (-12046, 1272)], 1190: [(-12138, 1193), (-12137.5, 1296), (-12119, 1301), (-12102, 1297), (-12078, 1288), (-12044, 1262)]}
_P = [(x, a, c) for i, x in enumerate((-12377, -12360, -12342.8, -12325.8, -12308.8, -12291.8, -12274.6, -12257.6, -12240.9, -12223.6, -12205.7, -12188.4, -12171.7, -12154.8)) for a, c in ((1552, 1425.5), (1316, 1425.5) if i % 2 else (1418, 1309), (1197, 1309) if i % 2 else (1302, 1190), (1096 if x < -12190 else 1160, 1190))]
PASOS = [[(x, a), (x, c), *_E[c]] for x, a, c in _P] + [[(x, y), (-11876.5, y), (-11876.5, 1431), (-11879, 1376)] for y in (1480.9, 1464.3, 1446) for x in (-12034, -11664)]

pts = lambda g: np.asarray(utm(np.array([p['lat'] for p in g]), np.array([p['lon'] for p in g]))).reshape(-1, 2) - O
def aro(p): return p[:-1] if len(p) > 3 and np.hypot(*(p[0] - p[-1])) < .5 else p
area = lambda p: abs((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) / 2

def lotes():
    sal = []
    for e in OSM:
        t = e['tags']
        if t.get('amenity') != 'parking' or t.get('parking') in ('underground', 'multi-storey', 'rooftop', 'sheds', 'carports') or 'building' in t or t.get('covered') == 'yes' or t.get('layer', '0').startswith('-'): continue
        if e['type'] == 'way': sal.append((e['id'], t, aro(pts(e['geometry'])), []))
        else:
            fuera = [aro(pts(m['geometry'])) for m in e['members'] if m.get('role') != 'inner' and 'geometry' in m]; dentro = [aro(pts(m['geometry'])) for m in e['members'] if m.get('role') == 'inner' and 'geometry' in m]
            for f in fuera: sal.append((e['id'], t, f, [d for d in dentro if S.dentro(d.mean(0)[None], f)[0]]))
    return [l for l in sal if len(l[2]) > 2 and area(l[2]) > 120]

class Malla:
    """Qué está libre en un lote, en cuadros de medio metro."""
    def __init__(s, p, borde=30):
        s.o = np.floor(p.min(0)) - borde * 0 - 1; n = np.ceil((p.max(0) - s.o + 1) / PASO).astype(int) + 1; s.n = n
        s.X, s.Y = np.meshgrid(s.o[0] + (np.arange(n[0]) + .5) * PASO, s.o[1] + (np.arange(n[1]) + .5) * PASO, indexing='ij'); s.m = np.zeros(n, bool)
    def poligono(s, p, v, crece=0.):
        a = np.clip(((p.min(0) - crece - s.o) / PASO).astype(int) - 1, 0, s.n); b = np.clip(((p.max(0) + crece - s.o) / PASO).astype(int) + 2, 0, s.n)
        if (b <= a).any(): return
        X, Y = s.X[a[0]:b[0], a[1]:b[1]], s.Y[a[0]:b[0], a[1]:b[1]]; d = np.zeros(X.shape, bool); q = np.roll(p, -1, 0)
        for (x0, y0), (x1, y1) in zip(p, q):
            if y0 != y1: d ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
        s.m[a[0]:b[0], a[1]:b[1]][d] = v
        if crece: s.raya(p, q, np.full(len(p), crece), v)
    def raya(s, A, B, w, v):
        for a, b, e in zip(A, B, w):
            i = np.clip(((np.minimum(a, b) - e - s.o) / PASO).astype(int) - 1, 0, s.n); j = np.clip(((np.maximum(a, b) + e - s.o) / PASO).astype(int) + 2, 0, s.n)
            if (j <= i).any(): continue
            X, Y = s.X[i[0]:j[0], i[1]:j[1]] - a[0], s.Y[i[0]:j[0], i[1]:j[1]] - a[1]; d = b - a; L = max((d ** 2).sum(), 1e-9); u = np.clip((X * d[0] + Y * d[1]) / L, 0, 1)
            s.m[i[0]:j[0], i[1]:j[1]][np.hypot(X - u * d[0], Y - u * d[1]) < e] = v
    def libre(s, P):
        i = ((P - s.o) / PASO).astype(int); f = ((i < 0) | (i >= s.n)).any(-1); i = np.clip(i, 0, s.n - 1); return s.m[i[..., 0], i[..., 1]] & ~f

U, V = np.meshgrid(np.linspace(-ANCHO / 2 + .16, ANCHO / 2 - .16, 5), np.linspace(-FONDO / 2 + .16, FONDO / 2 - .16, 9), indexing='ij'); REJA = np.stack([U.ravel(), V.ravel()], 1)
def cabe(m, c, t):   # t: a lo largo de la fila
    n = np.array([-t[1], t[0]]); return m.libre(c + REJA[:, :1] * t + REJA[:, 1:] * n).all()
SEGUIDAS = False   # en una fila girada, el cajón recién puesto tapa la orilla del siguiente; con SEGUIDAS la fila se aparta entera al cerrarla. Sólo en los lotes de Andares y del Tec, para no mover los del Akron
def fila(m, a, b, lado, sal, w=ANCHO):
    """Cajones junto al pasillo de a hacia b, del lado que toque; cada tramo seguido es una fila: centro del primero, rumbo de la fila, cuántos, lado."""
    d = b - a; L = np.hypot(*d); t = d / max(L, 1e-9); n = np.array([-t[1], t[0]]) * lado; h = MEDIO + .15 + FONDO / 2; s, ini, k = w / 2 + .2, None, 0
    def cierra():
        if k > 1: sal.append((ini, t, k, lado, w)); SEGUIDAS and [m.poligono(caja(ini + t * i * w, t), False) for i in range(k)]
        elif k == 1 and not SEGUIDAS: m.poligono(caja(ini, t), True)
    while s <= L - w / 2:
        c = a + t * s + n * h
        if cabe(m, c, t):
            if ini is None: ini, k = c, 0
            k += 1; SEGUIDAS or m.poligono(caja(c, t), False); s += w
        else:
            cierra(); ini, k = None, 0; s += .5
    cierra()
def caja(c, t): n = np.array([-t[1], t[0]]); return np.array([c + t * u * ANCHO / 2 + n * v * FONDO / 2 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

def rectas(p, ang=math.radians(7)):
    """La línea en tramos casi rectos."""
    i = 0; sal = []
    while i < len(p) - 1:
        j = i + 1; d0 = p[j] - p[i]
        while j < len(p) - 1:
            e = p[j + 1] - p[j]; g = p[j + 1] - p[i]
            if abs(math.atan2(d0[0] * e[1] - d0[1] * e[0], (d0 * e).sum())) > ang or abs(math.atan2(d0[0] * g[1] - d0[1] * g[0], (d0 * g).sum())) > ang / 2: break
            j += 1
        sal.append((p[i], p[j])); i = j
    return [(a, b) for a, b in sal if np.hypot(*(b - a)) > 4]

def losas(lo, hi): return [(i, j) for i in range(int((lo[0] + S.OX - 645000) // S.LADO), int((hi[0] + S.OX - 645000) // S.LADO) + 1) for j in range(int((2303000 - S.OY - hi[1]) // S.LADO), int((2303000 - S.OY - lo[1]) // S.LADO) + 1)]
_e, _c = {}, {}
def edificios(lo, hi):
    for q in losas(lo, hi):
        if q not in _e: L = S.edificios(*q); _e[q] = (L, np.array([l[0].min(0) for l in L]).reshape(-1, 2), np.array([l[0].max(0) for l in L]).reshape(-1, 2))
        L, a, b = _e[q]
        for k in np.flatnonzero((a < hi).all(1) & (b > lo).all(1)) if L else []:
            if not falso(L[k][0].mean(0)): yield L[k][0], L[k][1]
_q = [(np.array(q, float), np.min(q, 0), np.max(q, 0)) for q in PE.QUITA]
def falso(c): return any((c > a).all() and (c < b).all() and S.dentro(c[None], q)[0] for q, a, b in _q)
def calles(lo, hi):
    for q in losas(lo, hi):
        if q not in _c: _c[q] = S.calles(*q)
        c = _c[q]
        if len(c): f = (np.minimum(c[:, :2], c[:, 2:4]) < hi + 9).all(1) & (np.maximum(c[:, :2], c[:, 2:4]) > lo - 9).all(1); yield from c[f]

PASILLOS = [pts(e['geometry']) for e in OSM if e['tags'].get('service') == 'parking_aisle']; PC = np.array([p.mean(0) for p in PASILLOS])
def orilla(m, p):
    """Un lote sin lugar para pasillo: una sola fila a lo largo, de frente si cabe y si no en cordón (lado 2)."""
    d = np.roll(p, -1, 0) - p; k = np.hypot(*d.T).argmax(); t = d[k] / np.hypot(*d[k]); n = np.array([-t[1], t[0]]); u, v = p @ t, p @ n; mejor = []; h = MEDIO + .15 + FONDO / 2
    for c in np.arange(v.min() + 2.2, v.max() - 2, .4):
        b = m.m.copy(); f = []; fila(m, t * u.min() + n * (c - h), t * u.max() + n * (c - h), 1, f); m.m = b
        if sum(x[2] for x in f) > sum(x[2] for x in mejor): mejor = f
    if mejor: return mejor
    G = np.stack([x.ravel() for x in np.meshgrid(np.linspace(-2.4, 2.4, 11), np.linspace(-.9, .9, 5), indexing='ij')], 1)
    for c in np.arange(v.min() + 1.1, v.max() - 1, .4):
        f, ini, k = [], None, 0
        for s in np.arange(u.min() + 3, u.max() - 2.9, 6.):
            q = t * s + n * c
            if m.libre(q + G[:, :1] * t + G[:, 1:] * n).all(): ini, k = (q, 1) if ini is None else (ini, k + 1)
            else: f += [(ini, t, k, 2, 6.)] * (k > 1); ini = None
        f += [(ini, t, k, 2, 6.)] * (ini is not None and k > 1)
        if sum(x[2] for x in f) > sum(x[2] for x in mejor): mejor = f
    return mejor

def llena(p, huecos, pas, exacto, mano={}):
    """Filas de un lote. exacto: el contorno es de OpenStreetMap; si no, es sólo la franja de sus pasillos."""
    m = Malla(p); lo, hi = p.min(0), p.max(0); m.poligono(p, True)
    q = np.roll(p, -1, 0)
    if exacto: m.raya(p, q, np.full(len(p), .5), False)
    for h in [*huecos, *(np.array(q) for q in mano.get('islas', []) + mano.get('quita', []))]: m.poligono(h, False, .4)
    for a, b in mano.get('cruza', []): m.raya([np.array(a)], [np.array(b)], [3.3], False)
    for f in mano.get('faros', []): m.raya([np.array(f)], [np.array(f)], [.2 if 'espinas' in mano else .5], False)
    if 'espinas' in mano: pas = [np.array(q) for a in pas for q in zip(a[:-1], a[1:]) if max(q[0][0], q[1][0]) < mano.get('oeste', -1e9)]
    for e, _ in edificios(lo, hi): m.poligono(e, False, .5)
    propias = [seg for a in pas for seg in zip(a[:-1], a[1:])]
    for x0, y0, x1, y1, w, k in calles(lo, hi):
        if k < 5 and 'espinas' in mano and (x0 + x1) / 2 > mano.get('oeste', -1e9): continue   # el pasillo dibujado no es el pintado
        m.raya([np.array((x0, y0))], [np.array((x1, y1))], [w + (.6 if k > 4 else 1.05)], False)
    if propias: m.raya([a for a, _ in propias], [b for _, b in propias], [MEDIO] * len(propias), False)
    sal = []
    for x0, y0, x1, y1, l, *w in mano.get('espinas', []):   # la raya de en medio: el cajón va de ahí hacia el carril
        a, b = np.array((x0, y0), float), np.array((x1, y1), float); t = (b - a) / np.hypot(*(b - a)); n = np.array([-t[1], t[0]])
        for q in (1, -1):
            if l & (1 if q > 0 else 2): fila(m, a + n * q * 8.2, b + n * q * 8.2, -q, sal, *w)
    for a in pas:
        for u, v in rectas(a):
            for l in (1, -1): fila(m, u, v, l, sal)
    if 'espinas' in mano: return sal
    libre = m.m.sum() * PASO ** 2; total = area(p)
    if not pas and total / np.hypot(*(q - p).T).max() < 13: return orilla(m, p)
    if exacto and libre > max(180, .22 * total):   # lo que ningún pasillo atiende: filas de 5 + 6 + 5
        if sal: r = collections.Counter(); [r.update({round(math.degrees(math.atan2(t[1], t[0])) % 180): k}) for _, t, k, *_ in sal]; g = math.radians(r.most_common(1)[0][0])
        else: d = q - p; k = np.hypot(*d.T).argmax(); g = math.atan2(d[k][1], d[k][0])
        mejor = None
        for giro in ((g,) if sal else (g, g + math.pi / 2)):
            t = np.array([math.cos(giro), math.sin(giro)]); n = np.array([-t[1], t[0]]); u, v = p @ t, p @ n; W = 2 * (MEDIO + .15 + FONDO)
            for o in np.arange(0, W, 1.5 if total < 9000 else 3.):
                b = m.m.copy(); s2 = []
                for h in np.arange(v.min() + W / 2 - .3 + o - W, v.max(), W + .1):
                    A = t * u.min() + n * h; L = u.max() - u.min(); s = np.arange(0, L, 1.); e = A + s[:, None] * t; ok = m.libre(e) & m.libre(e + n * 2.6) & m.libre(e - n * 2.6)
                    i = 0
                    while i < len(s):
                        if not ok[i]: i += 1; continue
                        j = i
                        while j + 1 < len(s) and ok[j + 1]: j += 1
                        if s[j] - s[i] > 7: s2.append((e[i], e[j]))
                        i = j + 1
                f = []
                for a, c in s2: m.raya([a], [c], [MEDIO], False)
                for a, c in s2:
                    for l in (1, -1): fila(m, a, c, l, f)
                k = sum(x[2] for x in f); m.m = b
                if mejor is None or k > mejor[0]: mejor = (k, f)
        if mejor: sal += mejor[1]
    return sal

# ---- para qué es el lugar: de ahí sale qué tan lleno está. Inventado, para un sábado a mediodía con partido en el Akron ----
LLENO = dict(estadio=.96, compras=.80, hospital=.90, escuela=.62, mercado=.86, trabajo=.70, viaje=.88, evento=.30, casa=.55, corralon=1., vacio=.12, otro=.60, pension=.94)
_U = [('hospital', 'amenity', ('hospital', 'clinic')), ('hospital', 'building', ('hospital',)), ('viaje', 'aeroway', ('terminal', 'aerodrome')), ('viaje', 'amenity', ('bus_station',)), ('mercado', 'amenity', ('marketplace',)), ('compras', 'shop', ('mall', 'supermarket', 'department_store', 'wholesale', 'doityourself', 'car')), ('compras', 'amenity', ('cinema',)), ('compras', 'building', ('retail', 'supermarket')), ('compras', 'landuse', ('retail',)),
    ('escuela', 'amenity', ('university', 'college', 'school')), ('evento', 'amenity', ('theatre', 'events_venue', 'conference_centre', 'casino')), ('vacio', 'leisure', ('stadium',)), ('evento', 'tourism', ('hotel', 'museum')), ('compras', 'tourism', ('zoo', 'theme_park')), ('otro', 'leisure', ('sports_centre', 'water_park', 'fitness_centre')), ('otro', 'amenity', ('place_of_worship',)), ('trabajo', 'building', ('office', 'industrial', 'warehouse', 'commercial')), ('trabajo', 'landuse', ('industrial', 'commercial'))]
USOS = []
for e in json.loads((VIDA / 'usos.json').read_text())['elements']:
    u = next((i for i, (_, k, v) in enumerate(_U) if e['tags'].get(k) in v), None); b = e.get('bounds')
    if u is not None and b: q = np.asarray(utm(np.array([b['minlat'], b['maxlat']]), np.array([b['minlon'], b['maxlon']]))).reshape(-1, 2) - O; USOS.append((*q.min(0), *q.max(0), u))
USOS = np.array(USOS)
NOMBRE = [('Corralón', 'corralon'), ('Telmex', 'evento'), ('toros', 'vacio'), ('Terminal', 'viaje'), ('ITESO', 'escuela'), ('UP', 'escuela'), ('Postgrados', 'escuela'), ('Contaduria', 'escuela'), ('Zoológico', 'compras'), ('Intel', 'trabajo'), ('Sanmina', 'trabajo'), ('Mirador', 'vacio'), ('Plaza', 'compras'), ('Soriana', 'compras'), ('Chedraui', 'compras')]
def uso(t, p):
    c = p.mean(0)
    if np.hypot(*(c - AKRON)) < 760: return 'estadio'
    for a, b in NOMBRE:
        if a in t.get('name', ''): return b
    fuera = np.hypot(np.maximum(np.maximum(USOS[:, 0] - c[0], c[0] - USOS[:, 2]), 0), np.maximum(np.maximum(USOS[:, 1] - c[1], c[1] - USOS[:, 3]), 0)); k = np.flatnonzero(fuera < 70)
    if not len(k): return 'casa' if t.get('access') == 'private' else 'otro'
    r = np.sqrt((USOS[k, 2] - USOS[k, 0]) * (USOS[k, 3] - USOS[k, 1])); return _U[int(USOS[k[(fuera[k] * 3 + r * .12 + USOS[k, 4] * 4).argmin()], 4])][0]
def puerta(p):
    """El edificio al que va la gente: el más grande y más cercano."""
    lo, hi = p.min(0) - 70, p.max(0) + 70; mejor = None
    for e, h in edificios(lo, hi):
        a = area(e)
        if a < 260: continue
        d = np.hypot(*(e.mean(0) - np.clip(e.mean(0), p.min(0), p.max(0)))); v = a ** .5 * (1 + h / 20) / (40 + d)
        if mejor is None or v > mejor[0]: mejor = (v, e)
    return mejor and mejor[1]
def lejos(P, e):   # de cada punto a la orilla del polígono
    a, b = e, np.roll(e, -1, 0); d = b - a; w = P[:, None] - a; u = np.clip((w * d).sum(2) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1); return np.hypot(*(w - u[..., None] * d).transpose(2, 0, 1)).min(1)
def postes(p, f):
    """Un poste cada 30 m más o menos, en la esquina de cuatro cajones: entre dos coches cabe."""
    sal = []
    for c, t, k, l, _ in f:
        if abs(l) == 2 or area(p) < 1300: continue
        n = np.array([-t[1], t[0]]) * l
        for i in range(0, k + 1):
            q = c + t * (i - .5) * ANCHO + n * (FONDO / 2 + .05)
            if all(np.hypot(*(q - s)) > 29 for s in sal) and S.dentro(np.array([q + d for d in ((.3, 0), (-.3, 0), (0, .3), (0, -.3))]), p).all(): sal.append(q)
    return sal

def descruza(R):
    """Quita los cajones donde un coche se encimaría con el de otra fila, un puesto o un tronco, y parte ahí la fila."""
    cajas = []; de = []; malla = collections.defaultdict(list); fuera = set()
    for a, q in enumerate(R):
        for b, (c, g, k, l, w) in enumerate(q[4]):
            for i in range(k): malla[tuple(((c + g * i * w) // 7).astype(int))].append(len(de)); de.append((a, b, i)); cajas.append((c + g * i * w, g if abs(l) == 2 else np.array([-g[1], g[0]]), 2.2 if q[0] in PE.LOTES else 2.55, .95))   # en la pensión van defensa con defensa; el visor pone uno más chico donde no cabe
    def choca(p, q):
        d = q[0] - p[0]
        for e in (p[1], q[1]):
            for u in (e, np.array([-e[1], e[0]])):
                if abs(d @ u) > sum(z[2] * abs(z[1] @ u) + z[3] * abs(z[1][0] * u[1] - z[1][1] * u[0]) for z in (p, q)) - .04: return False
        return True
    vecinos = lambda p, r=1: [j for x in range(-r, r + 1) for y in range(-r, r + 1) for j in malla.get((int(p[0] // 7) + x, int(p[1] // 7) + y), ())]
    for i, p in enumerate(cajas):
        for j in vecinos(p[0]):
            if j > i and de[j][:2] != de[i][:2] and i not in fuera and j not in fuera and choca(p, cajas[j]): fuera.add(min((i, j), key=lambda z: (R[de[z][0]][4][de[z][1]][2], -z)))
    for t, x, y, a, l, w, *_ in [*PUESTOS, ('', -12145.5, 1411, 0, 18, 20)]:   # el último: donde se para la gente a ver la pantalla
        if t in ('lona', 'pico'): continue
        de_pie = 1.7 if t == 'caseta' else 0; p = (np.array([x - de_pie, y]), np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]), l / 2 + .3 + de_pie, w / 2 + .3); fuera.update(j for j in vecinos(p[0], 2) if choca(p, cajas[j]))
    for x, y, m in [*((q[0], q[1], .7) for q in PLANTAS), *((a, b, c + .15) for a, b, c in TRONCOS)]: p = (np.array([x, y]), np.array([1., 0.]), m, m); fuera.update(j for j in vecinos(p[0]) if choca(p, cajas[j]))
    mal = collections.defaultdict(set); [mal[de[j][:2]].add(de[j][2]) for j in fuera]; sal = []
    for a, q in enumerate(R):
        f, F = [], []
        for b, (c, g, k, l, w) in enumerate(q[4]):
            lle = lambda i: q[5][b][0] + (q[5][b][1] - q[5][b][0]) * i / max(1, k - 1); ini = 0
            for i in range(k + 1):
                if i < k and i not in mal[a, b]: continue
                if i - ini > 1: f.append((c + g * ini * w, g, i - ini, l, w)); F.append((lle(ini), lle(i - 1)))
                ini = i + 1
        sal.append((*q[:4], f, F, *q[6:]))
    print('cajones que se encimaban', len(fuera)); return sal

# ---- las pensiones: lo leído en el satélite (pensiones.py), acomodado a los edificios, las calles y los árboles que la página ya dibuja ----
_a = {}
def arboles(lo, hi):
    """Los troncos que la página planta en ese cuadro."""
    for i, j in losas(lo, hi):
        if (i, j) not in _a:
            b = S.lee(S.W / f'e{i}-{j}.gz'); na = struct.unpack_from('<4I', b)[3] if b else 0; a = np.frombuffer(b or b'', 'u1')[len(b or b'') - 3 * na:].reshape(-1, 3).astype(int); m = a[:, 2]; X, Y = S.esquina(i, j)
            az = lambda c: (lambda v: v - np.floor(v))(np.sin(np.arange(na) * 12.9898 + c * 78.233) * 43758.5453); _a[i, j] = np.stack([X + a[:, 0] * 10 + ((m & 3) + .5) * 2.5 + az(1) * 1.6 - .8, Y - a[:, 1] * 10 - ((m >> 2 & 3) + .5) * 2.5 + az(2) * 1.6 - .8], 1)
        q = _a[i, j]; yield from q[((q > lo) & (q < hi)).all(1)]
BANQUETA = lambda k: 1.9 if 4 < k < 11 else .8 if k > 10 else 0.
def hasta(P, vias, acera=1):
    """Metros de cada punto a la orilla de la calle más cercana (con su banqueta, si acera); negativo, encima."""
    P = np.atleast_2d(P)
    if not len(vias): return np.full(len(P), 1e3)
    a, d = vias[:, :2], vias[:, 2:4] - vias[:, :2]; w = P[:, None] - a; u = np.clip((w * d).sum(2) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1); return (np.hypot(*(w - u[..., None] * d).transpose(2, 0, 1)) - vias[:, 4] - acera * np.array([BANQUETA(k) for k in vias[:, 5]])).min(1)
def simple(P, e):
    """El contorno con las esquinas que hacen falta."""
    def dp(a):
        if len(a) < 3: return [a[0]]
        t = a[-1] - a[0]; L = np.hypot(*t); d = np.abs((a - a[0]) @ np.array([-t[1], t[0]])) / L if L > 1e-6 else np.hypot(*(a - a[0]).T); k = int(d.argmax()); return dp(a[:k + 1]) + dp(a[k:]) if d[k] > e else [a[0]]
    k = int(np.hypot(*(P - P[0]).T).argmax()); return np.array(dp(P[:k + 1]) + dp(np.concatenate([P[k:], P[:1]])))
def contorno(p, cajas, casas, vias):
    """Lo leído más sus cajones, sin los edificios ni las banquetas de la página: el pedazo más grande, con el lote a la izquierda."""
    q = np.concatenate([p, *cajas]); m = Malla(np.array([q.min(0) - 5, q.max(0) + 5])); m.poligono(p, True); [m.poligono(c, True, .9) for c in cajas]; a = nd.binary_closing(m.m, nd.generate_binary_structure(2, 2), iterations=6); m.m[:] = False
    for e in casas: m.poligono(e, True, .2)
    if len(vias): m.raya(vias[:, :2], vias[:, 2:4], vias[:, 4] + [BANQUETA(k) + .15 for k in vias[:, 5]], True)
    a = nd.binary_opening(a & ~m.m, iterations=2); e, n = nd.label(a); a = nd.binary_fill_holes(e == 1 + np.bincount(e.ravel())[1:].argmax()); b = np.pad(a, 1); sig = collections.defaultdict(list); mejor = []
    for x, y in zip(*np.nonzero(a)):
        for falta, u, v in ((b[x + 1, y], (x, y), (x + 1, y)), (b[x + 2, y + 1], (x + 1, y), (x + 1, y + 1)), (b[x + 1, y + 2], (x + 1, y + 1), (x, y + 1)), (b[x, y + 1], (x, y + 1), (x, y))):
            if not falta: sig[u].append(v)
    while sig:
        u = u0 = next(iter(sig)); l = []
        while u in sig:
            l.append(u); v = sig[u].pop()
            if not sig[u]: del sig[u]
            u = v
        if len(l) > len(mejor): mejor = l
    p = simple(np.array(mejor) * PASO + m.o, .7); i = 0
    while i < len(p) > 4:   # las esquinas que la cuadrícula achaflanó vuelven a ser esquinas
        a, b, c, d = (p[(i + k) % len(p)] for k in range(4)); u, v = b - a, d - c; det = u[0] * v[1] - u[1] * v[0]; i += 1
        if np.hypot(*(c - b)) > 3.2 or min(np.hypot(*u), np.hypot(*v)) < 3.2 or abs(det) < .35 * np.hypot(*u) * np.hypot(*v): continue
        x = a + u * ((c - a)[0] * v[1] - (c - a)[1] * v[0]) / det
        if np.hypot(*(x - (b + c) / 2)) < 2.6 and (not len(vias) or hasta(x, vias)[0] > .1) and not any(S.dentro(x[None], e)[0] for e in casas): p = np.array([q for k, q in enumerate(p) if k not in (i % len(p), (i + 1) % len(p))] + [x]) if (i + 1) % len(p) < i % len(p) else np.concatenate([p[:i], x[None], p[i + 2:]]); i = 0
    return p
def acomoda(id_, p, pas):
    """Un lote de pensiones.py: sus filas sin lo que choca, su contorno, su barda con la entrada, y sus árboles."""
    M = PE.LOTES[id_]; q = np.concatenate([p, *[np.array(a[:4], float).reshape(2, 2) for a in M['filas'] + M.get('cordon', [])]]); lo, hi = q.min(0) - 9, q.max(0) + 9; casas = [e for e, _ in edificios(lo, hi)]; V = np.array(list(calles(lo - 12, hi + 12))).reshape(-1, 6); vias, paso = V[V[:, 5] > 4], V[V[:, 5] == 4]; T = np.array(list(arboles(lo, hi))).reshape(-1, 2); filas, cordon, cajas, fuera = [], [], [], collections.Counter()
    def cabe2(c, u, l, a):   # u: a lo largo del coche
        n = np.array([-u[1], u[0]]); K = c + (REJA[:, 1:] / 2.34 * l) * u + (REJA[:, :1] / 1.09 * a) * n; d = T - c
        return not (any(S.dentro(K, e).any() for e in casas) or hasta(K, vias).min() < .4 or len(T) and ((np.abs(d @ u) < l + .5) & (np.abs(d @ n) < a + .45)).any())
    for a, sal, w in [*((a, filas, ANCHO) for a in M['filas']), *((a, cordon, 6.) for a in M.get('cordon', []))]:
        A, B = np.array(a[:2], float), np.array(a[2:4], float); L = np.hypot(*(B - A)); t = (B - A) / L; k = round(L / w) + 1; n = np.array([-t[1], t[0]]); ini = 0; f0, f1 = a[5:7] if len(a) > 6 else (M.get('lleno', 94),) * 2; f = lambda i: round(f0 + (f1 - f0) * i / max(1, k - 1))
        # la calle de la página no siempre cae donde la del satélite: la fila se corre lo menos que haga falta, hasta 2.5 m
        prueba = lambda e: [cabe2(A + n * e + t * i * w, *((t, 2.3, .95) if w > 5 else (n, 2.34, 1.0))) for i in range(k)]
        ok = prueba(0); e = 0 if all(ok) else max((0, .5, -.5, 1, -1, 1.5, -1.5, 2, -2, 2.5, -2.5), key=lambda e: sum(prueba(e)) - .3 * abs(e)); ok = prueba(e) + [False]; A = A + n * e; fuera['corridas'] += e != 0; fuera['cajones'] += k - sum(ok)
        for i in range(k + 1):
            if ok[i]: continue
            if i - ini > 1: g, h = A + t * ini * w, A + t * (i - 1) * w; sal.append([*g, *h, *([a[4]] if w < 5 else []), f(ini), f(i - 1)]); cajas += [caja(A + t * j * w, t) if w < 5 else caja(A + t * j * w, n) for j in range(ini, i)]
            ini = i + 1
    p = contorno(p, cajas, casas, vias); puestos, rampa = [], []; lado = [(a, b, np.hypot(*(b - a)), (b - a) / np.hypot(*(b - a))) for a, b in zip(p, np.roll(p, -1, 0))]; pared = lambda P, r: np.array([any(S.dentro(x[None], e)[0] or lejos(x[None], e)[0] < r for e in casas) for x in np.atleast_2d(P)])
    if 'barda' in M:
        # la entrada: donde se vio, o donde el contorno queda más cerca de la calle y sin cajones enfrente
        mejor = None; centros = np.array([c.mean(0) for c in cajas])
        for a, b, L, t in lado:
            n = np.array([-t[1], t[0]])
            for s in np.arange(4.6, L - 4.5, .5):
                g = a + t * s; d = centros - g; tapa = ((np.abs(d @ t) < 2.6) & (d @ n > -1) & (d @ n < 8)).sum(); u = np.arange(0, 16, .25); r = hasta(g - n * u[:, None], V[V[:, 5] > 3], 0); r = float(u[r < .1][0]) if (r < .1).any() else 40.; v = (np.hypot(*(g - M['puerta'])) if 'puerta' in M else r) + 3 * tapa + 30 * pared(g + t * np.array([[-3.], [0], [3]]), .5).any()
                if len(T) and r < 16: e = T - g; v += 12 * ((np.abs(e @ t) < 3) & (e @ n > -r - 1.5) & (e @ n < 7)).any() + 8 * ((np.abs(np.abs(e @ t) - 4.4) < 2.2) & (np.abs(e @ n - 1.2) < 1.8)).sum()
                if mejor is None or v < mejor[0]: mejor = (v, g, t, n, r)
        G = None
        if mejor and mejor[0] < 60:
            _, g, t, n, r = mejor; G = g; rumbo = math.degrees(math.atan2(t[1], t[0])); est, col, z = M['barda']; q = lambda u, v: (g + t * u + n * v).round(2).tolist()
            if r < 16: rampa = [*q(0, .3), *q(0, -r - .3), 5.2]
            s = 1 if not pared([g - t * 4.1 + n * 1.7], 1.3)[0] else -1; puestos += [('garita', *q(-4.0 * s, 1.75), rumbo if s > 0 else rumbo + 180, 1.9, 1.6, 2.5, 'azul' if col == 'azul' else 'rojo'), ('pluma', *q(-2.45 * s, 1.9), rumbo + (0 if s > 0 else 180), .36, .36, 1.05, 'amarillo'), ('letrero', *q(4.9 * s, .05), rumbo, 3.2, .1, z + (1.6 if est in ('pua', 'encalada') else 1.1), 'amarillo')]
            # quien sale de reversa y quien le echa aguas, donde no toquen un cajón, un árbol ni una casa
            r0 = [(e, f) for e in (-1., 0, 1.) for f in (-2.5, -1.2, 0, 1.2, 2.5)]
            for v in (5.2, 4.6, 5.9, 6.6, 7.4):
                o = g + t * .3 * s + n * v; K = np.array([o + t * e * 1.05 + n * f for e, f in r0])
                if not any(S.dentro(K, c).any() for c in cajas) and not pared(K, .3).any() and (not len(T) or np.hypot(*(T - o).T).min() > 2.9): ENTRADAS.append((*o.round(2).tolist(), rumbo + 90, 1)); break
            o = g + t * 1.95 * s + n * .75
            if not len(T) or np.hypot(*(T - o).T).min() > 1.: ENTRADAS.append((*o.round(2).tolist(), rumbo + 90 + 24 * s, 0))
            # quien cobra, sentado detrás de la pluma, y quien le paga de pie
            a, b = g - t * 1.9 * s + n * 3.3, g - t * 1.12 * s + n * 2.6; mira = lambda p, q: math.degrees(math.atan2(*(q - p)[::-1])); K = np.array([c + d for c in (a, b) for d in ((-.35, -.35), (.35, -.35), (.35, .35), (-.35, .35))])
            if not any(S.dentro(K, c).any() for c in cajas) and not pared(K, .2).any() and (not len(T) or min(np.hypot(*(T - a).T).min(), np.hypot(*(T - b).T).min()) > .9): ENTRADAS.extend([(*a.round(2).tolist(), mira(a, b), 2), (*b.round(2).tolist(), mira(b, a), 3)])
            if est != 'seto': puestos.append(('porton', *q(5.3 * s, .5), rumbo, 5., .1, 2.2, 'blanco' if est != 'malla' else 'gris'))
        for a, b, L, t in lado:
            n = np.array([-t[1], t[0]]); s = np.arange(0, L + .01, min(.5, L)); P = a + t * s[:, None] + n * .12; ok = ~pared(P, .75) & (hasta(P, paso) > .7 if len(paso) else True)
            if G is not None: d = P - G; ok &= ~((np.abs(d @ mejor[2]) < 2.75) & (np.abs(d @ mejor[3]) < 1.2))
            if len(T): ok &= np.hypot(*(P[:, None] - T).transpose(2, 0, 1)).min(1) > .45
            i = 0
            while i < len(s):
                if not ok[i]: i += 1; continue
                j = i
                while j + 1 < len(s) and ok[j + 1]: j += 1
                l = s[j] - s[i]; k = max(1, math.ceil(l / 8))
                if l >= .7: puestos += [(M['barda'][0], *(a + t * (s[i] + l * (e + .5) / k) + n * .12).round(2).tolist(), round(math.degrees(math.atan2(t[1], t[0])), 1), round(l / k, 2), .18, M['barda'][2], M['barda'][1] or 'gris') for e in range(k)]
                i = j + 1
    # el lote chico no tiene postes: un reflector sobre la barda cada 22 m
    if area(p) < 5000 and M.get('barda', ('seto',))[0] != 'seto':
        luz = []
        for q in [q for q in puestos if q[0] == M['barda'][0] and q[4] > 2]:
            r = math.radians(q[3]); c = np.array(q[1:3]) + np.array([-math.sin(r), math.cos(r)]) * .2
            if all(np.hypot(*(c - e[0])) > 21 for e in luz) and (not len(T) or np.hypot(*(T - c).T).min() > 2.5): luz.append((c, q[3]))
        puestos += [('reflector', *c.round(2).tolist(), r, .3, .3, 4.6, 'gris') for c, r in luz]
    plantas = []; ESP = ('laurel', 'jacaranda', 'laurel', 'tabachin', 'laurel', 'rosamorada')
    for i, (x, y, r, *palma) in enumerate(M.get('arb', [])):
        c = np.array([x, y], float)
        if rampa and lejos(c[None], np.array([rampa[:2], rampa[2:4]]))[0] < 3.4 or pared(c, .8)[0] or hasta(c, vias, 0)[0] < .5 or len(T) and np.hypot(*(T - c).T).min() < .75 * r: continue
        if palma: plantas.append((x, y, round(6.5 + 2.4 * (i * .618 % 1), 1), 'washingtonia', r)); continue
        plantas.append((x, y, round(1.35 * r + 2.6, 1), ESP[(i + len(plantas)) % 6] if r > 3.2 else ('laurel', 'naranjo')[i % 2], round(.92 * r, 1)))
    if M.get('barda', '.')[0] == 'seto': S2 = [q for q in puestos if q[0] == 'seto']; puestos = [q for q in puestos if q[0] != 'seto']; plantas += [(round(x + math.cos(math.radians(a)) * u, 1), round(y + math.sin(math.radians(a)) * u, 1), round(1.15 + .25 * (k % 3) / 2, 2), 'arbusto', .8) for _, x, y, a, l, *_ in S2 for k, u in enumerate(np.arange(-l / 2 + .5, l / 2, 1.25))]
    print(id_, 'filas corridas', fuera['corridas'], 'cajones quitados', fuera['cajones'], 'quedan', len(cajas), 'cajones;', len(puestos), 'piezas,', len(plantas), 'plantas; entrada', None if 'barda' not in M or G is None else G.round(1).tolist(), 'a', None if not rampa else round(mejor[4], 1), 'm de la calle'); return p, dict(M, filas=filas, cordon=cordon, puestos=puestos, plantas=plantas, rampa=rampa)

SUELO = dict(concrete=1, paving_stones=1, sett=1, grass_paver=2, dirt=2, gravel=2, unpaved=2, ground=2, fine_gravel=2, earth=2, compacted=2)
def haz(a):
    global SEGUIDAS; id_, t, p, h, pas, mano = a; SEGUIDAS = str(id_).startswith(('andares', 'tec-')); f = [] if id_ in PE.LOTES else llena(p, h, pas, True, mano)
    if 'filas' in mano: f = [(np.array(a[:2]), (np.array(a[2:4]) - a[:2]) / np.hypot(a[2] - a[0], a[3] - a[1]), round(np.hypot(a[2] - a[0], a[3] - a[1]) / ANCHO) + 1, a[4], ANCHO) for a in mano['filas']]
    f += [(np.array(a[:2]), (np.array(a[2:4]) - a[:2]) / np.hypot(a[2] - a[0], a[3] - a[1]), round(np.hypot(a[2] - a[0], a[3] - a[1]) / 6) + 1, 2, 6.) for a in mano.get('cordon', [])]
    if id_ in PE.LOTES: return id_, t, p, h, f, np.array([a[-2:] for a in mano['filas'] + mano['cordon']], int), 'pension', mano['suelo'], [] if any(q[0] == 'reflector' for q in mano['puestos']) else postes(p, f), []
    u = uso(t, p); L = LLENO[u]; e = puerta(p) if u not in ('estadio', 'corralon') else None; F = []
    if f:
        P = np.concatenate([[c, c + g * (k - 1) * w] for c, g, k, l, w in f]); d = np.hypot(*(P - AKRON).T) if u == 'estadio' else lejos(P, e) if e is not None else np.zeros(len(P))
        q = (d - d.min()) / max(d.max() - d.min(), 45); v = L + ((.02 - .07 * q) if u == 'estadio' else 0 if e is None or u == 'corralon' else .16 - .42 * q); F = np.clip(np.round(v * 100), 3, 100).astype(int).reshape(-1, 2) if np.ndim(v) else np.full((len(f), 2), int(L * 100))
    return id_, t, p, h, f, F, u, mano.get('suelo', SUELO.get(t.get('surface', '').split(':')[0], 0)), mano.get('faros') or postes(p, f), mano.get('islas', []) + mano.get('tierra', [])

if __name__ == '__main__':
    import time; from multiprocessing import Pool; T0 = time.time()
    L = lotes(); usado = np.zeros(len(PASILLOS), bool); T = []; print(len(L), 'contornos;', len(PASILLOS), 'pasillos')
    solo = [a for a in sys.argv[1:] if a.isdigit() or a in A_MANO] + [str(k) for k in PE.LOTES if 'pensiones' in sys.argv]; RAMPAS = []; ENTRADAS = []; DEL_AKRON = list(PUESTOS)
    for id_, t, p, h in L:
        c = np.flatnonzero((PC > p.min(0) - 20).all(1) & (PC < p.max(0) + 20).all(1) & ~usado); mios = [k for k in c if S.dentro(np.concatenate([np.linspace(PASILLOS[k][0], PASILLOS[k][-1], 5)[1:-1], PASILLOS[k]]), p).mean() > .45]; usado[mios] = True; T.append((id_, t, p, h, [PASILLOS[k] for k in mios]))
    T += [(k, {}, np.array(m['p']), [], [np.array(q) for q in m.get('pas', [])]) for k, m in A_MANO.items() if 'p' in m]
    if solo: T = [q for q in T if str(q[0]) in solo or np.hypot(*(q[2].mean(0) - AKRON)) < 760 and 'akron' in sys.argv]
    if 'akron' in sys.argv and not solo: T = [q for q in T if np.hypot(*(q[2].mean(0) - AKRON)) < 760]
    T += [(k, {}, np.array(m['p'], float), [], []) for k, m in PE.LOTES.items() if 'p' in m and (not solo or k in solo or 'pensiones' in sys.argv)]
    for i, (id_, t, p, h, pas) in enumerate(T):
        m = A_MANO.get(id_, {})
        if id_ in PE.LOTES: p, m = acomoda(id_, p, pas); PUESTOS += m['puestos']; PLANTAS += m['plantas']; RAMPAS += [m['rampa']] * bool(m['rampa'])
        T[i] = (id_, t, p, h, pas, m)
    T.sort(key=lambda q: -area(q[2]))
    with Pool(min(3, len(T))) as P: R = descruza(P.map(haz, T, 1))
    n = collections.Counter(); m = collections.Counter()
    for q in R: n[q[6]] += sum(x[2] for x in q[4]); m[q[6]] += 1
    print('cajones', sum(n.values()), 'filas', sum(len(q[4]) for q in R), 'postes', sum(len(q[8]) for q in R), f'{time.time() - T0:.0f} s'); print({k: (m[k], n[k]) for k in m}); print('sin cajones', sum(1 for q in R if not q[4]))
    if solo: [print(q[0], q[1].get('name'), f'{area(q[2]):.0f} m²', len(q[4]), 'filas', sum(x[2] for x in q[4]), 'cajones', len(q[8]), 'postes', q[6]) for q in R]
    if '--json' in sys.argv: Path(sys.argv[sys.argv.index('--json') + 1]).write_text(json.dumps([[str(q[0]), q[2].round(2).tolist(), [[*c.round(2).tolist(), math.atan2(t[1], t[0]), k, l, w] for c, t, k, l, w in q[4]], [list(map(float, a)) for a in q[8]]] for q in R]))
    USO = list(LLENO); d = []
    for id_, t, p, h, f, F, u, su, fa, isl in sorted(R, key=lambda q: (round(q[2][0][0] / 500), q[2][0][1])):
        o = np.floor(p.min(0)); dm = lambda a: np.round(np.asarray(a) * 10).astype(int).tolist(); gira = lambda a, s: a if ((a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]).sum() > 0) == s else a[::-1]
        d.append([int(o[0]), int(o[1]), USO.index(u), su, [dm((gira(p, True) - o).ravel()), *(dm((gira(np.array(q), False) - o).ravel()) for q in [*h, *isl])], [v for (c, g, k, l, w), (a, b) in zip(f, F) for v in (*dm(c - o), *dm(g * (k - 1) * w), k, l, int(a), int(b))], dm((np.array(fa) - o).ravel()) if len(fa) else []])
    dec = lambda q: [round(v, 1) if isinstance(v, float) else v for v in q]
    b = gzip.compress(json.dumps(dict(lotes=d, plantas=[dec(q) for q in PLANTAS], puestos=[dec(q) for q in PUESTOS], pasos=[[round(v) for q in l for v in q] for l in PASOS], rampas=[dec(q) for q in RAMPAS], entradas=[dec(q) for q in ENTRADAS], campo=CA.datos([q[2] for q in R], DEL_AKRON, PASOS)), separators=(',', ':')).encode(), 9, mtime=0); print('autos.gz', len(b))
    if '--ve' not in sys.argv: (REPO / 'web/capas-3d/autos.gz').write_bytes(b)
