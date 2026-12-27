"""Practical CPU render: shot-based Ken Burns photography edit, not depth/VFX synthesis."""
import json
import math
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs'
OUT.mkdir(exist_ok=True)
BOARD = json.loads((ROOT / 'storyboard.json').read_text())


def run(args):
    subprocess.run(args, check=True)


def frames_at(t):
    return round(t * 30)


def main():
    from qa import preflight
    preflight()
    shots = BOARD['shots']
    segments = []
    for i, shot in enumerate(shots):
        start, end = frames_at(shot['start']), frames_at(shot['end'])
        count = end - start
        asset = shot['asset']
        if asset == 'montage':
            # Individual images alternate every ~0.31 seconds, without a fake title card.
            for j, first in enumerate(range(start, end, 9)):
                n = min(9, end-first)
                segments.append((f'ST{[7,11,15,18][j%4]:02}', n, f'{i:02}-{j:02}', None))
        else:
            title = ('THE FULL GUIDE' if asset == 'title' else 'LINK IN\\nPINNED COMMENT' if asset == 'cta' else {8:'LAVA',12:'ICE',16:'FRUIT',20:'ARENA'}.get(i+1))
            segments.append((asset, count, f'{i:02}', title))
    files=[]
    for asset, n, label, title in segments:
        path = OUT / f'shot-{label}.mp4'
        files.append(path)
        if path.exists():
            continue
        if asset in ('black','title','cta'):
            cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i','color=c=0x090d12:s=1080x1920:r=30', '-frames:v',str(n)]
            vf=[]
        else:
            image = ROOT / 'assets/stills' / (asset + '.png')
            cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1','-framerate','30','-i',str(image),'-frames:v',str(n)]
            # Constant-size center crop followed by subtle physical-camera-style forward drift.
            vf=["scale=1180:2098:flags=lanczos",f"crop=1080:1920:x='50+12*sin(n/25)':y='89-20*n/{max(n,1)}'",'eq=contrast=1.08:saturation=0.94:brightness=-0.012', 'vignette=PI/5']
        if title:
            if asset == 'cta':
                vf += ["drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='LINK IN':fontcolor=white:fontsize=90:borderw=4:bordercolor=black:x=(w-text_w)/2:y=720", "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='PINNED COMMENT':fontcolor=white:fontsize=67:borderw=4:bordercolor=black:x=(w-text_w)/2:y=870"]
            else:
                vf += [f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='{title}':fontcolor=0xffd795:fontsize={98 if asset=='title' else 170}:borderw=5:bordercolor=0x1b1720:x=(w-text_w)/2:y=760"]
        if vf: cmd+=['-vf',','.join(vf)]
        cmd+=['-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-r','30',str(path)]
        run(cmd)
        print('rendered', label, flush=True)
    manifest=OUT/'segments.txt'
    manifest.write_text(''.join("file '"+str(p)+"'\n" for p in files))
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(OUT/'sound.wav'),'-map','0:v','-map','1:a','-t','60','-c:v','copy','-c:a','aac','-b:a','256k','-metadata:s:v:0','rotate=0','-movflags','+faststart',str(OUT/'final_short.mp4')])

if __name__ == '__main__':
    main()
