"""Genera notas (blog) en public/notas/<slug>/ con productos con stock relacionados y las suma al sitemap.
Corre en prebuild, después de paginas_producto.py."""
import json, os, re, html, unicodedata
D = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.join(D, '..', 'public'); SITE = 'https://www.tecnoshow.com.ar'
E = html.escape
cat = [x for x in json.load(open(os.path.join(PUB, 'catalogo-ml.json'))) if x.get('stock') == 'Sí' and float(x.get('precio') or 0) > 0]
def slug(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', t)).strip('-')[:70].rstrip('-') or 'producto'
# mismo criterio de slugs que paginas_producto.py
usados, SL = set(), {}
for x in json.load(open(os.path.join(PUB, 'catalogo-ml.json'))):
    if not x.get('nombre'): continue
    s = slug(x['nombre']); s = s + '-' + x['sku'].lower() if s in usados else s; usados.add(s); SL[x['sku']] = s
def precio(n): return '$ ' + f'{int(float(n)):,}'.replace(',', '.')
def productos(rx, n=6, no=None):
    l = [x for x in cat if re.search(rx, x['nombre'], re.I) and not (no and re.search(no, x['nombre'], re.I))]
    l.sort(key=lambda x: -float(x.get('vendidos') or 0))
    out = ''
    for x in l[:n]:
        img = (x.get('imagenes') or '').split(',')[0].strip()
        out += f'<a class="pr" href="/p/{SL[x["sku"]]}/"><img src="{E(img)}" alt="{E(x["nombre"])}" loading="lazy"><span>{E(x["nombre"])}</span><b>{precio(x["precio"])}</b></a>'
    return f'<div class="prs">{out}</div>' if out else ''

NOTAS = [
 dict(slug='como-elegir-un-bafle-para-tu-evento', titulo='Cómo elegir un bafle para tu fiesta, salón o banda',
  desc='Pulgadas, potencia, activo o pasivo: qué mirar para elegir el bafle justo según el lugar y la cantidad de gente.',
  cuerpo=[('Activo o pasivo', 'Un bafle <b>activo</b> (potenciado) trae el amplificador adentro: lo enchufás, le conectás la consola y suena. Es lo más práctico para DJs, eventos y salones. Uno <b>pasivo</b> necesita una potencia aparte; conviene cuando armás un sistema más grande o ya tenés amplificación.'),
          ('Las pulgadas', 'El tamaño del parlante grave define cuánto bajo y cuánta presión da. <b>8"</b> va bien para reuniones chicas, monitoreo o voz. <b>10" y 12"</b> son el punto medio para salones y eventos de hasta 100 personas. <b>15"</b> es el clásico para fiestas y bandas: más bajo y más volumen. Si querés que el bajo se sienta en el pecho, sumá un <b>subwoofer de 15" o 18"</b>.'),
          ('La potencia', 'Mirá los watts <b>RMS</b> (los reales), no solo los de pico. Como referencia: para 50 personas alcanza un par de bafles de 300 a 500 W RMS; para 100 a 200 personas, un par de 15" de 500 W RMS o más, idealmente con sub.'),
          ('Bluetooth, USB y mezclador', 'Muchos bafles traen Bluetooth, reproductor USB y entradas para micrófono. Si es para animar eventos o karaoke te ahorran equipo; para bandas importa más que tengan buenas entradas XLR y salida para enlazar otro bafle.'),
          ('Nuestro consejo', 'Contanos para cuánta gente es, si es al aire libre o en un salón y qué vas a conectar, y te armamos el equipo justo por WhatsApp.')],
  prods=(r'\b(bafle|baffle|parlante|columna|line array)\b', r'soporte|tr[ií]pode|funda|cable|repuesto|driver|tweeter')),
 dict(slug='que-controladora-dj-comprar-para-empezar', titulo='Qué controladora comprar para empezar a pasar música',
  desc='Guía para elegir tu primera controladora DJ: canales, software, jog wheels y qué viene en la caja.',
  cuerpo=[('Dos canales alcanzan para empezar', 'Una controladora de <b>2 canales</b> te permite mezclar un tema con otro, que es la base de todo. Modelos como la Pioneer DDJ-FLX4 son el estándar para arrancar: compactas, se conectan por USB y funcionan con rekordbox y Serato.'),
          ('El software importa', 'Fijate con qué programa trabaja: <b>rekordbox</b> (Pioneer) es el que vas a encontrar en las cabinas de los boliches, así que aprender con él te facilita el salto a equipos profesionales. <b>Serato</b> y <b>Virtual DJ</b> también son muy usados.'),
          ('Jog wheels y pads', 'Los platos (jog wheels) grandes dan más control para scratch y ajustes finos. Los pads sirven para hot cues, loops y samples: con 8 por canal tenés de sobra para empezar.'),
          ('Lo que no te puede faltar', 'Unos <b>auriculares cerrados</b> para escuchar el próximo tema y un par de <b>monitores o bafles</b>. Si vas a tocar en fiestas, sumá un bafle potenciado.'),
          ('¿Querés pasar a algo más pro?', 'Si ya pasás música, una controladora de 4 canales o un sistema todo en uno (tipo XDJ) te da pantallas y salidas profesionales. Escribinos y te asesoramos según lo que quieras hacer.')],
  prods=(r'\b(ddj|controlador|controladora|xdj|mixer|consola dj)\b', r'funda|cable|soporte')),
 dict(slug='kit-de-luces-para-fiestas', titulo='Kit de luces para fiestas: qué necesitás para que se vea profesional',
  desc='Cabezales móviles, tachos LED, láser y humo: cómo armar la iluminación de tu fiesta o evento paso a paso.',
  cuerpo=[('Empezá por el ambiente: tachos y barras LED', 'Los <b>tachos par LED</b> y las barras pintan paredes y escenario con color. Son la base de cualquier evento: con 4 a 8 ya transformás un salón.'),
          ('Movimiento: cabezales móviles', 'Los <b>cabezales beam</b> tiran haces finos y potentes que se mueven al ritmo de la música; los <b>wash</b> bañan de color y los <b>spot</b> proyectan gobos. Un par de cabezales cambia por completo la pista.'),
          ('Efectos: láser y efectos LED', 'Un <b>láser RGB</b> o un efecto LED tipo derby suma mucho por poca plata, sobre todo en salones chicos.'),
          ('Sin humo no se ven los haces', 'Una <b>máquina de humo</b> o hazer hace visibles los rayos de los cabezales y del láser. Es la diferencia entre "luces" y "show".'),
          ('Control', 'La mayoría funciona en modo audio (sigue la música) o automático. Si querés programar escenas, sumá una <b>consola DMX</b>. Escribinos y te armamos un kit según el tamaño del lugar.')],
  prods=(r'\b(cabezal|tacho|par led|l[aá]ser|beam|spot|barra led|m[aá]quina de humo)\b', r'l[aá]mpara de repuesto|repuesto|cable')),
]
CSS = 'body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:820px;margin:0 auto;padding:20px 18px 60px;color:#121028;line-height:1.65}h1{font-size:28px;line-height:1.2}h2{font-size:20px;margin-top:28px}a{color:#0b5fd1}.top img{height:34px}.prs{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;margin:18px 0}.pr{display:flex;flex-direction:column;gap:6px;border:1px solid #e6e5ef;border-radius:10px;padding:10px;text-decoration:none;color:#121028;font-size:13px}.pr img{width:100%;aspect-ratio:1;object-fit:contain}.pr b{font-size:15px}.wa{display:inline-block;background:#25d366;color:#fff;padding:12px 18px;border-radius:10px;text-decoration:none;font-weight:700;margin-top:10px}.lst a{display:block;padding:14px 0;border-bottom:1px solid #e6e5ef;text-decoration:none}.lst small{display:block;color:#6a6880}'
def pagina(titulo, desc, url, cuerpo):
    return f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(titulo)} | TecnoShow Mendoza</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{E(titulo)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{SITE}/logo.png">
<style>{CSS}</style><script defer src="/_vercel/insights/script.js"></script></head><body><div class="top"><a href="/"><img src="/logo.png" alt="TecnoShow"></a></div>{cuerpo}
<p style="margin-top:30px"><a href="/notas/">Más notas</a> · <a href="/">Ir a la tienda</a></p></body></html>'''
os.makedirs(os.path.join(PUB, 'notas'), exist_ok=True); urls = []
WA = 'https://wa.me/5492614189999?text='
for n in NOTAS:
    url = f'{SITE}/notas/{n["slug"]}/'; urls.append(url)
    body = f'<h1>{E(n["titulo"])}</h1><p>{E(n["desc"])}</p>' + ''.join(f'<h2>{E(h)}</h2><p>{t}</p>' for h, t in n['cuerpo'])
    body += '<h2>Algunos equipos que tenemos en stock</h2>' + productos(n["prods"][0], 6, n["prods"][1])
    body += f'<a class="wa" href="{WA}{html.escape("Hola TecnoShow! Leí la nota " + n["titulo"] + " y quiero asesoramiento")}">Pedí asesoramiento por WhatsApp</a>'
    os.makedirs(os.path.join(PUB, 'notas', n['slug']), exist_ok=True)
    open(os.path.join(PUB, 'notas', n['slug'], 'index.html'), 'w').write(pagina(n['titulo'], n['desc'], url, body))
idx = '<h1>Notas y guías de TecnoShow</h1><p>Consejos para elegir sonido, iluminación y equipos de DJ.</p><div class="lst">' + ''.join(
    f'<a href="/notas/{n["slug"]}/"><b>{E(n["titulo"])}</b><small>{E(n["desc"])}</small></a>' for n in NOTAS) + '</div>'
open(os.path.join(PUB, 'notas', 'index.html'), 'w').write(pagina('Notas y guías', 'Guías para elegir sonido, iluminación y equipos de DJ.', f'{SITE}/notas/', idx))
sm = os.path.join(PUB, 'sitemap.xml'); s = open(sm).read()
add = ''.join(f'  <url><loc>{u}</loc></url>\n' for u in [f'{SITE}/notas/'] + urls if u not in s)
open(sm, 'w').write(s.replace('</urlset>', add + '</urlset>'))
print(len(NOTAS), 'notas')
