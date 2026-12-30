"""Genera una página HTML real por producto en public/p/<slug>/index.html y el sitemap con todas,
para que Google pueda encontrar cada producto (la tienda usa #, que Google no indexa).
Corre solo en cada deploy (prebuild). Saca los productos marcados ELIMINAR en la planilla.
Uso: python3 scripts/paginas_producto.py"""
import json, os, re, unicodedata, html, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.join(D, '..', 'public'); OUT = os.path.join(PUB, 'p')
SITE = 'https://www.tecnoshow.com.ar'; WA = '5492614189999'
os.makedirs(OUT, exist_ok=True)
cat = json.load(open(os.path.join(PUB, 'catalogo-ml.json')))
try: SKUV = json.load(open(os.path.join(PUB, 'sku-ml.json')))
except Exception: SKUV = {}
try: FIMG = json.load(open(os.path.join(PUB, 'feed-img.json')))
except Exception: FIMG = {}
CDN = 'https://raw.githubusercontent.com/vickyvelas/TecnoShow/main/public/feed-img/'
ocultos = set()
try:
    filas = json.load(urllib.request.urlopen('https://opensheet.elk.sh/1JwkT3fv9DmZi4esw3Fw6sgc71hg-1xOS4gS__yxFBsc/1', timeout=20))
    for f in filas:
        if any(re.match(r'^(stock|ocultar|eliminar|estado)$', k.strip(), re.I) and
               re.match(r'^(eliminar|eliminado|borrar|ocultar|oculto)$', str(v).strip(), re.I) for k, v in f.items()):
            ocultos.add(str(f.get('sku', '')).strip())
except Exception:
    pass

def slug(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', t)).strip('-')[:70].rstrip('-') or 'producto'

def precio(n): return '$ ' + f'{int(n):,}'.replace(',', '.')

E = html.escape
# slugs de todos los productos (los relacionados los necesitan antes de escribir las páginas)
SLUG, _v = {}, set()
for x in cat:
    if not x.get('nombre') or x['sku'] in ocultos: continue
    s = slug(x['nombre'])
    if s in _v: s = s + '-' + x['sku'].lower()
    _v.add(s); SLUG[x['sku']] = s
numv = lambda v: int(re.sub(r'\D', '', str(v)) or 0)
GRUPO = {}
for x in cat:
    if x['sku'] in SLUG and x.get('stock') != 'No' and float(x.get('precio') or 0) and 'http' in x.get('imagenes', ''):
        for k in {(x.get('categoria'), x.get('subcategoria')), (x.get('categoria'), None)}: GRUPO.setdefault(k, []).append(x)
for g in GRUPO.values(): g.sort(key=lambda x: (-numv(x.get('vendidos')), -float(x['precio'])))
def relacionados(x):
    out, vistos = [], {x['nombre'].lower()}
    for k in ((x.get('categoria'), x.get('subcategoria')), (x.get('categoria'), None)):
        for y in GRUPO.get(k, []):
            if y['sku'] != x['sku'] and y['nombre'].lower() not in vistos and len(out) < 6: out.append(y); vistos.add(y['nombre'].lower())
    return out
MENU = [('Audio', 'Parlantes y amplificación'), ('Iluminación', 'Iluminación'), ('DJ', 'DJ y consolas'), ('Micrófonos', 'Micrófonos'),
        ('Auriculares', 'Auriculares'), ('Humo', 'Máquinas de humo'), ('Soportes', 'Soportes, fundas y estructuras'), ('Cables', 'Cables y conectores')]
NAV = '<a href="/?ofertas=1">Ofertas</a>' + ''.join(f'<a href="/?c={slug(c)}">{t}</a>' for t, c in MENU) + '<a href="/?marketplace=1">Marketplace</a>'
CSS = """*{box-sizing:border-box}body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;color:#1b1930;background:#f5f5f8;line-height:1.45}a{color:inherit}
.top{background:#fff}.top>div,main,.nav>div{max-width:1120px;margin:auto;padding:12px 16px}.top>div{display:flex;gap:16px;align-items:center;flex-wrap:wrap}.top img{height:42px;display:block}
.top form{flex:1;min-width:210px;display:flex}.top input{flex:1;min-width:0;border:1px solid #cfcde0;border-right:0;border-radius:8px 0 0 8px;padding:11px 14px;font:inherit}.top form button{border:0;border-radius:0 8px 8px 0;background:#5b35e0;color:#fff;padding:0 16px;font:inherit;font-weight:600;cursor:pointer}
.nav{background:#1d1a30;color:#fff}.nav>div{display:flex;gap:20px;overflow-x:auto;padding:10px 16px;white-space:nowrap;font-size:15px}.nav a{text-decoration:none}
.mig{font-size:14px;color:#5d5a72;margin:4px 0 14px}.pv{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:28px;background:#fff;border-radius:14px;padding:22px}
.big{width:100%;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:10px}.th{display:flex;gap:8px;overflow-x:auto;margin-top:10px}.th button{flex:none;width:66px;height:66px;padding:2px;border:1px solid #ddd;border-radius:8px;background:#fff;cursor:pointer}.th button.on{border:2px solid #5b35e0}.th img{width:100%;height:100%;object-fit:contain}
h1{font-size:25px;line-height:1.25;margin:0 0 10px}h2{font-size:20px;margin:30px 0 12px}.tag{display:inline-block;font-size:13px;border:1px solid #cfcde0;border-radius:20px;padding:3px 11px;margin-right:6px}.tag.us{background:#0b6b5c;border-color:#0b6b5c;color:#fff}
.ant{color:#6b6880;font-size:16px}.pr{font-size:32px;font-weight:750;margin:2px 0 0}.cu{color:#5d5a72;font-size:14px;margin:0}.tr{background:#e7f6ec;color:#0a5c2b;border-radius:10px;padding:12px 14px;margin:14px 0}.tr b{font-size:21px;display:block}
.b{display:block;width:100%;text-align:center;border:0;border-radius:10px;padding:14px;font:inherit;font-weight:650;text-decoration:none;margin-top:10px;cursor:pointer}.mp{background:#0077b6;color:#fff}.wa{background:#12813f;color:#fff}
.li{list-style:none;padding:0;margin:18px 0 0;font-size:15px}.li li{padding:9px 0;border-top:1px solid #ececf2}table{border-collapse:collapse;width:100%;background:#fff;border-radius:10px;overflow:hidden}td,th{border-bottom:1px solid #ececf2;padding:9px 12px;text-align:left;font-size:15px;vertical-align:top}th{width:38%;font-weight:600}pre{white-space:pre-wrap;font:inherit;background:#fff;border-radius:10px;padding:16px;margin:0}
.rel{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}.rel a{background:#fff;border-radius:10px;padding:10px;text-decoration:none;font-size:14px}.rel img{width:100%;aspect-ratio:1;object-fit:contain}.rel span{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin:6px 0}.rel b{font-size:16px}
@media(max-width:820px){.pv{grid-template-columns:minmax(0,1fr);padding:14px;gap:16px}.rel{grid-template-columns:repeat(2,minmax(0,1fr))}h1{font-size:21px}.top form{order:3;flex-basis:100%}}"""
JS = """document.querySelectorAll('.th button').forEach(function(b){b.onclick=function(){document.querySelector('.big').src=b.firstChild.src;document.querySelectorAll('.th button').forEach(function(x){x.classList.toggle('on',x===b)})}});
var m=document.querySelector('[data-mp]');if(m)m.onclick=function(){var t=m.textContent;m.disabled=true;m.textContent='Abriendo Mercado Pago…';fetch('/api/pago',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:m.dataset.mp,qty:1})}).then(function(r){return r.json()}).then(function(d){if(!d.url)throw 0;location.href=d.url}).catch(function(){m.disabled=false;m.textContent=t;location.href='/#'+m.dataset.mp})}"""
# --- Google: descripción con los datos técnicos que ya están cargados, y color ---
NOMBRE_COLOR = {'black': 'Negro', 'netgro': 'Negro', 'plata': 'Plateado'}
COLORES = r'negr[oa]|blanc[oa]|gris|azul|roj[oa]|verde|platead[oa]|dorad[oa]|amarill[oa]|beige|rosa'
UTILES = ['Modelo', 'Color', 'Color principal', 'Tipos de parlante', 'Tipos de filtros del parlante', 'Potencia de salida (RMS)', 'Potencia de salida', 'Potencia', 'Impedancia',
          'Diámetro', 'Cantidad de canales', 'Respuesta en frecuencia', 'Conectores de entrada', 'Conectores de salida', 'Conector de entrada', 'Conector de salida', 'Tipo de conector',
          'Tipos de micrófono', 'Patrones polares', 'Tipos de conexiones', 'Colores de la luz', 'Cantidad de luces LED', 'Modos de control', 'Ángulo de apertura del haz de luz',
          'Con bluetooth', 'Largo del cable', 'Material', 'Peso máximo soportado', 'Altura máxima', 'Ancho', 'Largo', 'Altura', 'Profundidad', 'Peso']
def color_google(x, at):
    c = (at.get('Color principal') or at.get('Color') or '').strip()
    c = NOMBRE_COLOR.get(c.lower(), c)
    if not re.fullmatch(rf'(?:{COLORES})(?: (?:claro|oscuro))?', c, re.I):
        m = re.search(rf'(?:color\s+({COLORES})\b|\b({COLORES})\s*$)', x['nombre'].strip(), re.I); c = (m[1] or m[2]) if m else ''  # solo si el título lo dice claro
    c = re.sub(r'^(negr|blanc|roj|platead|dorad|amarill)a', r'\1o', c, flags=re.I)
    return c[:1].upper() + c[1:].lower()
def desc_google(x, desc, at, color):
    # sin datos de contacto ni textos de venta: Google los penaliza en la descripción
    d = re.sub(r'✔[^\n]*', ' ', desc); d = re.sub(r'\s+', ' ', d).strip() or x['nombre'].strip() + '.'
    datos = []
    for k in UTILES:
        v = at.get(k, '').strip()
        n = re.match(r'[\d.]+', v)
        if not v or v.lower() in ('no', 'na', 'n/a') or re.match(r'0(\D|$)', v) or k.startswith('Color') and not k.startswith('Colores'): continue
        if k == 'Respuesta en frecuencia' and not re.search(r'\d.*[-a–].*\d', v): continue
        if k.startswith('Potencia') and n and float(n[0].rstrip('.')) > 6000: continue  # datos mal cargados en ML
        datos.append(f'{k}: {v}')
    if color: datos.insert(0, 'Color: ' + color)
    return (d[:4000] + (' Ficha técnica: ' + '. '.join(datos) + '.' if datos else ''))[:4900]
usados, urls, gfeed = set(), [], []
for x in cat:
    if not x.get('nombre') or x['sku'] in ocultos: continue
    s = slug(x['nombre'])
    if s in usados: s = s + '-' + x['sku'].lower()
    usados.add(s)
    p = int(float(x.get('precio') or 0)); stock = x.get('stock', 'Sí') != 'No'
    pa = int(float(x.get('precio_anterior') or 0)); pa = pa if pa > p > 0 else 0
    pt = int(float(x.get('precio_transferencia') or 0)); pt = pt if 0 < pt < p else round(p * .9)
    imgs = [u for u in re.split(r'[\s,]+', x.get('imagenes', '')) if u.startswith('http')][:6]
    desc = (x.get('descripcion') or '').strip()
    corta = re.sub(r'\s+', ' ', desc)[:155] or f"{x['nombre']} en TecnoShow Mendoza. Garantía 30 días, envíos a todo el país, cuotas."
    attrs = [a.split(':', 1) for a in (x.get('caracteristicas') or '').split(' | ') if ':' in a]
    ld = {"@context": "https://schema.org", "@type": "Product", "name": x['nombre'], "image": imgs, "description": corta,
          "sku": SKUV.get(x['sku'], x['sku']), "offers": {"@type": "Offer", "priceCurrency": "ARS", "price": p, "url": f"{SITE}/p/{s}/",
          "availability": "https://schema.org/" + ("InStock" if stock else "OutOfStock"), "seller": {"@type": "Organization", "name": "TecnoShow"}}}
    usado = x.get('condicion') == 'Usado'
    ld['offers']['itemCondition'] = 'https://schema.org/' + ('UsedCondition' if usado else 'NewCondition')
    if x.get('marca'): ld['brand'] = {"@type": "Brand", "name": x['marca']}
    rel = relacionados(x)
    msg = urllib.request.quote(f"Hola TecnoShow! Quería consultar por: {x['nombre']} (Cód. {SKUV.get(x['sku']) or x['sku']})")
    page = f"""<!doctype html><html lang="es-AR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(x['nombre'])} | TecnoShow Mendoza</title><meta name="description" content="{E(corta)}">
<link rel="canonical" href="{SITE}/p/{s}/"><meta property="og:title" content="{E(x['nombre'])}"><meta property="og:image" content="{E(imgs[0] if imgs else SITE + '/logo.png')}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
<link rel="icon" href="/logo.png"><style>{CSS}</style>
<script defer src="/_vercel/insights/script.js"></script></head><body>
<header class="top"><div><a href="/"><img src="/logo.png" alt="TecnoShow, inicio"></a><form action="/" role="search"><input name="q" placeholder="Buscar productos, marcas y más" aria-label="Buscar productos"><button>Buscar</button></form></div></header>
<nav class="nav" aria-label="Categorías"><div>{NAV}</div></nav><main>
<p class="mig"><a href="/">Inicio</a> › <a href="/?c={slug(x.get('categoria') or '')}">{E(x.get('categoria') or 'Productos')}</a></p>
<div class="pv"><div>{f'<img class="big" src="{E(imgs[0])}" alt="{E(x["nombre"])}">' if imgs else ''}
{'<div class="th">' + ''.join(f'<button{" class=on" if i == 0 else ""} aria-label="Foto {i + 1}"><img src="{E(u)}" alt=""></button>' for i, u in enumerate(imgs)) + '</div>' if len(imgs) > 1 else ''}</div>
<div><h1>{E(x['nombre'])}</h1><span class="tag{' us' if usado else ''}">{'Producto usado' if usado else 'Nuevo'}</span><span class="tag">Garantía 30 días</span>
{f'<p class="pr">{"<s class=ant>" + precio(pa) + "</s> " if pa else ""}{precio(p)}</p><p class="cu">Con tarjeta o Mercado Pago, en cuotas</p><p class="tr"><b>{precio(pt)}</b>{round((1 - pt / p) * 100)}% OFF pagando por transferencia</p>' if p and stock else '<p><b>Sin stock por ahora.</b> Escribinos y te avisamos cuando reingresa.</p>'}
{f'<button class="b mp" data-mp="{x["sku"]}">Pagar con Mercado Pago</button>' if p and stock else ''}<a class="b wa" href="https://wa.me/{WA}?text={msg}">{'Comprar por WhatsApp' if p and stock else 'Consultar por WhatsApp'}</a>
<ul class="li"><li>Envíos a todo el país: Correo Argentino, OCA, Vía Cargo o el que necesites</li><li>Todos los medios de pago y cuotas</li><li>Retiro en Salta 1577, Ciudad de Mendoza</li></ul></div></div>
{('<h2>Características</h2><table>' + ''.join(f'<tr><th>{E(k.strip())}</th><td>{E(v.strip())}</td></tr>' for k, v in attrs) + '</table>') if attrs else ''}
{f'<h2>Descripción</h2><pre>{E(desc)}</pre>' if desc else ''}
{'<h2>También te puede interesar</h2><div class="rel">' + ''.join(f'<a href="/p/{SLUG[y["sku"]]}/"><img src="{E(re.split(r"[ ,]+", y["imagenes"].strip())[0])}" alt="" loading="lazy"><span>{E(y["nombre"])}</span><b>{precio(float(y["precio"]))}</b></a>' for y in rel) + '</div>' if rel else ''}
<script>{JS}</script>
</main><footer style="max-width:1120px;margin:24px auto;padding:16px;font-size:14px;color:#555;border-top:1px solid #ddd"><b>TecnoShow</b> · Salta 1577, Ciudad de Mendoza, Argentina · Lunes a viernes de 10 a 16 hs · Tel. y WhatsApp 261 418 9999 · tecnoshow@hotmail.com.ar<br><a href="/nosotros/">Quiénes somos</a> · <a href="/envios/">Envíos</a> · <a href="/devoluciones/">Cambios, devoluciones y garantía</a> · <a href="/medios-de-pago/">Medios de pago</a> · <a href="/terminos/">Términos y condiciones</a> · <a href="/privacidad/">Privacidad</a> · <a href="https://www.google.com/maps/search/?api=1&amp;query=Tecnoshow%20Salta%201577%20Mendoza&amp;query_place_id=ChIJR26k8CEJfpYRD_7q823Gb1I">Opiniones de clientes en Google</a></footer></body></html>"""
    os.makedirs(os.path.join(OUT, s), exist_ok=True); open(os.path.join(OUT, s, 'index.html'), 'w', encoding='utf-8').write(page)
    urls.append(f"{SITE}/p/{s}/")
    if p and stock and imgs:
        at = {k.strip(): v.strip() for k, v in attrs}; col = color_google(x, at)
        gfeed.append([x['sku'], x['nombre'].strip()[:150], desc_google(x, desc, at, col), 'in_stock', 'used' if usado else 'new',
                      f'{(pa or p):.2f} ARS', f'{SITE}/p/{s}/', (CDN + x['sku'] + '.jpg') if x['sku'] in FIMG else imgs[0].replace('-F.webp', '-F.jpg'),
                      ','.join(u.replace('-F.webp', '-F.jpg') for u in imgs[1:6]), (x.get('marca') or 'TecnoShow').strip()[:70],
                      x.get('categoria', ''), 'no', f'{p:.2f} ARS' if pa else '', col])
try: exec(open(os.path.join(D, 'paginas_uso.py'), encoding='utf-8').read())  # páginas por uso; suma sus direcciones al sitemap
except Exception as e: print('páginas por uso: error', repr(e))
with open(os.path.join(PUB, 'sitemap.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    f.write(f'  <url><loc>{SITE}/</loc><changefreq>daily</changefreq><priority>1.0</priority></url>\n')
    f.write(f'  <url><loc>{SITE}/devoluciones/</loc></url>\n')
    for u in ('nosotros','envios','medios-de-pago','terminos','privacidad'): f.write(f'  <url><loc>{SITE}/{u}/</loc></url>\n')
    f.writelines(f'  <url><loc>{u}</loc></url>\n' for u in urls)
    f.write('</urlset>\n')
import csv
with open(os.path.join(PUB, 'google-merchant.tsv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['id', 'title', 'description', 'availability', 'condition', 'price', 'link', 'image_link',
                'additional_image_link', 'brand', 'product_type', 'identifier_exists', 'sale_price', 'color'])
    w.writerows(gfeed)
print(len(urls), 'páginas de producto,', len(gfeed), 'en google-merchant.tsv')
