"""One-file preview of the member area with sample data. For the owner only."""
import base64, glob, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); r = lambda p: open(os.path.join(H, p), encoding='utf-8').read(); u = lambda p, t: f'data:{t};base64,' + base64.b64encode(open(os.path.join(H, p), 'rb').read()).decode()
css = '\n'.join(r('public/' + f) for f in ('workspace.css', 'accessibility.css', 'academy.css')).replace("url('media/roblox-town.webp')", 'var(--town)'); docs = {os.path.basename(f)[4:-5]: json.load(open(f)) for f in glob.glob(H + '/private/content/doc-*.json')}; index = json.loads(r('private/content/index.json'))
body = re.search(r'<body>(.*)</body>', r('public/academy.html'), re.S)[1].replace('media/channel-art.webp', u('public/media/channel-art.webp', 'image/webp')); body = re.sub(r'<nav>.*?</nav>', lambda m: re.sub(r'href="[^"]+"', 'href="#home"', m[0]), body, flags=re.S)
data = json.dumps(dict(index=index, docs=docs)).replace('</', '<\\/')
open(os.path.join(H, 'preview.html'), 'w').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BlockFrame academy preview</title><meta name="claude:search" content="Preview of the BlockFrame Studio member area: a dark purple online course dashboard for making blocky story Shorts, with 12 modules, a skill library, prompts, checklists, a case study and a project tracker. A switch shows it as a paying customer or as a free visitor."><style>:root{{--town:url({u("public/media/roblox-town.webp", "image/webp")})}}
{css}
.demo{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;background:#71ec96;color:#10231a;padding:8px 22px;font-weight:650}}.demo button{{padding:6px 12px;font-size:14px;background:#10231a;border-color:#10231a;color:#fff}}.demo button[aria-pressed=true]{{background:#fff;color:#10231a;box-shadow:none;border-color:#10231a}}</style></head>
<body><div class="demo">Preview, not live. Show it as: <button type="button" data-as="full">Pack customer</button><button type="button" data-as="preview">Free visitor</button><span id="demo-note" role="status"></span></div>{body}
<script type="application/json" id="bf-data">{data}</script><script>
{{ const D = JSON.parse(document.getElementById('bf-data').textContent), S = {{ done: ['m01'], projects: {{ 'film-demo': {{ id: 'film-demo', title: 'Sample: Stairs count you', rule: 'In this town, stairs count you.', stage: 2, notes: 'Clue 1: the last step squeaks a number.', at: '2026-12-27' }} }}, as: 'full' }}, no = (status, m) => {{ throw Object.assign(Error(m), {{ status }}); }}, note = document.getElementById('demo-note');
window.BF_PREVIEW = async (path, method, data) => {{ const [a, id] = path.split('/'), full = S.as === 'full';
  if (a === 'index') return {{ version: D.index.version, access: S.as, items: D.index.items.map((i) => ({{ ...i, locked: !i.free && !full }})) }};
  if (a === 'doc') return full || D.index.items.find((i) => i.id === id).free ? D.docs[id] : no(403, 'Paid part');
  if (a === 'downloads') return {{ downloads: D.index.downloads }}; if (a === 'progress') {{ if (data) S.done = data.done; return {{ done: S.done }}; }}
  if (a === 'projects') {{ if (!id) return {{ projects: Object.values(S.projects) }}; if (method === 'DELETE') delete S.projects[id]; else S.projects[id] = {{ id, notes: '', rule: '', ...data, at: new Date().toISOString() }}; return S.projects[id] || {{}}; }} }};
const sync = () => document.querySelectorAll('[data-as]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.as === S.as)); sync();
document.querySelectorAll('[data-as]').forEach((b) => b.addEventListener('click', async () => {{ S.as = b.dataset.as; sync(); index = await api('index'); route(); }}));
document.addEventListener('click', (e) => {{ const a = e.target.closest('a'); if (a && !a.getAttribute('href').startsWith('#')) {{ e.preventDefault(); note.textContent = /download/.test(a.href) ? 'Downloads work on the test server, not in this preview.' : 'This link leads to a page of the real site.'; }} }}); }}
</script><script>{r("public/accessibility.js").replace("'use strict';", "", 1)}</script><script>{r("public/academy.js").replace("'use strict';", "", 1)}</script></body></html>'''); print(os.path.getsize(os.path.join(H, 'preview.html')) // 1024, 'KB')
