"""Agranda las fotos principales chicas (< 500 px de lado) para Google Merchant Center.
Las centra en un cuadrado blanco de 1000x1000 y las guarda en public/feed-img/<sku>.jpg.
public/feed-img.json = {sku: url_original}; el feed usa la versión grande cuando existe.
Corre en GitHub Actions (allí sí hay acceso a las fotos de Mercado Libre)."""
import json, os, io, re, urllib.request
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.join(D, '..', '..', 'public')
OUT = os.path.join(PUB, 'feed-img'); os.makedirs(OUT, exist_ok=True)
MAPA = os.path.join(PUB, 'feed-img.json')
try: hecho = json.load(open(MAPA))
except Exception: hecho = {}
cat = json.load(open(os.path.join(PUB, 'catalogo-ml.json')))
nuevo, n = {}, 0
for x in cat:
    if x.get('stock', 'Sí') == 'No': continue
    imgs = [u for u in re.split(r'[\s,]+', x.get('imagenes', '')) if u.startswith('http')]
    if not imgs: continue
    src = imgs[0].replace('-F.webp', '-F.jpg'); sku = x['sku']
    dest = os.path.join(OUT, sku + '.jpg')
    if hecho.get(sku) == src and os.path.exists(dest): nuevo[sku] = src; continue
    try:
        req = urllib.request.Request(src, headers={'User-Agent': 'Mozilla/5.0'})
        im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=20).read()))
    except Exception as e:
        print('error', sku, e); continue
    if min(im.size) >= 500:
        if os.path.exists(dest): os.remove(dest)
        continue
    im = im.convert('RGBA'); esc = 1000 / max(im.size)
    im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
    fondo = Image.new('RGBA', (1000, 1000), (255, 255, 255, 255))
    fondo.alpha_composite(im, ((1000 - im.width) // 2, (1000 - im.height) // 2))
    fondo.convert('RGB').save(dest, quality=90); nuevo[sku] = src; n += 1
for f in os.listdir(OUT):
    if f[:-4] not in nuevo: os.remove(os.path.join(OUT, f))
json.dump(nuevo, open(MAPA, 'w'), indent=0)
print(n, 'fotos nuevas;', len(nuevo), 'agrandadas en total')
