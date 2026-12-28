"""Paso 4. Tramos techados de cada túnel, leídos a ojo en las tiras de satélite enderezadas (metros sobre la línea del túnel, en el orden de tiras.py). Lo que no está aquí va techado de punta a punta de su etiqueta."""
import json
from rutas import S
T={0:[(0,865),(922,948)],1:[(65,150),(240,398),(432,596)],2:[(62,278),(368,408),(612,825)],3:[],5:[(8,228),(275,410),(460,657)],6:[(0,78),(165,312),(600,632)],7:[(157,170),(198,250),(385,428)],8:[(0,8),(22,420)],9:[(2,213),(378,396)],11:[(5,345)],12:[(12,178)],14:[(110,163)],15:[(90,182)],
 18:[(7,160)],19:[(78,98),(120,139)],20:[(3,230)],22:[(5,208)],23:[(68,118)],26:[(0,38),(65,186)],28:[(35,175)],29:[(13,28),(49,112),(124,134)],30:[(3,135)],31:[(4,17),(33,50),(82,102),(117,131)],32:[(4,17),(33,50),(82,102),(117,131)],33:[(10,128)],34:[(78,127)],
 37:[(0,15),(42,75),(97,118)],38:[(2,108)],39:[(5,101)],41:[(2,36),(42,57),(64,97)],42:[(10,91)],43:[(2,12),(31,87)],46:[(3,80)],54:[(5,21),(31,43),(50,68)],62:[(8,62)]}
PUNTAL={0:[(865,922)],1:[(150,240),(398,432)],28:[(0,35)]}   # tramos abiertos con puntales de concreto
E=json.load(open(S+'tT1.json'))
# el otro sentido de La Minerva, que tiras.py no trae: la misma abertura, sobre su propia línea
OTRAS=[([435034522,284557009],[[-4105.1,315.1],[-4014.5,461.6],[-3944.4,579.3],[-3871.9,699.3],[-3616.1,1123.0]],[(0,25),(82,945)],[(25,82)])]
json.dump({'techo':[[E[k]['vias'],E[k]['p'],v] for k,v in T.items()]+[[w,p,v] for w,p,v,_ in OTRAS],'puntal':[[E[k]['vias'],E[k]['p'],v] for k,v in PUNTAL.items()]+[[w,p,u] for w,p,_,u in OTRAS]},open(S+'techos.json','w'))
print(len(T),'túneles con tramos',sum(map(len,T.values())))
