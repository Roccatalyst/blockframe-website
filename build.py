"""Builds the private content and downloads from the customer pack.   python3 build.py [pack folder]
private/content/*.json   lessons as JSON, served only through lib/academy.mjs
private/downloads/*.zip  files for paying customers
public/academy.*         the page itself; holds no paid text"""
import base64, io, json, os, re, shutil, sys, zipfile, markdown
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'pack-source')); OUT = os.path.join(HERE, 'private'); shutil.rmtree(OUT, ignore_errors=True); C = os.path.join(OUT, 'content'); D = os.path.join(OUT, 'downloads'); os.makedirs(C); os.makedirs(D)
rd = lambda p: open(os.path.join(PACK, p), encoding='utf-8').read(); V = json.loads(rd('VERSION.json')); items = []
def img(base):
    def f(m):
        im = Image.open(os.path.join(PACK, base, m[2])).convert('RGB'); w = 1100 if im.width > 1000 else 270; im = im.resize((w, im.height * w // im.width), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'WEBP', quality=78)
        return f'<figure class="{"wide" if w > 300 else "still"}"><img alt="{m[1]}" src="data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}"><figcaption>{m[1]}</figcaption></figure>'
    return f
def lists(md):   # a list needs an empty line before it, also inside a quote
    o, code = [], False
    for l in md.split('\n'):
        q = re.match(r'(> ?)?', l)[0]; t = l[len(q):]; code ^= t.startswith('```'); p = o[-1][len(re.match(r'(> ?)?', o[-1])[0]):] if o else ''; li = r'\s*([-*]|\d+\.) '
        if not code and re.match(li, t) and p.strip() and not re.match(li, p) and not p.startswith(' '): o.append(q.rstrip())
        o.append(l)
    return '\n'.join(o)
def html(md, base=''):
    md = lists(md)
    md = re.sub(r'(?m)^(#+ .+)$', r'\n\1\n', md); md = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', img(base), md)
    h = markdown.markdown(md, extensions=['tables', 'fenced_code', 'sane_lists', 'nl2br']); h = re.sub(r'((?:<p>)?(?:<figure class="still">.*?</figure>\s*)+(?:</p>)?)', lambda m: '<div class="stills">' + re.sub(r'</?p>', '', m[1]) + '</div>', h, flags=re.S); h = re.sub(r'<li>\[ \] ?', '<li class="todo">', h)
    return h.replace('<table>', '<div class="tw"><table>').replace('</table>', '</table></div>')
def add(id, group, md, kind='page', free=False, base='', title=None, summary=None):
    t = title or re.search(r'(?m)^# (.+)$', md)[1]; body = re.sub(r'(?m)^# .+\n', '', md, count=1); s = summary or (re.search(r'\*\*You finish with:\*\* (.+)', body) or [0, ''])[1]
    s = re.sub(r'\*', '', s); s = s[:1].upper() + s[1:]; items.append(dict(id=id, title=t, group=group, summary=s, free=free, kind=kind)); json.dump(dict(id=id, title=t, group=group, html=html(body, base)), open(os.path.join(C, f'doc-{id}.json'), 'w'))
fm = lambda s: (re.search(r'(?m)^name: "?([^"\n]+)', s)[1], re.search(r'(?m)^description: "?(.+?)"?$', s)[1], s.split('---', 2)[2].strip())
add('start', 'start', rd('START-HERE.md'), free=True, title='Getting started', summary='Your first day and your first week.')
for f in sorted(os.listdir(os.path.join(PACK, 'guides'))):
    if f[0].isdigit(): add('m' + f[:2], 'academy', rd('guides/' + f), 'module', free=f.startswith('01'))
add('case-monster', 'cases', rd('case-study/monster-under-the-bed.md'), base='case-study', title='Monster Under the Bed', summary='31,526 views on a channel that usually gets about 1,300. Second by second, with facts and guesses kept apart.')
order = 'blockframe bf-render-kit bf-research bf-story bf-hook bf-retention bf-camera bf-animation bf-studio bf-blender bf-sound bf-review bf-analytics'.split()
for n in order: name, desc, body = fm(rd(f'skills/{n}/SKILL.md')); add('skill-' + n, 'skills', body, 'skill', title=n, summary=desc)
for f in sorted(os.listdir(os.path.join(PACK, 'prompts'))): add('prompt-' + f[3:-3], 'prompts', rd('prompts/' + f), 'prompt', summary='Copy, then replace everything in [brackets].')
for f in sorted(os.listdir(os.path.join(PACK, 'checklists'))): add('check-' + f[:-3], 'checklists', rd('checklists/' + f), 'checklist', summary='Tick it off for every film.')
add('changelog', 'updates', rd('CHANGELOG.md'), title='Workflow updates', summary='What changed in each version.'); add('rights', 'updates', rd('RIGHTS.md'), summary='What you may do with the pack, and what to check yourself.'); add('help', 'help', rd('guides/troubleshooting.md'), summary='Problems and their fixes.')
dl = []
def zipdir(name, src, title, text, root=None):
    p = os.path.join(D, name)
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for a, ds, fs in os.walk(src):
            ds[:] = sorted(d for d in ds if d != '__pycache__')
            for f in sorted(fs): q = os.path.join(a, f); z.write(q, os.path.join(root or os.path.basename(src), os.path.relpath(q, src)))
    dl.append(dict(file=name, title=title, text=text, mb=round(os.path.getsize(p) / 1e6, 2)))
stage = os.path.join(OUT, 'stage', 'BlockFrame-Production-Pack'); shutil.copytree(PACK, stage, ignore=shutil.ignore_patterns('skills', '__pycache__')); up = os.path.join(stage, 'skills-to-upload'); os.makedirs(up)
for n in order: zipdir(f'{n}.zip', os.path.join(PACK, 'skills', n), n, next(i['summary'] for i in items if i['id'] == 'skill-' + n)); shutil.copy(os.path.join(D, f'{n}.zip'), up)
zipdir('blockframe-production-pack.zip', stage, 'Complete Production Pack', 'Guides, case study, 13 skills, prompts, templates and checklists.'); zipdir('templates.zip', os.path.join(PACK, 'templates'), 'Templates', 'Research sheets, shot list, series bible, analytics.'); dl.insert(0, dl.pop(-2)); shutil.rmtree(os.path.join(OUT, 'stage'))
json.dump(dict(version=V['version'], release=V, items=items, downloads=dl), open(os.path.join(C, 'index.json'), 'w'), indent=1); print(len(items), 'pages,', len(dl), 'downloads'); [print(f"{d['mb']:7} MB  {d['file']}") for d in dl]
