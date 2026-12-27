// Local preview: copy of the public pages + the new academy, with TEST users. Never deploy this file.
import http from 'node:http'; import { readFile } from 'node:fs/promises'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { createAcademy } from './lib/academy.mjs'; import { memoryStore } from './lib/memory-store.mjs';
const ROOT = path.dirname(fileURLToPath(import.meta.url)), TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.mp4': 'video/mp4', '.vtt': 'text/vtt', '.zip': 'application/zip', '.md': 'text/markdown', '.csv': 'text/csv' };
export const USERS = { free: { userId: 'test-free', tiers: ['free'] }, pro: { userId: 'test-pro', tiers: ['free', 'pro'] }, pack: { userId: 'test-pack', tiers: ['free', 'pack'] }, pack2: { userId: 'test-pack2', tiers: ['free', 'pack'] }, admin: { userId: 'test-admin', tiers: ['free', 'pack'] } };
const priv = (d) => async (n) => readFile(path.join(ROOT, 'private', d, n)).catch(() => null);
export function makeServer(store = memoryStore()) {
  const academy = createAcademy({ store, admins: ['test-admin'], session: async (r) => USERS[/(?:^|; )test-user=(\w+)/.exec(r.headers.get('cookie') || '')?.[1]] || null, content: async (n) => { const b = await priv('content')(n + '.json'); return b && JSON.parse(b); }, files: async (n) => { const b = await priv('downloads')(n); return b && { body: b, type: 'application/zip' }; } });
  return http.createServer(async (q, s) => {
    const url = new URL(q.url, `http://${q.headers.host}`), send = (c, h, b) => { s.writeHead(c, h); s.end(b); };
    if (url.pathname.startsWith('/api/academy')) { const chunks = []; for await (const c of q) chunks.push(c); const r = await academy(new Request(url, { method: q.method, headers: q.headers, body: ['GET', 'HEAD'].includes(q.method) ? undefined : Buffer.concat(chunks) })); return send(r.status, Object.fromEntries(r.headers), Buffer.from(await r.arrayBuffer())); }
    if (url.pathname === '/test-login') return send(303, { 'Set-Cookie': `test-user=${/^\w*$/.test(url.searchParams.get('as') || '') ? url.searchParams.get('as') : ''}; Path=/; HttpOnly; SameSite=Lax`, Location: '/academy' }, '');
    const u = USERS[/test-user=(\w+)/.exec(q.headers.cookie || '')?.[1]];
    if (url.pathname === '/api/status') return send(u ? 200 : 401, { 'Content-Type': 'application/json' }, JSON.stringify(u ? { signedIn: true, tier: u.tiers.at(-1) } : { signedIn: false }));
    const name = url.pathname === '/' ? 'home.html' : decodeURIComponent(url.pathname.slice(1)), dir = path.join(ROOT, 'public'); let f = path.normalize(path.join(dir, name)); if (!f.startsWith(dir + path.sep)) return send(404, {}, 'Not found');
    for (const p of [f, f + '.html']) { const b = await readFile(p).catch(() => null); if (b) return send(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }, b); }
    send(404, { 'Content-Type': 'text/plain' }, 'Not found');
  });
}
if (process.argv[1] === fileURLToPath(import.meta.url)) makeServer().listen(8080, '127.0.0.1', () => console.log('http://127.0.0.1:8080/test-login?as=pack   (users: free pro pack pack2 admin)'));
