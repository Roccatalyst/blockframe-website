"""Brings a finished ElevenLabs sound into the film.   python3 <kit>/fetch.py <saved result file> au/LEO.mp3 [take number, 1 is first]
Ask creative_get_flow_run_status for the result with _save_result_to_file true, then pass the path it names. Voice files also get au/LEO.words.json with the time of every word."""
import json, os, subprocess, sys
r = json.load(open(sys.argv[1])); to = sys.argv[2]; k = int(sys.argv[3]) - 1 if len(sys.argv) > 3 else 0; L = r['generation_links']; assert r.get('all_completed', True) and L, 'not finished yet, ask again in a few seconds'; os.makedirs(os.path.dirname(os.path.abspath(to)), exist_ok=True)
for u in (L[k].get('download_url'), L[k].get('fallback_download_url')):
    if u and subprocess.run(['curl', '-sfL', '-m', '120', '-o', to, u]).returncode == 0 and os.path.getsize(to) > 800: break
else: sys.exit('download failed on both links')
m = next((m for m in r.get('media', []) if m.get('generation_id') == L[k]['generation_id']), {}); W, tag = [], False
for w in m.get('words') or []:   # stage directions in [brackets] are not spoken
    t = w['text'].strip(); tag |= t.startswith('['); W += [] if tag or not t else [[t, w['start'], w['end']]]; tag &= not t.endswith(']')
if W: json.dump(W, open(os.path.splitext(to)[0] + '.words.json', 'w'))
print(to, f"{os.path.getsize(to) // 1024} KB, {m.get('duration_secs', '?')} s, {len(W)} words", f"take {k + 1} of {len(L)}")
