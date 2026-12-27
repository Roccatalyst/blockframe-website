'use strict';
// The page shows only what the server sends. Locks here are labels; the real check is in lib/academy.mjs.
const SECTIONS = [['home', 'Dashboard'], ['start', 'Getting started'], ['academy', 'Production academy'], ['workflow', 'Complete workflow'], ['skills', 'Claude skill library'], ['prompts', 'Prompt library'], ['assets', 'Asset library'], ['cases', 'Video case studies'], ['checklists', 'Production checklists'], ['updates', 'Workflow updates'], ['help', 'Troubleshooting'], ['projects', 'My projects'], ['account', 'Account and billing']];
const FLOW = [['Idea', 'm04'], ['Script', 'm05'], ['Storyboard', 'm06'], ['Route', 'm01'], ['Voices', 'm09'], ['Build', 'skill-bf-render-kit'], ['Render and edit', 'm10'], ['Review', 'm11'], ['Publish', 'm12'], ['Learn', 'm12']];
const $ = (s) => document.querySelector(s), view = $('#view'); let index, done = new Set(); history.scrollRestoration = 'manual';
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids.filter((k) => k != null)); return e; };
async function api(path, method = 'GET', data) {
  if (window.BF_PREVIEW) return window.BF_PREVIEW(path, method, data);
  const r = await fetch('/api/academy/' + path, { method, cache: 'no-store', headers: data ? { 'Content-Type': 'application/json' } : {}, body: data && JSON.stringify(data) }), j = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(Error(j.error || 'The service is not available.'), { status: r.status, signIn: j.signIn }); return j;
}
const of = (g) => index.items.filter((i) => i.group === g), item = (id) => index.items.find((i) => i.id === id);
function list(items, ticks) {
  return el('ul', { className: 'steps' }, ...items.map((i) => el('li', { className: done.has(i.id) ? 'done' : '' }, el('a', { href: '#' + i.id }, el('span', { className: 'tick', ariaHidden: 'true', textContent: ticks && done.has(i.id) ? '✓' : '' }), el('div', {}, el('b', { textContent: i.title }), el('span', { textContent: i.summary })), el('span', { className: 'tag' + (i.locked ? ' lock' : ''), textContent: i.locked ? 'Production Pack' : done.has(i.id) ? 'Done' : '' })))));
}
const head = (t, p) => [el('h1', { textContent: t }), p && el('p', { textContent: p })];
const locked = () => index.access !== 'full' && el('div', { className: 'panel' }, el('h2', { textContent: 'You are looking at the preview' }), el('p', { textContent: 'Set-up is open to everyone who signs in. The other modules, skills and downloads belong to the Production Pack.' }), el('a', { className: 'button', href: 'plans.html', textContent: 'See plans' }));
function home() {
  const mods = of('academy'), n = mods.filter((m) => done.has(m.id)).length, next = mods.find((m) => !done.has(m.id));
  view.replaceChildren(...head('Your production studio', 'From an empty folder to a finished film, one step at a time.'), el('div', { className: 'next' }, el('div', {}, el('span', { className: 'eyebrow', textContent: next ? 'Your next step' : 'All modules done' }), el('h2', { textContent: next ? next.title : 'Make the next film' }), el('p', { textContent: next ? next.summary : 'Say to Claude: "Create a new Roblox video."' }), Object.assign(el('div', { className: 'bar' }), { innerHTML: `<i style="width:${n / mods.length * 100}%"></i>` }), el('span', { className: 'tag', textContent: `${n} of ${mods.length} modules done` })), el('a', { className: 'button', href: '#' + (next ? next.id : 'projects'), textContent: next ? (n ? 'Continue' : 'Start') : 'My projects' })), locked() || '', el('h2', { textContent: 'The production line' }), flow(), el('h2', { textContent: 'Modules' }), list(mods, true));
}
const flow = () => el('ol', { className: 'flow' }, ...FLOW.map(([t, id]) => el('li', {}, el('a', { href: '#' + id, textContent: t }))));
async function doc(id) {
  const i = item(id); let d;
  try { d = await api('doc/' + id); } catch (e) { if (e.status !== 403) throw e; view.replaceChildren(...head(i.title, i.summary), locked() || el('p', { textContent: e.message })); return; }
  const body = Object.assign(el('article', { className: 'doc' }), { innerHTML: d.html });
  body.querySelectorAll('blockquote,pre').forEach((q) => { const text = q.innerText; if (q.tagName === 'PRE' && !/bash|language/.test(q.innerHTML)) return; const b = el('button', { type: 'button', className: 'secondary', textContent: 'Copy' }); b.onclick = async () => { try { await navigator.clipboard.writeText(text.trim()); b.textContent = 'Copied'; } catch { getSelection().selectAllChildren(q); b.textContent = 'Selected'; } setTimeout(() => { b.textContent = 'Copy'; }, 1600); }; q.tagName === 'PRE' ? q.after(b) : q.append(b); });
  const foot = el('div', { className: 'foot' });
  if (i.kind === 'module' || id === 'case-monster') {
    const b = el('button', { type: 'button', textContent: done.has(id) ? 'Done ✓' : 'Mark as done' }); b.setAttribute('aria-pressed', done.has(id));
    b.onclick = async () => { done.has(id) ? done.delete(id) : done.add(id); b.disabled = true; try { done = new Set((await api('progress', 'PUT', { done: [...done] })).done); b.textContent = done.has(id) ? 'Done ✓' : 'Mark as done'; b.setAttribute('aria-pressed', done.has(id)); } catch (e) { b.textContent = 'Not saved, try again'; } b.disabled = false; }; foot.append(b);
    const m = of('academy'), k = m.findIndex((q) => q.id === id); if (k >= 0 && m[k + 1]) foot.append(el('a', { className: 'button secondary', href: '#' + m[k + 1].id, textContent: 'Next: ' + m[k + 1].title }));
  }
  if (i.kind === 'skill') foot.append(download({ file: i.title + '.zip', title: 'Download ' + i.title + '.zip' }));
  view.replaceChildren(...head(d.title, i.kind === 'module' ? '' : i.summary), body, foot);
}
const download = (d) => el('a', { className: 'button', href: '/api/academy/download/' + d.file, textContent: d.title || 'Download' });
async function assets() {
  view.replaceChildren(...head('Asset library', 'Everything here was made for customers: starter cast, starter monster, sounds made from maths, templates. Your films stand out when you replace the cast with your own.'));
  if (index.access !== 'full') return view.append(locked());
  const { downloads } = await api('downloads'), skills = downloads.filter((d) => /^(bf-|blockframe\.zip)/.test(d.file)), rest = downloads.filter((d) => !skills.includes(d));
  const rows = (l) => el('div', { className: 'rows' }, ...l.map((d) => el('div', { className: 'row' }, el('div', {}, el('h3', { textContent: d.title }), el('p', { textContent: `${d.text} ${d.mb < .1 ? 'Under 0.1' : d.mb} MB` })), download({ file: d.file, title: 'Download' }))));
  view.append(rows(rest), el('h2', { textContent: 'Skills one by one' }), rows(skills));
}
const STAGES = ['Idea', 'Script', 'Storyboard', 'Route', 'Voices', 'Build', 'Render', 'Review', 'Publish', 'Learn'];
async function projects(open) {
  view.replaceChildren(...head('My projects', 'One entry for each film. Only you can see them.')); if (index.access !== 'full') return view.append(locked());
  const { projects: P } = await api('projects'), p = open && P.find((q) => q.id === open);
  if (p) {
    const f = (id, label, tag, v) => [el('label', { htmlFor: id, textContent: label }), el(tag, { id, value: v || '' })], msg = el('span', { className: 'tag', role: 'status' }), stage = el('div', { className: 'stage' }, ...STAGES.map((s, i) => { const b = el('button', { type: 'button', textContent: s }); b.setAttribute('aria-pressed', i <= p.stage); b.onclick = () => { p.stage = i; [...stage.children].forEach((c, k) => c.setAttribute('aria-pressed', k <= i)); }; return b; })), save = el('button', { type: 'button', textContent: 'Save' }), del = el('button', { type: 'button', className: 'secondary', textContent: 'Delete' });
    save.onclick = async () => { try { await api('projects/' + p.id, 'PUT', { title: $('#p-title').value, rule: $('#p-rule').value, notes: $('#p-notes').value, stage: p.stage }); msg.textContent = 'Saved.'; } catch (e) { msg.textContent = e.message; } };
    del.onclick = async () => { if (del.dataset.sure) { await api('projects/' + p.id, 'DELETE'); location.hash = 'projects'; } else { del.dataset.sure = 1; del.textContent = 'Really delete?'; } };
    return view.append(el('div', { className: 'panel' }, ...f('p-title', 'Film title', 'input', p.title), ...f('p-rule', 'The rule in one sentence', 'input', p.rule), el('h3', { textContent: 'How far is it?' }), stage, ...f('p-notes', 'Notes: clues, shots to fix, numbers', 'textarea', p.notes), el('div', { className: 'foot' }, save, del, el('a', { className: 'button secondary', href: '#projects', textContent: 'All projects' }), msg)));
  }
  const add = el('button', { type: 'button', textContent: 'New film' }); add.onclick = async () => { const id = 'film-' + Date.now().toString(36); await api('projects/' + id, 'PUT', { title: 'Untitled film', stage: 0 }); location.hash = 'project-' + id; };
  view.append(el('div', { className: 'foot' }, add), P.length ? el('div', { className: 'rows' }, ...P.sort((a, b) => b.at.localeCompare(a.at)).map((q) => el('div', { className: 'row' }, el('div', {}, el('h3', { textContent: q.title }), el('p', { textContent: `${STAGES[q.stage]}${q.rule ? ' · ' + q.rule : ''}` })), el('a', { className: 'button secondary', href: '#project-' + q.id, textContent: 'Open' })))) : el('p', { textContent: 'No films yet. Start one when you have picked an idea.' }));
}
function account() { view.replaceChildren(...head('Account and billing', 'Sign-in and payments stay where they were.'), el('div', { className: 'panel' }, el('p', { textContent: index.access === 'full' ? 'You have the Production Pack.' : 'You have the free preview.' }), el('div', { className: 'actions' }, el('a', { className: 'button', href: 'account.html', textContent: 'Open account and billing' }), el('a', { className: 'button secondary', href: 'plans.html', textContent: 'Plans' })))); }
const INTRO = { skills: 'Install the first two, then the rest. Claude opens the right one by itself.', prompts: 'For use without skills, or when you want to see how a step works.', checklists: 'Print them or paste them into your film folder.', cases: 'Real films, real numbers, and what we do not know.', updates: 'New versions appear here after review.' };
async function route() {
  const h = location.hash.slice(1) || 'home', i = item(h), sec = i ? (i.id === 'start' ? 'start' : i.group) : h.startsWith('project') ? 'projects' : h; document.querySelectorAll('#side a').forEach((a) => a.hash === '#' + sec ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')); $('#section').value = sec;
  try {
    if (h === 'home' || !(i || SECTIONS.some(([s]) => s === h) || h.startsWith('project-'))) home(); else if (h === 'help') await doc('help'); else if (i) await doc(h); else if (h === 'assets') await assets(); else if (h === 'projects') await projects(); else if (h.startsWith('project-')) await projects(h.slice(8)); else if (h === 'account') account();
    else if (h === 'workflow') view.replaceChildren(...head('Complete production workflow', 'Ten steps with a gate after each. Click a step to open its lesson.'), flow(), await workflow()); else view.replaceChildren(...head(SECTIONS.find(([s]) => s === h)[1], INTRO[h]), locked() || '', list(of(h), h === 'academy'));
    document.title = view.querySelector('h1').textContent + ' · BlockFrame Studio'; scrollTo(0, 0);
  } catch (e) { problem(e); }
}
async function workflow() { try { return Object.assign(el('article', { className: 'doc' }), { innerHTML: (await api('doc/skill-blockframe')).html }); } catch { return locked(); } }
function problem(e) { view.replaceChildren(...head(e.status === 401 ? 'Please sign in' : 'Something went wrong', e.message), e.signIn ? el('a', { className: 'button', href: e.signIn, target: '_top', textContent: 'Sign in with ChatGPT' }) : el('button', { type: 'button', textContent: 'Try again', onclick: () => location.reload() })); }
(async () => {
  const all = SECTIONS.map(([id, t]) => [id, t]); $('#side').append(...all.map(([id, t]) => el('li', {}, el('a', { href: '#' + id, textContent: t })))); $('#section').append(...all.map(([id, t]) => el('option', { value: id, textContent: t }))); $('#section').onchange = (e) => { location.hash = e.target.value; };
  try { index = await api('index'); done = new Set((await api('progress')).done); addEventListener('hashchange', route); await route(); } catch (e) { problem(e); }
})();
