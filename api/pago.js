// Crea el pago con Mercado Pago (Checkout Pro). El precio sale SIEMPRE del catálogo del servidor, nunca del navegador.
// Necesita la variable de entorno MP_ACCESS_TOKEN en Vercel (la carga Victoria).
export default async function handler(req, res) {
  const token = process.env.MP_ACCESS_TOKEN;
  if (req.method === 'GET') return res.status(200).json({ ok: !!token });
  if (req.method !== 'POST') return res.status(405).json({ error: 'método' });
  if (!token) return res.status(503).json({ error: 'pagos no configurados' });
  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
    const id = String(body.id || '').trim();
    const qty = Math.max(1, Math.min(5, parseInt(body.qty, 10) || 1));
    const site = 'https://' + (req.headers['x-forwarded-host'] || req.headers.host || 'tecnoshow.com.ar');
    const cat = await fetch(site + '/catalogo-ml.json').then(r => r.json());
    const p = cat.find(x => x.sku === id);
    const precio = p ? Math.round(parseFloat(String(p.precio).replace(/[^\d.]/g, '')) || 0) : 0;
    if (!p || p.stock !== 'Sí' || !precio) return res.status(400).json({ error: 'producto no disponible' });
    const foto = (p.imagenes || '').split(',')[0].trim().replace('-F.webp', '-F.jpg');
    const pref = {
      items: [{ id: p.sku, title: p.nombre.slice(0, 250), quantity: qty, unit_price: precio, currency_id: 'ARS', picture_url: foto || undefined }],
      back_urls: { success: site + '/?pago=ok', failure: site + '/?pago=error', pending: site + '/?pago=pendiente' },
      auto_return: 'approved',
      statement_descriptor: 'TECNOSHOW',
      external_reference: p.sku + '-' + Date.now(),
    };
    const r = await fetch('https://api.mercadopago.com/checkout/preferences', {
      method: 'POST', headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' }, body: JSON.stringify(pref),
    });
    const d = await r.json();
    if (!r.ok || !d.init_point) return res.status(502).json({ error: 'mercado pago', detalle: d.message || r.status });
    return res.status(200).json({ url: d.init_point });
  } catch (e) {
    return res.status(500).json({ error: 'interno' });
  }
}
