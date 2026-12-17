// Crea el pago con Mercado Pago (Checkout Pro). El precio sale SIEMPRE del catálogo del servidor, nunca del navegador.
// Necesita la variable de entorno MP_ACCESS_TOKEN en Vercel (la carga Victoria).
export default async function handler(req, res) {
  const token = process.env.MP_ACCESS_TOKEN;
  if (req.method === 'GET') return res.status(200).json({ ok: !!token });
  if (req.method !== 'POST') return res.status(405).json({ error: 'método' });
  if (!token) return res.status(503).json({ error: 'pagos no configurados' });
  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
    // Acepta un producto {id, qty} o un carrito {items:[{id, qty}]}
    const pedido = (Array.isArray(body.items) && body.items.length ? body.items : [{ id: body.id, qty: body.qty }]).slice(0, 20);
    const site = 'https://www.tecnoshow.com.ar'; // fijo: el catálogo y los precios siempre salen de la web oficial
    const cat = await fetch(site + '/catalogo-ml.json').then(r => r.json());
    const lineas = [];
    for (const it of pedido) {
      const id = String(it.id || '').trim(); const qty = Math.max(1, Math.min(10, parseInt(it.qty, 10) || 1));
      const p = cat.find(x => x.sku === id);
      const precio = p ? Math.round(parseFloat(String(p.precio).replace(/[^\d.]/g, '')) || 0) : 0;
      if (!p || p.stock !== 'Sí' || !precio) return res.status(400).json({ error: 'producto no disponible', id });
      lineas.push({ p, qty, precio, foto: (p.imagenes || '').split(',')[0].trim().replace('-F.webp', '-F.jpg') });
    }
    const ref = (lineas.length > 1 ? 'CARRITO' : lineas[0].p.sku) + '-' + Date.now();
    const total = lineas.reduce((t, l) => t + l.precio * l.qty, 0).toFixed(2);
    const desc = lineas.length > 1 ? 'Compra TecnoShow (' + lineas.length + ' productos)' : lineas[0].p.nombre.slice(0, 150);
    const headers = { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' };
    // 1) API de Orders (la recomendada por Mercado Pago)
    const order = {
      type: 'online', processing_mode: 'manual', total_amount: total, external_reference: ref,
      description: desc,
      config: { statement_descriptor: 'TECNOSHOW', online: {
        success_url: site + '/?pago=ok', failure_url: site + '/?pago=error', pending_url: site + '/?pago=pendiente', auto_return: 'approved' } },
      items: lineas.map(l => ({ external_code: l.p.sku, title: l.p.nombre.slice(0, 250), quantity: l.qty, unit_price: l.precio.toFixed(2), picture_url: l.foto || undefined })),
    };
    let r = await fetch('https://api.mercadopago.com/v1/orders', { method: 'POST', headers: { ...headers, 'X-Idempotency-Key': ref }, body: JSON.stringify(order) });
    let d = await r.json().catch(() => ({}));
    const urlOrder = d.checkout_url || d.init_point || (d.config && d.config.online && (d.config.online.checkout_url || d.config.online.init_point));
    if (r.ok && urlOrder) return res.status(200).json({ url: urlOrder });
    // 2) Si falla, API de Preferencias (clásica)
    const pref = {
      items: lineas.map(l => ({ id: l.p.sku, title: l.p.nombre.slice(0, 250), quantity: l.qty, unit_price: l.precio, currency_id: 'ARS', picture_url: l.foto || undefined })),
      back_urls: { success: site + '/?pago=ok', failure: site + '/?pago=error', pending: site + '/?pago=pendiente' },
      auto_return: 'approved', statement_descriptor: 'TECNOSHOW', external_reference: ref, notification_url: site + '/api/aviso-venta',
    };
    r = await fetch('https://api.mercadopago.com/checkout/preferences', { method: 'POST', headers, body: JSON.stringify(pref) });
    d = await r.json().catch(() => ({}));
    if (!r.ok || !d.init_point) return res.status(502).json({ error: 'mercado pago', detalle: d.message || r.status });
    return res.status(200).json({ url: d.init_point });
  } catch (e) {
    return res.status(500).json({ error: 'interno' });
  }
}
