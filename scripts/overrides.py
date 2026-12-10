"""Aplica public/overrides.json (cambios hechos desde /masteredit) sobre public/catalogo-ml.json.
Corre en el build de Vercel antes que todo; no se commitea el resultado."""
import json, os
PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
try: OV = json.load(open(os.path.join(PUB, 'overrides.json')))
except Exception: OV = {}
p = os.path.join(PUB, 'catalogo-ml.json'); C = json.load(open(p)); n = 0
for x in C:
    o = OV.get(x['sku'])
    if not o: continue
    for k in ('nombre', 'precio', 'precio_anterior', 'stock', 'descripcion', 'imagenes'):
        if k in o and o[k] not in (None, ''): x[k] = o[k]
    n += 1
json.dump(C, open(p, 'w'), ensure_ascii=False)
print(n, 'productos con cambios de /masteredit')
