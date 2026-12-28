"""Aplica public/overrides.json (cambios hechos desde /masteredit) sobre public/catalogo-ml.json.
Corre en el build de Vercel antes que todo; no se commitea el resultado."""
import json, os
PUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
try: OV = json.load(open(os.path.join(PUB, 'overrides.json')))
except Exception: OV = {}
p = os.path.join(PUB, 'catalogo-ml.json'); C = json.load(open(p)); n = 0
PRECIO_ML = {x['sku']: x.get('precio') for x in C}
for x in C:
    o = OV.get(x['sku'])
    if not o: continue
    for k in ('nombre', 'precio', 'precio_anterior', 'precio_transferencia', 'stock', 'descripcion', 'imagenes'):
        if k in o and o[k] not in (None, ''): x[k] = o[k]
    if o.get('stock') == 'No': x['agotado'] = 'Sí'  # agotado a mano: le gana también a la planilla
    # agotado 'ml': agotado mientras Mercado Libre no lo tenga activo; cuando vuelve a ML, vuelve solo a la web
    if o.get('agotado') == 'ml' and x.get('stock') != 'Sí': x['agotado'] = 'Sí'
    n += 1
json.dump(C, open(p, 'w'), ensure_ascii=False)
print(n, 'productos con cambios de /masteredit')

# --- Promos: el precio de la web nunca puede ser menor que la promo más cara del mismo producto ---
from promos_precio import corregir
for sku, nombre, antes, ahora, promo in corregir(C, json.load(open(os.path.join(PUB, 'promos.json'))), PRECIO_ML):
    print(f'OJO promo más cara que la web: {nombre} ({sku}): {antes} -> {ahora} (promo {promo})')

# --- Usados: se marcan solos por el título, más los que no lo dicen en el título ---
import re
USADOS = {'MLA4044653628'}  # Bandeja Pioneer PL-Z85
for x in C:
    if x['sku'] in USADOS or re.search(r'\busad[oa]s?\b', x.get('nombre', ''), re.I): x['condicion'] = 'Usado'
json.dump(C, open(p, 'w'), ensure_ascii=False)

# --- Limpieza automática del catálogo para la web (auditoría QA) ---
import re
C = json.load(open(p))
ML = re.compile(r'[^.\n•]*(mercado ?env[ií]os|mercado ?l[ií]der|mercadol[ií]der|compra protegida|calificaci[oó]n m[aá]s alta de mercado libre|reputaci[oó]n.{0,20}mercado libre)[^.\n•]*[.\n]?', re.I)
MARCAS = {'jbl':'JBL','dbx':'DBX','skp':'SKP','gbr':'GBR','dj':'DJ','led':'LED','rgb':'RGB','rgbw':'RGBW','dmx':'DMX','usb':'USB','uhf':'UHF','xlr':'XLR','bt':'BT','uv':'UV','pa':'PA'}
def titulo(n):
    ws = n.split()
    if sum(1 for w in ws if w[:1].islower()) < len(ws) / 2: return n
    out = []
    for w in ws:
        lw = w.lower()
        if lw in MARCAS: out.append(MARCAS[lw])
        elif re.search(r'\d', w) and re.search(r'[a-z]', w, re.I) and len(w) <= 12: out.append(w.upper())
        else: out.append(w[:1].upper() + w[1:])
    return ' '.join(out)
vistos = {}; ocultos = 0
for x in C:
    if x.get('descripcion'): x['descripcion'] = re.sub(r'[^\n.|]*\b40 a[ñn]os[^\n.|]*[.|]?', '', ML.sub('', x['descripcion']), flags=re.I).strip()
    x['nombre'] = titulo(x['nombre'])
    if x.get('stock') == 'Sí' and not re.search(r'https?://', x.get('imagenes', '')): x['stock'] = 'No'; ocultos += 1
for x in sorted([x for x in C if x.get('stock') == 'Sí'], key=lambda x: float(re.sub(r'[^\d.]', '', str(x.get('precio'))) or 0)):
    k = re.sub(r'\W+', ' ', x['nombre'].lower()).strip()
    if k in vistos: x['stock'] = 'No'; ocultos += 1
    else: vistos[k] = x['sku']
json.dump(C, open(p, 'w'), ensure_ascii=False)
print('limpieza: ocultos (duplicados / sin foto):', ocultos)
