// BlockFrame Academy: every rule about who may see what lives here, on the server.
// Web-standard Request/Response only, so it runs in Next/vinext route handlers, Cloudflare Workers and Node.
//
// createAcademy({ session, store, content, files, admins, unlocks, origin })
//   session(request)  -> { userId, email, tiers: ['free'|'pro'|'plus'|'pack'] } or null. MUST read the site's own verified login and paid status.
//   store             -> { get(key), put(key, value), delete(key), list(prefix) }  any key-value store or a thin wrapper around the site's database
//   content(name)     -> parsed JSON of a private content file, or null
//   files(name)       -> { body, type } of a private download, or null
//   admins            -> user ids allowed to see admin routes
//   unlocks           -> tiers that open paid content. The owner decides. Default: only the separate pack.
const ID = /^[a-z0-9][a-z0-9-]{0,63}$/, MAX_BODY = 64 * 1024, MAX_PROJECTS = 50;
const HEAD = { 'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff', Vary: 'Cookie' };
const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { ...HEAD, 'Content-Type': 'application/json; charset=utf-8' } });
const fail = (status, error) => json({ error }, status);
const text = (v, max) => typeof v === 'string' ? v.slice(0, max) : '';

export function createAcademy({ session, store, content, files, admins = [], unlocks = ['pack'], origin }) {
  const paid = (u) => u.tiers.some((t) => unlocks.includes(t));
  const mine = (u, kind, id = '') => `academy:${encodeURIComponent(u.userId)}:${kind}:${id}`;   // the key always comes from the session, never from the request
  async function body(request) {
    const raw = await request.text();
    if (raw.length > MAX_BODY) return null;
    try { const v = JSON.parse(raw); return v && typeof v === 'object' && !Array.isArray(v) ? v : null; } catch { return null; }
  }
  return async function handle(request) {
    const url = new URL(request.url), path = url.pathname.replace(/^\/api\/academy\/?/, ''), [area, id, extra] = path.split('/'), method = request.method;
    if (extra !== undefined) return fail(404, 'Not found');
    const u = await session(request);
    if (!u || !u.userId) return json({ error: 'Please sign in.', signIn: '/signin-with-chatgpt?return_to=%2Facademy' }, 401);
    if (!['GET', 'HEAD'].includes(method) && request.headers.get('Origin') !== (origin || url.origin)) return fail(403, 'Invalid origin');

    if (area === 'index' && method === 'GET') {
      const index = await content('index');
      return json({ version: index.version, access: paid(u) ? 'full' : 'preview', items: index.items.map(({ id, title, group, summary, free, kind }) => ({ id, title, group, summary, kind, locked: !free && !paid(u) })) });
    }
    if (area === 'doc' && method === 'GET') {
      if (!ID.test(id || '')) return fail(404, 'Not found');
      const item = (await content('index')).items.find((i) => i.id === id);
      if (!item) return fail(404, 'Not found');
      if (!item.free && !paid(u)) return fail(403, 'This part belongs to the paid Production Pack.');
      return json(await content(`doc-${id}`));
    }
    if (area === 'download' && method === 'GET') {
      if (!paid(u)) return fail(403, 'Downloads belong to the paid Production Pack.');
      const item = (await content('index')).downloads.find((d) => d.file === id);                      // only listed names, so no path can escape
      const f = item && await files(item.file);
      if (!f) return fail(404, 'Not found');
      await store.put(mine(u, 'download', `${Date.now()}`), { file: item.file, at: new Date().toISOString() });
      return new Response(f.body, { headers: { ...HEAD, 'Content-Type': f.type, 'Content-Disposition': `attachment; filename="${item.file}"` } });
    }
    if (area === 'downloads' && method === 'GET') return paid(u) ? json({ downloads: (await content('index')).downloads }) : fail(403, 'Downloads belong to the paid Production Pack.');
    if (area === 'progress') {
      if (method === 'GET') return json(await store.get(mine(u, 'progress')) || { done: [] });
      if (method === 'PUT') {
        const b = await body(request); if (!b || !Array.isArray(b.done)) return fail(400, 'Invalid data');
        const known = new Set((await content('index')).items.map((i) => i.id)), v = { done: [...new Set(b.done)].filter((d) => known.has(d)), at: new Date().toISOString() };
        await store.put(mine(u, 'progress'), v); return json(v);
      }
    }
    if (area === 'projects') {
      if (!paid(u)) return fail(403, 'Projects belong to the paid Production Pack.');
      if (!id && method === 'GET') return json({ projects: await store.list(mine(u, 'project')) });
      if (!ID.test(id || '')) return fail(404, 'Not found');
      const key = mine(u, 'project', id);
      if (method === 'GET') { const p = await store.get(key); return p ? json(p) : fail(404, 'Not found'); }
      if (method === 'PUT') {
        const b = await body(request); if (!b) return fail(400, 'Invalid data');
        if (!await store.get(key) && (await store.list(mine(u, 'project'))).length >= MAX_PROJECTS) return fail(409, `You can keep ${MAX_PROJECTS} projects.`);
        const p = { id, title: text(b.title, 120) || 'Untitled film', stage: Number.isInteger(b.stage) && b.stage >= 0 && b.stage <= 9 ? b.stage : 0, rule: text(b.rule, 300), notes: text(b.notes, 20000), at: new Date().toISOString() };
        await store.put(key, p); return json(p);
      }
      if (method === 'DELETE') { await store.delete(key); return json({ ok: true }); }
    }
    if (area === 'admin') {
      if (!admins.includes(u.userId)) return fail(404, 'Not found');                                     // do not even say that it exists
      if (id === 'release' && method === 'GET') return json((await content('index')).release);
    }
    return fail(area && ['index', 'doc', 'download', 'downloads', 'progress', 'projects'].includes(area) ? 405 : 404, 'Not allowed');
  };
}
