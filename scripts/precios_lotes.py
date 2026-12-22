"""Paso 1: arma los lotes para verificar a mano qué candidatos son el MISMO producto.
Uso: python3 preparar.py scan.json catalogo.json outdir
scan.json = {"res":{sku:[0,precios,ids,titulos,fotos,vendedores,pids,cuotas]}, "mio":{sku:[precio,cuotas]}}
"""
import json, sys, re, statistics, os
scan = json.load(open(sys.argv[1])); cat = {x['sku']: x for x in json.load(open(sys.argv[2]))}
out = sys.argv[3]; os.makedirs(out, exist_ok=True)
res, mio = scan['res'], scan.get('mio', {})
fotoid = lambda u: (re.search(r'(\d+-ML[A-Z]\d+_\d+)', u or '') or [None, None])[1]
misfotos = {}
for s, x in cat.items():
    for u in (x.get('imagenes') or '').split(','):
        f = fotoid(u)
        if f: misfotos[f] = s
items, auto, propias = [], {}, 0
for sku, v in res.items():
    if sku not in cat: continue
    x = cat[sku]; p = int(float(mio.get(sku, [x['precio']])[0] or x['precio']))
    mipid = (re.search(r'/p/(MLA\d+)', x['link']) or [None, None])[1]
    cands = []
    for i in range(len(v[2])):
        c = dict(i=i, p=v[1][i], id=v[2][i], t=v[3][i].replace('\\u002F', '/'), s=re.sub(r'\s*\{.*?\}', '', (v[5][i] if len(v) > 5 else '') or ''),
                 pid=(v[6][i] if len(v) > 6 else ''), cq=(v[7][i] if len(v) > 7 else ''))
        c['mismo_catalogo'] = bool(mipid and c['pid'] == mipid)
        cands.append(c)
    if not cands: continue
    items.append(dict(sku=sku, nombre=x['nombre'], marca=x.get('marca', ''), precio=p, catalogo=bool(mipid), cands=cands))
# lotes para verificar: todos los candidatos que no son del mismo producto de catálogo
lote = []
for it in items:
    dud = [c for c in it['cands'] if not c['mismo_catalogo']]
    if dud: lote.append(dict(sku=it['sku'], mio=it['nombre'], marca=it['marca'], precio=it['precio'],
                             cands=[[c['i'], c['p'], c['t']] for c in dud]))
json.dump(items, open(f'{out}/items.json', 'w'), ensure_ascii=False)
n = 5; k = (len(lote) + n - 1) // n
for j in range(n):
    with open(f'{out}/lote{j+1}.txt', 'w') as fh:
        for it in lote[j*k:(j+1)*k]:
            fh.write(f"\n## {it['sku']} | MIO: {it['mio']} | marca: {it['marca']} | ${it['precio']:,}\n")
            for i, p, t in it['cands']: fh.write(f"  {i}: ${p:,.0f} | {t}\n")
print(len(items), 'productos con candidatos;', len(lote), 'a verificar;', sum(len(x['cands']) for x in lote), 'candidatos;', propias, 'descartados por foto propia')
