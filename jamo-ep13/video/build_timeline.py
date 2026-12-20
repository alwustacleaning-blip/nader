"""Build the episode timeline (scenes, beats, voice lines) for one language.
Usage: python3 build_timeline.py ar|en  -> writes timeline_<lang>.json and audio_<lang>.txt"""
import json, re, subprocess, sys, os, array

LANG = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
FPS = 30
script = {l['id']: l for l in json.load(open(os.path.join(EP, 'script.json')))['lines']}

# (scene, item). item: line id, or ("beat", seconds, action)
B = lambda s, a='': ('beat', s, a)
PLAN = [
 ('intro', B(3.0, 'title')),
 ('c', B(3.0, 'melt')), ('c', 'c01'), ('c', B(2.0, 'creak')), ('c', 'c02'), ('c', 'c03'),
 ('glimpse', B(2.5, 'glimpse')), ('c', B(1.5, 'popup')), ('c', 'c04'), ('slide', B(6.0, 'slide')),
 ('d', B(3.0, 'warm')), ('d', 'd01'), ('d', B(0.5)), ('d', 'd02'), ('d', B(1.5, 'look')), ('d', 'd03'),
 ('d', B(5.0, 'imitate')), ('d', B(2.5, 'silence')), ('d', 'd04'), ('d', 'd05'), ('d', 'd06'), ('d', 'd07'),
 ('d', B(2.5, 'cup')), ('d', B(2.5, 'drip')), ('d', 'd08'), ('d', 'd09'), ('d', 'd10'), ('d', B(3.0, 'lines')), ('d', 'd11'),
 ('e', 'e01'), ('e', B(3.0, 'papers')), ('e', 'e02'), ('e', 'e03'), ('e', 'e04'), ('e', B(6.0, 'burst')),
 ('e', 'e05'), ('e', B(1.5, 'wet')), ('e', B(2.5, 'tinaway')), ('e', 'e06'), ('e', B(0.5)), ('e', 'e07'), ('e', B(2.5, 'carry')),
 ('f', B(3.0, 'stairs')), ('f', 'f01'), ('f', 'f02'), ('f', B(3.5, 'silence')), ('f', 'f03'), ('f', B(2.5, 'mapout')),
 ('f', 'f04'), ('f', 'f05'), ('f', B(2.5, 'mapzoom')), ('f', 'f06'), ('f', B(2.0, 'nod')),
 ('g', B(3.5, 'walk')), ('g', 'g01'), ('g', B(2.5, 'tap')), ('g', 'g02'), ('g', B(1.5)), ('g', 'g03'),
 ('gate', B(6.0, 'search')), ('gate', 'g04'), ('gate', B(1.5, 'turnface')), ('gate', 'g05'), ('gate', B(2.0, 'smile')),
 ('gate', 'g06'), ('gate', B(7.0, 'turn')), ('aerial', B(4.0, 'aerial')), ('aerial', 'g07'), ('aerial', B(3.0, 'tin')),
 ('h', B(4.0, 'sunset')), ('h', 'h01'), ('h', B(3.0, 'date')), ('h', 'h02'), ('h', 'h03'), ('h', B(2.0, 'drawing')),
 ('h', 'h04'), ('h', 'h05'), ('h', 'h06'), ('h', 'h07'), ('h', B(0.6)), ('h', 'h08'), ('h', B(3.0, 'laugh')),
 ('t', B(3.5, 'seed')), ('t', 't01'), ('t', B(2.0, 'seed2')), ('end', B(4.5, 'end')),
]

def dur(p):
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],
                                capture_output=True, text=True).stdout)

def envelope(p):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','8000','-f','s16le','-'],
                         capture_output=True).stdout
    a = array.array('h'); a.frombytes(raw)
    step = 8000 // FPS; out = []
    for i in range(0, len(a), step):
        seg = a[i:i+step]
        out.append((sum(x*x for x in seg) / max(1, len(seg))) ** 0.5)
    m = max(out) or 1
    return [round(min(1, v / m * 1.4), 2) for v in out]

clean = lambda s: re.sub(r'\[[^\]]*\]\s*', '', s).strip()
t = 0.0; segs = []; audio = []
for scene, item in PLAN:
    if isinstance(item, tuple):
        segs.append({'scene': scene, 'type': 'beat', 'action': item[2], 'start': round(t, 3), 'end': round(t + item[1], 3)})
        t += item[1]
    else:
        p = os.path.join(EP, 'audio', f'{item}_{LANG}.mp3'); d = dur(p)
        l = script[item]
        segs.append({'scene': scene, 'type': 'line', 'id': item, 'who': l['who'], 'text': clean(l[LANG]),
                     'start': round(t + 0.15, 3), 'end': round(t + 0.15 + d, 3), 'env': envelope(p)})
        audio.append((p, t + 0.15)); t += d + 0.45
json.dump({'lang': LANG, 'fps': FPS, 'duration': round(t, 3), 'segments': segs},
          open(os.path.join(HERE, f'timeline_{LANG}.json'), 'w'), ensure_ascii=False)
open(os.path.join(HERE, f'audio_{LANG}.txt'), 'w').write('\n'.join(f'{p}\t{s:.3f}' for p, s in audio))
print(LANG, 'duration', round(t, 1), 's,', len(segs), 'segments')
