// Comparador de precios. Pegar en javascript_tool con una pestaña en listado.mercadolibre.com.ar.
// Corre en segundo plano y guarda en window.__P = {hechos,total,captcha,fin,res:{sku:[0,[precios asc],[ids],[titulos],[fotos]]}}.
// Mismo producto: si mi publicación es de catálogo (/p/MLA..) solo acepta el mismo product_id;
// si no, exige marca + todos los números/modelo del título y 75% de palabras. Misma condición (nuevo/usado)
// y no mezcla unidades con packs/pares/kits. Guarda los 12 más baratos (precio, id, título, foto, vendedor, product_id, cuotas sin interés) y en __P.mio mi precio en vivo.
// Consultar: ({h:__P.hechos,t:__P.total,c:__P.captcha,f:__P.fin,n:Object.keys(__P.res).length})
// Bajar: descargar JSON.stringify({res:__P.res,mio:__P.mio}) como archivo; luego precios_lotes.py -> verificar lotes -> precios_final.py
window.__P={hechos:0,total:0,captcha:false,fin:false,res:{},mio:{}};
(async()=>{
  const P=window.__P;
  const cat=(await fetch('https://raw.githubusercontent.com/vickyvelas/TecnoShow/main/public/catalogo-ml.json').then(r=>r.json())).map(x=>window.__L&&__L.m&&__L.m[x.sku]?{...x,precio:String(__L.m[x.sku])}:x);
  const mios=new Set(cat.map(x=>x.sku));
  const stop=new Set('nuevo nueva nuevos envio gratis oferta garantia original exhibido de del la el para con y en x a un una oficial profesional pro tecshow tecnoshow color negro negra'.split(' '));
  const norm=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
  const toks=s=>norm(s).split(/[^a-z0-9]+/).filter(t=>t&&!stop.has(t));
  // cantidad de unidades del título (pack 5, x2, 2un, par = 2); tiene que coincidir
  const cant=s=>{s=norm(s);let m=s.match(/\b(?:x|pack|pak|kit|combo|set|juego|paquete|caja|bolsa)\s?(?:de\s?|x\s?)?(\d{1,3})(?=\s?(?:u|un|uni|unid|unidades|unds?)?\b)/)||s.match(/\b(\d{1,3})\s?(?:u|un|uni|unid|unidades|unds?|piezas|pzs)\b/)||s.match(/^(\d{1,3})\s+(?!w\b|v\b|mts?\b|m\b|canales|ch\b)[a-z]/);
    if(m&&+m[1]>1)return +m[1];return /\b(par|pares)\b/.test(s)?2:1};
  // unidades de medida (110v, 1mt, 25mm, 600w): no son modelo, cuentan como palabras comunes
  const unidad=t=>/^\d+(?:[.,]\d+)?(?:v|vac|a|w|wts?|watts?|mm|cm|m|mt|mts|metros?|lt|lts?|l|kg|db|hz|khz|ch|u|un|unid|p|pulg|pulgadas|in|mah|gb|tb|k|x)$/.test(t);
  // palabras de tipo: si la otra publicación las tiene y la mía no, es otro producto (adaptador, repuesto, etc.)
  const tipo=new Set('plug adaptador repuesto reparo reparacion tapa funda soporte base control estuche bolso cubierta membrana diafragma bobina kit chasis esponja accesorio antipop'.split(' '));
  const items=cat.filter(x=>x.stock!=='No'&&+x.precio>0&&(!window.__SOLO||__SOLO.has(x.sku)));
  P.total=items.length;
  const parse=h=>{const u=h.replace(/\\\\\\"/g,'"').replace(/\\"/g,'"');
    return u.split('"metadata":{"id":"').slice(1).map(b=>{const g=re=>{const m=b.match(re);return m?m[1]:''};
      return {id:g(/^(MLA\d+)/),pid:g(/"product_id":"(MLA\d+)"/),t:g(/"type":"title","id":"title","title":\{"text":"([^"]*)"/),
        f:g(/"pictures":\[\{"id":"([^"]+)"/),p:+g(/"current_price":\{"value":([\d.]+)/),s:g(/"id":"seller","seller":\{"text":"([^"]*)"/),
        cq:g(/"installments":\{"text":"Mismo precio (\d+) cuotas/),usado:/"item_condition":\{"text":"(Usado|Reacondicionado)"/.test(b.slice(0,6000))}}).filter(x=>x.id&&x.t&&x.p)};
  const una=async x=>{
    const tod=[...new Set(toks(x.nombre))];const q=tod.slice(0,7);const p=+x.precio;
    const miPid=(x.link.match(/\/p\/(MLA\d+)/)||[])[1]||'';const miUsado=/usado/i.test(x.nombre);const miCant=cant(x.nombre);
    const marca=toks(x.marca||'')[0];
    // modelo: códigos con letras y números (x2222usb, dmc100, 021b) o números de 3+ cifras; los números chicos (12 canales) no
    const cod=tod.filter(t=>t.length>1&&!unidad(t)&&((/\d/.test(t)&&/[a-z]/.test(t))||/^\d{3,}$/.test(t)));
    // sin código de modelo: como antes, todos los números del título (90 grados, 110v, 1mt) tienen que estar
    const clave=cod.length?cod:tod.filter(t=>/\d/.test(t)&&t.length>1);const miTok=new Set(tod);
    const conMarca=marca&&miTok.has(marca);
    const buscar=async(qq,minHit)=>{
      const h=await fetch('https://listado.mercadolibre.com.ar/'+qq.join('-')+'_NoIndex_True').then(r=>r.text());
      if(/captcha|account-verification/.test(h.slice(0,5000))&&!h.includes('"metadata"')){P.captcha=true;return []}
      const seen=new Set();
      return parse(h).filter(r=>{if(r.id===x.sku)P.mio[x.sku]=[r.p,r.cq];if(mios.has(r.id)||/tecno ?show/i.test(r.s)||r.p===p||seen.has(r.id))return false;seen.add(r.id);
        if(r.usado!==miUsado||cant(r.t)!==miCant)return false;
        if(r.p<p*0.35||r.p>p*3)return false;
        if(miPid&&r.pid)return r.pid===miPid;
        const tl=toks(r.t);const tt=new Set(tl);for(let k=0;k+1<tl.length;k++)tt.add(tl[k]+tl[k+1]);
        if([...tt].some(t=>tipo.has(t)&&!miTok.has(t)))return false;
        if(conMarca&&!tt.has(marca))return false;
        if(!clave.every(t=>tt.has(t)))return false;
        const hit=q.filter(t=>tt.has(t)).length/q.length;
        // con modelo exacto alcanza con menos palabras en común
        return hit>=(cod.length?Math.min(minHit,0.5):minHit)})};
    let ok=await buscar(q,0.75);
    // segunda búsqueda más corta (marca + modelo) si la primera trajo pocos
    if(ok.length<2&&!P.captcha){const corta=[...new Set([marca,...q.slice(0,2),...clave].filter(Boolean))].slice(0,5);
      if(corta.join()!==q.join()){const ids=new Set(ok.map(r=>r.id));ok=ok.concat((await buscar(corta,0.6)).filter(r=>!ids.has(r.id)))}}
    ok=ok.sort((a,b)=>a.p-b.p).slice(0,12);
    P.res[x.sku]=[0,ok.map(r=>r.p),ok.map(r=>r.id),ok.map(r=>r.t),ok.map(r=>r.f),ok.map(r=>r.s),ok.map(r=>r.pid),ok.map(r=>r.cq)];
  };
  let i=0;const worker=async()=>{while(i<items.length&&!P.captcha){const x=items[i++];
    try{await una(x)}catch(e){}P.hechos++;await new Promise(r=>setTimeout(r,400))}};
  await Promise.all([worker(),worker(),worker()]);P.fin=true;
})();
'iniciado'
