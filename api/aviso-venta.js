// Avisos de venta por Telegram.
// Mercado Pago llama a esta URL cuando hay un pago u orden; si está aprobado, manda un mensaje al Telegram de TecnoShow.
// Variables en Vercel: MP_ACCESS_TOKEN, TELEGRAM_TOKEN (del bot de @BotFather), TELEGRAM_CHAT (id del chat), ADMIN_CLAVE.
const tg = (texto, chat) => fetch('https://api.telegram.org/bot' + process.env.TELEGRAM_TOKEN + '/sendMessage', {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ chat_id: chat || process.env.TELEGRAM_CHAT, text: texto, parse_mode: 'HTML', disable_web_page_preview: true }) });
const mp = path => fetch('https://api.mercadopago.com' + path, { headers: { Authorization: 'Bearer ' + process.env.MP_ACCESS_TOKEN } }).then(r => r.ok ? r.json() : null);
const $ = n => '$ ' + Math.round(+n || 0).toLocaleString('es-AR');
const esc = s => String(s || '').replace(/[<>&]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;' }[c]));

export default async function handler(req, res) {
  const q = req.query || {};
  // Configuración: /api/aviso-venta?clave=...&setup=1 muestra el id del chat; &test=1 manda un mensaje de prueba
  if (req.method === 'GET') {
    if (!q.clave || q.clave !== process.env.ADMIN_CLAVE) return res.status(200).json({ ok: true });
    if (!process.env.TELEGRAM_TOKEN) return res.json({ error: 'Falta TELEGRAM_TOKEN en Vercel' });
    if (q.setup) {
      const u = await fetch('https://api.telegram.org/bot' + process.env.TELEGRAM_TOKEN + '/getUpdates').then(r => r.json());
      const chats = [...new Map((u.result || []).map(x => (x.message || x.my_chat_member || {}).chat).filter(Boolean).map(c => [c.id, c.first_name || c.title])).entries()];
      return res.json({ chats, ayuda: 'Mandale cualquier mensaje al bot y recargá esta página' });
    }
    if (q.test) { const r = await tg('✅ <b>TecnoShow</b>: los avisos de venta funcionan. Acá te van a llegar las compras de la web.', q.chat); return res.json({ enviado: r.ok }); }
    return res.json({ ok: true });
  }
  // Aviso de Mercado Pago
  try {
    const b = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
    const tipo = b.type || b.topic || q.type || q.topic; const id = (b.data && b.data.id) || q['data.id'] || q.id;
    if (!id || !process.env.TELEGRAM_TOKEN || !process.env.TELEGRAM_CHAT) return res.status(200).send('ok');
    let msg = null;
    if (/payment/.test(tipo)) {
      const p = await mp('/v1/payments/' + id);
      if (p && p.status === 'approved') {
        const items = ((p.additional_info || {}).items || []).map(i => '• ' + (i.quantity || 1) + ' x ' + esc(i.title) + ' — ' + $(i.unit_price)).join('\n');
        const quien = [p.payer && p.payer.first_name, p.payer && p.payer.last_name].filter(Boolean).join(' ') || (p.payer && p.payer.email) || '';
        msg = `🛒 <b>¡Venta en la web!</b>\n${items || esc(p.description)}\n\n💰 <b>${$(p.transaction_amount)}</b> · ${esc(p.payment_type_id || '')}${p.installments > 1 ? ' en ' + p.installments + ' cuotas' : ''}\n👤 ${esc(quien)}${p.payer && p.payer.email ? ' · ' + esc(p.payer.email) : ''}\n🧾 Pago ${p.id} · ${esc(p.external_reference || '')}`;
      }
    } else if (/order/.test(tipo)) {
      const o = await mp('/v1/orders/' + id);
      if (o && /processed|approved|paid/.test(o.status + ' ' + (o.status_detail || ''))) {
        const items = (o.items || []).map(i => '• ' + (i.quantity || 1) + ' x ' + esc(i.title) + ' — ' + $(i.unit_price)).join('\n');
        msg = `🛒 <b>¡Venta en la web!</b>\n${items}\n\n💰 <b>${$(o.total_amount)}</b>\n🧾 Orden ${o.id} · ${esc(o.external_reference || '')}`;
      }
    }
    if (msg) await tg(msg);
  } catch (e) { console.error(e); }
  res.status(200).send('ok');
}
