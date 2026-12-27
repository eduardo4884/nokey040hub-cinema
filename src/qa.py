"""Preflight: never mislabel a partial render as the final film."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def preflight():
    board = json.loads((ROOT / 'storyboard.json').read_text())
    shots = board['shots']
    assert len(shots) == 25 and shots[0]['start'] == 0 and shots[-1]['end'] == 60
    assert all(a['end'] == b['start'] for a, b in zip(shots, shots[1:])), 'Shot boundaries must be contiguous'
    missing = [f'ST{i:02}.png' for i in range(1, 20) if not (ROOT / 'assets/stills' / f'ST{i:02}.png').is_file()]
    if missing:
        raise RuntimeError('Render blocked: missing original stills: ' + ', '.join(missing))
    print('Preflight OK: all 19 stills present and timeline continuous')


if __name__ == '__main__':
    preflight()
