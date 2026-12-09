// Aviso de venta: Mercado Pago llama acá cuando hay un pago (webhook). Si el pago está APROBADO,
// le manda a Victoria un mensaje de Telegram y un mail (Resend) con el producto y los datos del comprador.
// Variables de entorno en Vercel:
//   MP_ACCESS_TOKEN  (ya está, la usa api/pago.js)
//   TELEGRAM_BOT_TOKEN  código del bot (lo da @BotFather)
//   TELEGRAM_CHAT_ID    chat de Victoria con el bot (sale de api.telegram.org/bot<TOKEN>/getUpdates después de mandarle /start)
//   RESEND_API_KEY   clave de Resend (resend.com)
//   AVISO_MAIL       mail que recibe el aviso (el mismo con el que se creó la cuenta de Resend)
// Prueba: abrir /api/aviso-pago?prueba=<TELEGRAM_CHAT_ID> manda un aviso de ejemplo.
const fmt = n => '$' + Math.round(Number(n) || 0).toLocaleString('es-AR');

async function telegram(texto) {
  const tok = process.env.TELEGRAM_BOT_TOKEN, chat = process.env.TELEGRAM_CHAT_ID;
  if (!tok || !chat) return 'telegram sin configurar';
  const r = await fetch('https://api.telegram.org/bot' + tok + '/sendMessage', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text: texto, disable_web_page_preview: true }),
  }).catch(() => null);
  return r && r.ok ? 'telegram ok' : 'telegram error';
}

async function mail(asunto, texto) {
  const key = process.env.RESEND_API_KEY, to = process.env.AVISO_MAIL;
  if (!key || !to) return 'mail sin configurar';
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST', headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' },
    body: JSON.stringify({ from: 'TecnoShow <onboarding@resend.dev>', to: [to], subject: asunto, text: texto }),
  }).catch(() => null);
  return r && r.ok ? 'mail ok' : 'mail error';
}

async function avisar(v) {
  const lineas = [
    '🛒 VENTA EN LA PÁGINA (tecnoshow.com.ar)',
    '',
    'Producto: ' + v.producto + (v.cantidad > 1 ? ' x' + v.cantidad : ''),
    'Código: ' + (v.sku || '-'),
    'Total cobrado: ' + fmt(v.total),
    '',
    'Comprador: ' + (v.nombre || '-'),
    'Mail: ' + (v.email || '-'),
    'Teléfono: ' + (v.tel || '-'),
    'DNI/CUIT: ' + (v.doc || '-'),
    '',
    'Pago de Mercado Pago N° ' + v.id,
    'Ojo: descontá el stock en Mercado Libre y escribile para coordinar envío o retiro.',
  ];
  const texto = lineas.join('\n');
  return [await telegram(texto), await mail('🛒 Venta en la página: ' + v.producto, texto)];
}

// Trae el pago desde la API de Mercado Pago (no se confía en lo que llega en el aviso).
async function leerPago(id, token) {
  const r = await fetch('https://api.mercadopago.com/v1/payments/' + encodeURIComponent(id), { headers: { Authorization: 'Bearer ' + token } });
  if (!r.ok) return null;
  const p = await r.json();
  if (p.status !== 'approved') return null;
  const it = (p.additional_info && p.additional_info.items && p.additional_info.items[0]) || {};
  const ph = (p.payer && p.payer.phone) || (p.additional_info && p.additional_info.payer && p.additional_info.payer.phone) || {};
  const pa = p.additional_info && p.additional_info.payer || {};
  const ref = String(p.external_reference || '');
  return {
    id: p.id, producto: it.title || p.description || 'Producto', cantidad: +it.quantity || 1,
    sku: it.id || ref.replace(/-\d+$/, ''), total: p.transaction_amount,
    nombre: [pa.first_name || (p.payer && p.payer.first_name), pa.last_name || (p.payer && p.payer.last_name)].filter(Boolean).join(' '),
    email: p.payer && p.payer.email, tel: [ph.area_code, ph.number].filter(Boolean).join(' '),
    doc: p.payer && p.payer.identification && p.payer.identification.number,
  };
}

export default async function handler(req, res) {
  const q = req.query || {};
  if (q.prueba) {
    if (!process.env.TELEGRAM_CHAT_ID || q.prueba !== process.env.TELEGRAM_CHAT_ID) return res.status(403).json({ error: 'clave' });
    const r = await avisar({ id: 'PRUEBA', producto: 'Producto de prueba', cantidad: 1, sku: 'PRUEBA', total: 1000, nombre: 'Cliente de prueba' });
    return res.status(200).json({ prueba: r });
  }
  const token = process.env.MP_ACCESS_TOKEN;
  if (!token) return res.status(200).json({ ok: false });
  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
    const tipo = String(body.type || q.type || q.topic || '');
    const id = String((body.data && body.data.id) || q['data.id'] || q.id || '');
    if (!id) return res.status(200).json({ ok: true });
    // Solo eventos de pagos (cubre los pagos hechos con Orders y con Preferencias; así no llega el aviso dos veces)
    const v = tipo === 'payment' ? await leerPago(id, token) : null;
    if (!v) return res.status(200).json({ ok: true, aviso: false });
    const r = await avisar(v);
    return res.status(200).json({ ok: true, aviso: r });
  } catch (e) {
    return res.status(200).json({ ok: false });
  }
}
