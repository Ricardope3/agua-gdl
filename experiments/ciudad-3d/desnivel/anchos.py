"""Qué tan ancha es de veras cada calle de un paso a desnivel: por sus carriles. Lo pintado en el suelo trae un solo ancho por clase, y en un túnel de dos carriles sobraba metro y medio de cada lado, encima de la lateral."""
def uno(t): return t.get('oneway') in ('yes', '-1', '1') or t.get('highway', '').startswith('motorway') or t.get('junction') == 'roundabout'
def dichos(t):
    try: return int(float(t.get('lanes', '0').split(';')[0]))
    except ValueError: return 0
def carriles(t, mw):   # los que dice OpenStreetMap, si caben en lo pintado; si no dice, dos por sentido, y uno en los enlaces
    cab = max(1, int((2 * mw + .3) // 2.7)); n = dichos(t) or ((1 if t.get('highway', '').endswith('_link') else 2) if uno(t) else 2 * max(1, min(cab // 2, 2)))
    return max(1, min(n, cab))
def medio(t, mw): return min(mw, carriles(t, mw) * 1.7 + .5)                       # medio ancho de rodamiento
def justo(t, mw): n = dichos(t); return min(mw, n * 1.5 + .2) if n else min(mw, 2.2)   # el menor con que cabe: más pegadas que esto, dos calles van a la misma altura
