"""Arma las filas de la hoja "Precios" a partir del resultado de ml_precios.js.
Uso: python3 scripts/precios_planilla.py res.json  -> escribe scripts/precios/filas.json y alertas.json
Referencia: mediana de los (hasta) 5 más baratos de otros vendedores. Estado: "Muy alto" si mi precio > ref*1.15,
"Muy barato" si mi precio < el más barato de los otros *0.85 (debajo de todos), si no "Bien".
"""
import json, sys, datetime, os
UMBRAL = 0.15
cat = {x['sku']: x for x in json.load(open('public/catalogo-ml.json'))}
# se pueden pasar varios res.json (ej. dos corridas): se juntan los candidatos de cada producto
res = {}
for f in sys.argv[1:]:
    for sku, v in json.load(open(f)).items():
        r = res.setdefault(sku, [0, [], [], [], []])
        for i, id_ in enumerate(v[2]):
            if id_ not in r[2]:
                for k in range(1, 5): r[k].append(v[k][i] if i < len(v[k]) else '')

# Filtro final por título: medidas (1mt, 300w, 12 pulgadas) y opuestos (macho/hembra, uv/rgb, pasivo/activo)
import re, unicodedata
UNI = {'m': 'm', 'mt': 'm', 'mts': 'm', 'metro': 'm', 'metros': 'm', 'w': 'w', 'wts': 'w', 'watt': 'w', 'watts': 'w',
       'v': 'v', 'a': 'a', 'mm': 'mm', 'cm': 'cm', 'lt': 'l', 'lts': 'l', 'l': 'l', 'litro': 'l', 'litros': 'l',
       'p': 'p', 'pulg': 'p', 'pulgada': 'p', 'pulgadas': 'p', 'kg': 'kg', 'mah': 'mah', 'ch': 'ch', 'canales': 'ch'}
def tok(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower().replace('"', ' pulgadas ').replace("''", ' pulgadas ')
    return re.findall(r'[a-z]+|\d+(?:[.,]\d+)?', s)
def medidas(s):
    t = tok(s); out = set()
    for i, w in enumerate(t):
        if re.match(r'\d', w) and i + 1 < len(t) and t[i + 1] in UNI: out.add(w.replace(',', '.') + UNI[t[i + 1]])
    # bafles/parlantes: el primer 6/8/10/12/15/18/21 suelto son las pulgadas
    if set(t) & {'bafle', 'bafles', 'parlante', 'parlantes', 'woofer', 'subwoofer', 'caja'} and not any(m.endswith('p') for m in out):
        n = next((w for w in t if w in {'6', '8', '10', '12', '15', '18', '21'}), None)
        if n: out.add(n + 'p')
    return out
OPUESTOS = [({'macho'}, {'hembra'}), ({'uv', 'ultravioleta'}, {'rgb', 'rgbw', 'rgba'}),
            ({'pasivo'}, {'activo', 'potenciado', 'amplificado'})]
def mismo(mio, otro):
    a, b = set(tok(mio)), set(tok(otro))
    for x, y in OPUESTOS:
        if (a & x and not a & y and b & y and not b & x) or (a & y and not a & x and b & x and not b & y): return False
    ma, mb = medidas(mio), medidas(otro)
    for m in ma:  # si el otro da la misma magnitud con otro número, es otro producto
        u = re.sub(r'^[\d.]+', '', m)
        if m not in mb and any(re.sub(r'^[\d.]+', '', n) == u for n in mb): return False
    return True
_cat0 = {x['sku']: x['nombre'] for x in json.load(open('public/catalogo-ml.json'))}
# marcas: si mi título nombra una marca conocida (Roland, Ionify, Tecshow...), el otro tiene que tener la misma
GENERICAS = {'generica', 'generico', 'generic', 'led', 'pro', 'audio', 'sin', 'marca', 'otro', 'otros', 'original', 'premium', 'time'}
MARCAS = set()
for x in json.load(open('public/catalogo-ml.json')):
    t = tok(x.get('marca') or '')
    if t:
        for w in (t[0], ''.join(t)):
            if len(w) >= 3 and w not in GENERICAS and not w.isdigit(): MARCAS.add(w)
MARCAS |= {'tecshow', 'tecnoshow', 'roland', 'yamaha', 'kawai', 'casio', 'korg', 'sony', 'philips', 'samsung', 'qcy', 'ionify', 'gadnic',
           'audiopipe', 'vivitar', 'noga', 'sit', 'ljd', 'lane', 'cablelab', 'proel', 'venetian', 'alesis', 'akg', 'sennheiser', 'audiotechnica', 'peavey', 'fender', 'ibanez'}
def marcas(s):
    t = tok(s); return (set(t) | {a + b for a, b in zip(t, t[1:])}) & MARCAS
_mismo0 = mismo
def mismo(mio, otro):
    bm = marcas(mio)
    if bm and not bm & (set(tok(otro)) | {a + b for a, b in zip(tok(otro), tok(otro)[1:])}): return False
    a, b = tok(mio), tok(otro); sa, sb = set(a), set(b)
    # repuestos/adaptadores: si el mío lo es y el otro no, es otro producto (y al revés lo filtra ml_precios.js)
    if sa & {'repuesto', 'adaptador', 'vincha'} and not sb & (sa & {'repuesto', 'adaptador', 'vincha'}): return False
    # tipos de ficha: todas las del mío tienen que estar en el otro (xlr = canon, 6.5 = 6.3)
    norm_c = lambda ss: {('xlr' if w == 'canon' else w) for w in ss}
    CONN = {'rca', 'bnc', 'uhf', 'din', 'speakon', 'xlr', 'tnc', 'sma', 'usb', 'hdmi', 'rj45', 'powercom', 'interlock'}
    if not (norm_c(sa) & CONN) - {'usb'} <= norm_c(sb): return False
    if (norm_c(sb) & CONN) - norm_c(sa) - {'usb'}: return False
    # misma marca: si el otro trae un código de modelo que el mío no tiene (h2o, fs560), es otro modelo
    cod = lambda t: {w for w in t if re.search(r'[a-z]', w) and re.search(r'\d', w)}
    raw = lambda s: re.findall(r'[a-z0-9]+', unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower())
    unid = lambda w: re.fullmatch(r'\d+(?:v|w|a|m|mt|mts|mm|cm|mah|kg|db|dbi|hz|ch|p|x|u|un|k|gb)', w)
    cods_b = {w for w in cod(raw(otro)) if not unid(w)}
    if bm and not {w for w in cod(raw(mio)) if not unid(w)} and cods_b: return False
    return _mismo0(mio, otro)
for sku, v in res.items():
    if sku not in _cat0: continue
    keep = [i for i in range(len(v[2])) if mismo(_cat0[sku], v[3][i] or '')]
    keep = sorted(keep, key=lambda i: v[1][i])[:5]
    res[sku] = [0] + [[v[k][i] for i in keep] for k in range(1, 5)]
hoy = datetime.date.today().strftime('%d/%m/%Y')
orden = {'Muy barato': 0, 'Muy alto': 1, 'Bien': 2}
filas = []
def referencia(precios):
    s = sorted(precios)[:5]
    if not s: return None, []
    n = len(s)  # mediana real de los otros vendedores (antes: promedio de los 2 más baratos, que mezclaba extremos)
    return round(s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2), s
# excluir.json: {sku: [ids de otros vendedores que NO son el mismo producto]} (revisado por fotos)
excl = json.load(open('scripts/precios/excluir.json')) if os.path.exists('scripts/precios/excluir.json') else {}
minimo = {}
for sku, v in res.items():
    precios, ids = v[1], v[2]
    if sku in excl:
        keep = [i for i, id_ in enumerate(ids) if id_ not in excl[sku]]
        precios = [precios[i] for i in keep]; ids = [ids[i] for i in keep]
    x = cat.get(sku)
    if not x: continue
    p = int(float(x['precio']))
    med, precios = referencia(precios)
    pr = (precios + [''] * 5)[:5]
    if med is None:
        filas.append([x['nombre'], p, '', '', 'Sin iguales en ML', *pr, x['link'], hoy]); continue
    res[sku][0] = med
    dif = p / med - 1
    # "Muy barato" solo si estoy más de 15% debajo del MÁS BARATO de los otros (debajo de todos, no solo de la mediana)
    minimo[sku] = min(precios)
    est = 'Muy alto' if dif > UMBRAL else 'Muy barato' if p < minimo[sku] * (1 - UMBRAL) else 'Bien'
    filas.append([x['nombre'], p, med, round(dif * 100), est, *pr, x['link'], hoy])
filas.sort(key=lambda f: (orden.get(f[4], 3), -abs(f[3] or 0)))
os.makedirs('scripts/precios', exist_ok=True)
import csv
with open('scripts/precios/precios.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['Producto', 'Mi precio', 'Referencia ML', 'Diferencia %', 'Estado', 'Precio 1', 'Precio 2', 'Precio 3', 'Precio 4', 'Precio 5', 'Link', 'Actualizado'])
    w.writerows(filas)
baratos = [{'sku': s, 'nombre': cat[s]['nombre'], 'precio': int(float(cat[s]['precio'])), 'mediana': v[0]}
           for s, v in res.items() if s in cat and v[0] and s in minimo and int(float(cat[s]['precio'])) < minimo[s] * (1 - UMBRAL)]
prev = set()
if os.path.exists('scripts/precios/baratos.json'):
    prev = {b['sku'] for b in json.load(open('scripts/precios/baratos.json'))}
json.dump(baratos, open('scripts/precios/baratos.json', 'w'), ensure_ascii=False, indent=0)
nuevos = [b for b in baratos if b['sku'] not in prev]
json.dump(nuevos, open('scripts/precios/alertas.json', 'w'), ensure_ascii=False, indent=0)
print(len(filas), 'filas;', {e: sum(f[4] == e for f in filas) for e in orden}, '; nuevos muy baratos:', len(nuevos))
