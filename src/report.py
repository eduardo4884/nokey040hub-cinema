"""Probe delivered media and fail on missing or malformed MP4."""
import json
import subprocess
from pathlib import Path
p=Path('outputs/final_short.mp4')
if not p.exists(): raise SystemExit('No MP4 exists')
d=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
v=next(s for s in d['streams'] if s['codec_type']=='video')
a=next(s for s in d['streams'] if s['codec_type']=='audio')
size=p.stat().st_size; dur=float(d['format']['duration'])
checks={'1080x1920':(v['width'],v['height'])==(1080,1920),'30fps':v['avg_frame_rate']=='30/1','duration 60 +/-0.1s':abs(dur-60)<.1,'size <120 MB':size<120_000_000,'audio present':bool(a)}
Path('qa').mkdir(exist_ok=True)
Path('qa/report.md').write_text('# Automated media probe (limited QA)\n\n'+ '\n'.join(f'- {"PASS" if ok else "FAIL"}: {k}' for k,ok in checks.items())+f'\n\nDuration: {dur:.3f}s; size: {size} bytes.\n\nNot verified: loudness, true peak, frame-level effects, visual realism, subtitles, sync, or 51.25–51.65 digital silence in encoded AAC (AAC may introduce padding).\n')
print(Path('qa/report.md').read_text())
if not all(checks.values()): raise SystemExit('Media probe failed')
