// Editor de productos (/masteredit). Guarda los cambios en public/overrides.json y las fotos en public/fotos/
// haciendo commits en GitHub; Vercel republica la web sola (1-2 min).
// Variables de entorno en Vercel: ADMIN_CLAVE (la clave del editor) y GITHUB_TOKEN (token con permiso de escritura al repo).
import { timingSafeEqual } from 'crypto';
const REPO = 'vickyvelas/TecnoShow';
const gh = (path, opt = {}) => fetch('https://api.github.com/repos/' + REPO + '/contents/' + path, {
  ...opt, headers: { Authorization: 'Bearer ' + process.env.GITHUB_TOKEN, Accept: 'application/vnd.github+json', 'User-Agent': 'tecnoshow-admin', ...(opt.headers || {}) } });
async function leer(path) {
  const r = await gh(path + '?ref=main'); if (r.status === 404) return { sha: null, txt: null };
  const d = await r.json(); return { sha: d.sha, txt: Buffer.from(d.content, 'base64').toString('utf8') };
}
async function escribir(path, base64, sha, msg) {
  const r = await gh(path, { method: 'PUT', body: JSON.stringify({ message: msg, content: base64, sha: sha || undefined, branch: 'main' }) });
  if (!r.ok) throw new Error('GitHub ' + r.status + ' ' + (await r.text()).slice(0, 200));
}
export const config = { api: { bodyParser: { sizeLimit: '4mb' } } };
export default async function handler(req, res) {
  const clave = process.env.ADMIN_CLAVE;
  if (!clave || !process.env.GITHUB_TOKEN) return res.status(503).json({ error: 'Falta configurar ADMIN_CLAVE o GITHUB_TOKEN en Vercel' });
  const dada = String(req.headers['x-clave'] || '');
  const ok = dada.length === clave.length && timingSafeEqual(Buffer.from(dada), Buffer.from(clave));
  if (!ok) { await new Promise(r => setTimeout(r, 1500)); return res.status(401).json({ error: 'Clave incorrecta' }); }
  if (req.method === 'GET') return res.status(200).json({ ok: true });
  try {
    const b = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
    if (b.accion === 'overrides') { const f = await leer('public/overrides.json'); return res.json(JSON.parse(f.txt || '{}')); }
    if (b.accion === 'foto') {
      const sku = String(b.sku || 'x').replace(/[^A-Za-z0-9-]/g, '');
      const nombre = 'public/fotos/' + sku + '-' + Date.now() + '.jpg';
      const data = String(b.base64 || '').replace(/^data:image\/\w+;base64,/, '');
      if (data.length < 100) return res.status(400).json({ error: 'foto vacía' });
      await escribir(nombre, data, null, 'Foto nueva para ' + sku + ' (masteredit)');
      return res.json({ url: 'https://www.tecnoshow.com.ar/' + nombre.replace('public/', '') });
    }
    if (b.accion === 'guardar') {
      const sku = String(b.sku || ''); if (!sku) return res.status(400).json({ error: 'sin producto' });
      const f = await leer('public/overrides.json'); const ov = JSON.parse(f.txt || '{}');
      if (b.borrar) delete ov[sku]; else ov[sku] = { ...(ov[sku] || {}), ...b.cambios, editado: new Date().toISOString() };
      await escribir('public/overrides.json', Buffer.from(JSON.stringify(ov, null, 1)).toString('base64'), f.sha, 'Cambios en ' + sku + ' (masteredit)');
      return res.json({ ok: true });
    }
    res.status(400).json({ error: 'acción desconocida' });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
}
