"""Regla de Victoria: si hay varias promos de un producto (ej. una unidad y el rack de 4), vale siempre la MÁS CARA.
corregir() sube el precio de la web cuando quedó por debajo de esa promo.
Precio nuevo: promo + 10% terminado en 999, sin pasar el precio de Mercado Libre (y nunca menos que la promo).
Uso como chequeo: python3 scripts/promos_precio.py  -> lista los casos y termina con error si hay alguno (GitHub avisa por mail)."""
import json, os, re, sys

def num(v):
    try: return int(float(re.sub(r'[^\d.]', '', str(v)) or 0))
    except ValueError: return 0

def corregir(cat, promos, precio_ml):
    top = {}
    for x in promos:
        ps = x.get('productos') or []
        if len(ps) == 1: top[ps[0]] = max(top.get(ps[0], 0), num(x.get('precio')))
    casos = []
    for x in cat:
        promo, p = top.get(x['sku'], 0), num(x.get('precio'))
        if not p or p >= promo: continue
        nuevo = -(-promo * 11 // 10000) * 1000 - 1
        ml = num(precio_ml.get(x['sku']))
        if ml: nuevo = min(nuevo, ml)
        nuevo = max(nuevo, promo)
        x['precio'] = str(nuevo)
        if num(x.get('precio_anterior')) <= nuevo: x['precio_anterior'] = ''
        casos.append((x['sku'], x['nombre'], p, nuevo, promo))
    return casos

if __name__ == '__main__':
    PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
    lee = lambda f: json.load(open(os.path.join(PUB, f), encoding='utf-8'))
    cat, ov = lee('catalogo-ml.json'), lee('overrides.json')
    ml = {x['sku']: x.get('precio') for x in cat}
    for x in cat:
        if ov.get(x['sku'], {}).get('precio'): x['precio'] = ov[x['sku']]['precio']
    casos = corregir(cat, lee('promos.json'), ml)
    for sku, nombre, antes, ahora, promo in casos:
        print(f'::error::{nombre} ({sku}): la web decía {antes}, hay una promo a {promo}. La web pasa a {ahora}.')
    print('Casos:', len(casos)); sys.exit(1 if casos else 0)
