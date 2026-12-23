# Paso 3: junta la verificación (v/res*.json) y escribe scripts/precios/precios.csv. Uso: python3 scripts/precios_final.py <carpeta con in/scan.json y v/>
import json,statistics,csv,sys,datetime,collections
S=sys.argv[1]
cat={x['sku']:x for x in json.load(open('public/catalogo-ml.json'))}
items={it['sku']:it for it in json.load(open(f'{S}/v/items.json'))}
ver={}
for k in range(1,6): ver.update(json.load(open(f'{S}/v/res{k}.json')))
scan=json.load(open(f'{S}/in/scan.json')); mio=scan['mio']
import os
exm=json.load(open(f'{S}/v/excluir_modelo.json')) if os.path.exists(f'{S}/v/excluir_modelo.json') else {}
hoy=datetime.date.today().strftime('%d/%m/%Y'); filas=[]; det=[]
for sku in scan['res']:
    if sku not in cat: continue
    x=cat[sku]; p=int(float(mio.get(sku,[x['precio']])[0] or x['precio'])); mc=mio.get(sku,[0,''])[1]
    it=items.get(sku); ok=[]; dud=[]
    if it:
        v=ver.get(sku,{'si':[],'dudoso':[]})
        for c in it['cands']:
            if c['id'] in exm.get(sku,[]): continue
            if c['mismo_catalogo'] or c['i'] in v.get('si',[]): ok.append(c)
            elif c['i'] in v.get('dudoso',[]): dud.append(c)
    ok.sort(key=lambda c:c['p']); pr=[c['p'] for c in ok]
    base=[x['nombre'],p]
    if not pr:
        filas.append(base+['','','Sin iguales en ML','',0,x['link']]+['']*10+[hoy]); continue
    ref=round(statistics.median(pr)); dif=p/ref-1; n=len(pr)
    est='Muy alto' if dif>0.15 else 'Muy barato' if dif<-0.15 else 'Bien'
    conf='Alta' if n>=3 else 'Media' if n==2 else 'Baja'
    cq=collections.Counter(c['cq'] or '0' for c in ok).most_common(1)[0][0]
    comp=[]
    for c in ok[:5]: comp+= [c['p'],'https://articulo.mercadolibre.com.ar/MLA-'+c['id'][3:]]
    filas.append(base+[ref,round(dif*100),est,conf,n,x['link']]+(comp+['']*10)[:10]+[hoy])
    det.append(dict(sku=sku,nombre=x['nombre'],precio=p,ref=ref,dif=round(dif*100),est=est,n=n,conf=conf,min=min(pr),mis_cuotas=mc,cuotas_ellos=cq,
       ok=[(c['p'],c['t'],c['s'],c['id']) for c in ok]))
orden={'Muy barato':0,'Muy alto':1,'Bien':2}
filas.sort(key=lambda f:(orden.get(f[4],3),{'Alta':0,'Media':1,'Baja':2,'':3}[f[5]],-abs(f[3] or 0)))
with open('scripts/precios/precios.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['Producto','Mi precio','Referencia ML','Diferencia %','Estado','Confianza','Vendedores comparados','Mi publicación']+sum([[f'Precio {k}',f'Link {k}'] for k in range(1,6)],[])+['Actualizado']); w.writerows(filas)
json.dump(det,open(f'{S}/detalle.json','w'),ensure_ascii=False)
c=collections.Counter((f[4],f[5]) for f in filas); print(len(filas)); [print(k,v) for k,v in sorted(c.items())]
