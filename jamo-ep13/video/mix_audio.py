"""Mix all voice lines at their timeline positions into one track. Usage: python3 mix_audio.py ar|en"""
import json, subprocess, sys, os
L = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__))
rows = [r.split('\t') for r in open(os.path.join(H, f'audio_{L}.txt')).read().splitlines()]
dur = json.load(open(os.path.join(H, f'timeline_{L}.json')))['duration']
args = ['ffmpeg', '-v', 'error', '-y']
for p, _ in rows: args += ['-i', p]
f = ''.join(f'[{i}:a]aresample=44100,aformat=channel_layouts=mono,adelay={int(float(s)*1000)}[a{i}];' for i, (_, s) in enumerate(rows))
f += ''.join(f'[a{i}]' for i in range(len(rows))) + f'amix=inputs={len(rows)}:normalize=0,apad,atrim=0:{dur},volume=1.0[out]'
args += ['-filter_complex', f, '-map', '[out]', '-c:a', 'aac', '-b:a', '160k', os.path.join(H, f'voice_{L}.m4a')]
subprocess.run(args, check=True); print('ok', L, dur)
