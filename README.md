# THE LAST EMBER — production scaffold

Target: 60-second, 9:16 original cinematic short. **Not complete; no final video exists.**

`storyboard.json` contains the 25 requested shots and 8 voice cues. `assets/stills/` contains the stills generated so far. Run `python src/qa.py` for a strict preflight. The Actions workflow is intentionally a preflight **not a render or release workflow**: it fails when any of the 19 required original stills is missing. This prevents a misleading release of a silent or incomplete movie.

Remaining steps: generate and visually inspect missing ST09–ST10 and ST12–ST19; establish licensing of AI stills; implement and verify audio, animation, encode, loudness and visual QA before enabling an Actions render/release job. To edit voice or timings, change `storyboard.json`; re-run preflight after changes.
